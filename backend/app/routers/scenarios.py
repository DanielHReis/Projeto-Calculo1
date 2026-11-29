from __future__ import annotations

import csv
import io
import json
from typing import List

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from ..db import get_session, Scenario, SalesData, init_db
from ..optimization import optimize, fit_demand, to_dict
from ..schemas import ScenarioCreate, ScenarioOut, SalesUploadResult

router = APIRouter(prefix="/api", tags=["scenarios"])


@router.on_event("startup")
def _startup():
    init_db()


@router.get("/scenarios", response_model=List[ScenarioOut])
def list_scenarios():
    with get_session() as db:
        rows = db.execute(select(Scenario).order_by(Scenario.id.desc())).scalars().all()
        out = []
        for r in rows:
            res = json.loads(r.result_json) if r.result_json else None
            out.append(ScenarioOut(
                id=r.id,
                name=r.name,
                D=r.D,
                S=r.S,
                H=r.H,
                created_at=r.created_at.isoformat(),
                result=res,
            ))
        return out


@router.post("/scenarios", response_model=ScenarioOut)
def create_scenario(payload: ScenarioCreate):
    try:
        res = optimize(payload.D, payload.S, payload.H)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    with get_session() as db:
        sc = Scenario(
            name=payload.name,
            D=payload.D,
            S=payload.S,
            H=payload.H,
            params_json=json.dumps(payload.params) if payload.params else None,
            result_json=json.dumps(to_dict(res)),
        )
        db.add(sc)
        db.commit()
        db.refresh(sc)
        return ScenarioOut(
            id=sc.id,
            name=sc.name,
            D=sc.D,
            S=sc.S,
            H=sc.H,
            created_at=sc.created_at.isoformat(),
            result=to_dict(res),
        )


@router.get("/scenarios/{sid}", response_model=ScenarioOut)
def get_scenario(sid: int):
    with get_session() as db:
        sc = db.get(Scenario, sid)
        if not sc:
            raise HTTPException(status_code=404, detail="Cenario nao encontrado")
        res = json.loads(sc.result_json) if sc.result_json else None
        return ScenarioOut(
            id=sc.id,
            name=sc.name,
            D=sc.D,
            S=sc.S,
            H=sc.H,
            created_at=sc.created_at.isoformat(),
            result=res,
        )


@router.delete("/scenarios/{sid}")
def delete_scenario(sid: int):
    with get_session() as db:
        sc = db.get(Scenario, sid)
        if not sc:
            raise HTTPException(status_code=404, detail="Cenario nao encontrado")
        db.delete(sc)
        db.commit()
    return {"deleted": True, "id": sid}


@router.get("/scenarios/{sid}/export")
def export_scenario(sid: int):
    with get_session() as db:
        sc = db.get(Scenario, sid)
        if not sc:
            raise HTTPException(status_code=404, detail="Cenario nao encontrado")
        res = json.loads(sc.result_json) if sc.result_json else {}
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["campo", "valor"])
        w.writerow(["id", sc.id])
        w.writerow(["nome", sc.name])
        w.writerow(["D", sc.D])
        w.writerow(["S", sc.S])
        w.writerow(["H", sc.H])
        w.writerow(["q*", res.get("q_star")])
        w.writerow(["TC*", res.get("tc_star")])
        w.writerow(["classificacao", res.get("classification")])
        w.writerow(["criado_em", sc.created_at.isoformat()])
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=cenario_{sid}.csv"},
        )


@router.post("/fit-demand", response_model=SalesUploadResult)
async def fit_demand_upload(
    file: UploadFile = File(...),
    scenario_id: int = Form(None),
):
    content = await file.read()
    text = content.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    # accept columns: quantity OR demand OR q
    quantities = []
    for row in reader:
        val = None
        for key in ("quantity", "quantidade", "demand", "demanda", "q"):
            if key in row and row[key] not in (None, ""):
                val = row[key]
                break
        if val is None:
            # fallback: last column
            vals = list(row.values())
            val = vals[-1] if vals else None
        try:
            quantities.append(float(val))
        except (TypeError, ValueError):
            continue
    if not quantities:
        raise HTTPException(status_code=400, detail="Nenhuma quantidade valida encontrada no CSV")
    stats = fit_demand(quantities)
    inserted = 0
    with get_session() as db:
        for qv in quantities:
            db.add(SalesData(scenario_id=scenario_id, quantity=qv))
            inserted += 1
        db.commit()
    return SalesUploadResult(
        n=stats["n"],
        D_mean=stats["D_mean"],
        D_median=stats["D_median"],
        D_std=stats["D_std"],
        D_min=stats["D_min"],
        D_max=stats["D_max"],
        inserted=inserted,
    )
