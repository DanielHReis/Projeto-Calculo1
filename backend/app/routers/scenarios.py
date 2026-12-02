from __future__ import annotations

import csv
import io
import json
import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from ..db import get_session, Scenario, SalesData
from ..optimization import optimize, fit_demand, to_dict
from ..schemas import ScenarioCreate, ScenarioOut, SalesUploadResult

logger = logging.getLogger("eoq.scenarios")

router = APIRouter(prefix="/api", tags=["scenarios"])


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
        logger.warning("Cenario invalido (%s): D=%s S=%s H=%s", e, payload.D, payload.S, payload.H)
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
        logger.info("Cenario criado id=%s nome=%r q*=%s", sc.id, sc.name, res.q_star)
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
        logger.info("Cenario excluido id=%s", sid)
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
    scenario_id: Optional[int] = Form(None),
):
    content = await file.read()
    text = content.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    # aceita colunas: quantity/quantidade/demand/demanda/q (+ period opcional)
    rows = []
    for row in reader:
        val = None
        for key in ("quantity", "quantidade", "demand", "demanda", "q"):
            if key in row and row[key] not in (None, ""):
                val = row[key]
                break
        if val is None:
            # fallback: somente se houver exatamente uma coluna com valor
            vals = [v for v in row.values() if v not in (None, "")]
            if len(vals) == 1:
                val = vals[0]
            else:
                logger.warning("Linha ignorada (sem coluna de quantidade): %s", row)
                continue
        try:
            quantity = float(val)
        except (TypeError, ValueError):
            logger.warning("Linha ignorada (valor nao numerico): %s", row)
            continue
        period = next(
            (row[k] for k in ("period", "periodo", "mes", "date", "data") if row.get(k)),
            None,
        )
        rows.append((period, quantity))

    if not rows:
        raise HTTPException(status_code=400, detail="Nenhuma quantidade valida encontrada no CSV")

    quantities = [q for _, q in rows]
    stats = fit_demand(quantities)
    with get_session() as db:
        for period, quantity in rows:
            db.add(SalesData(scenario_id=scenario_id, period=period, quantity=quantity))
        db.commit()
    logger.info(
        "CSV %r processado: n=%s D_media=%.2f cenarios=%s",
        file.filename, stats["n"], stats["D_mean"], scenario_id,
    )
    return SalesUploadResult(
        n=stats["n"],
        D_mean=stats["D_mean"],
        D_median=stats["D_median"],
        D_std=stats["D_std"],
        D_min=stats["D_min"],
        D_max=stats["D_max"],
        inserted=len(rows),
    )
