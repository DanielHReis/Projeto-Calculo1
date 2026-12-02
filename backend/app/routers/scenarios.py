from __future__ import annotations

import csv
import io
import json
import logging
from dataclasses import asdict
from typing import List

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response
from sqlalchemy import select

from ..db import get_session, Scenario, SalesData
from ..optimization import optimize, fit_demand
from ..schemas import ScenarioCreate, ScenarioOut, SalesUploadResult

logger = logging.getLogger("eoq.scenarios")

router = APIRouter(prefix="/api", tags=["scenarios"])


def _to_out(sc: Scenario, result=None) -> ScenarioOut:
    """Monta a resposta padrao a partir de uma linha do banco."""
    if result is None and sc.result_json:
        result = json.loads(sc.result_json)
    return ScenarioOut(
        id=sc.id,
        name=sc.name,
        D=sc.D,
        S=sc.S,
        H=sc.H,
        created_at=sc.created_at.isoformat(),
        result=result,
    )


@router.get("/scenarios", response_model=List[ScenarioOut])
def list_scenarios():
    with get_session() as db:
        rows = db.execute(select(Scenario).order_by(Scenario.id.desc())).scalars().all()
        return [_to_out(r) for r in rows]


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
            result_json=json.dumps(asdict(res)),
        )
        db.add(sc)
        db.commit()
        db.refresh(sc)
        logger.info("Cenario criado id=%s nome=%r q*=%s", sc.id, sc.name, res.q_star)
        return _to_out(sc, asdict(res))


@router.get("/scenarios/{sid}", response_model=ScenarioOut)
def get_scenario(sid: int):
    with get_session() as db:
        sc = db.get(Scenario, sid)
        if not sc:
            raise HTTPException(status_code=404, detail="Cenario nao encontrado")
        return _to_out(sc)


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
        return Response(
            content=buf.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=cenario_{sid}.csv"},
        )


@router.post("/fit-demand", response_model=SalesUploadResult)
async def fit_demand_upload(file: UploadFile = File(...)):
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
            db.add(SalesData(period=period, quantity=quantity))
        db.commit()
    logger.info(
        "CSV %r processado: n=%s D_media=%.2f",
        file.filename, stats["n"], stats["D_mean"],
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
