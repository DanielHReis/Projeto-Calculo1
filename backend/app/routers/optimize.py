from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from ..optimization import optimize, eoq_with_production, to_dict
from ..schemas import OptimizeRequest, EPQRequest

logger = logging.getLogger("eoq.optimize")

router = APIRouter(prefix="/api", tags=["optimize"])


@router.post("/optimize")
def optimize_endpoint(req: OptimizeRequest):
    try:
        res = optimize(req.D, req.S, req.H, req.eps, req.q_atual)
    except ValueError as e:
        logger.warning("Otimizacao recusada (D=%s S=%s H=%s): %s", req.D, req.S, req.H, e)
        raise HTTPException(status_code=400, detail=str(e))
    logger.info(
        "EOQ calculado D=%s S=%s H=%s -> q*=%s TC*=%s",
        req.D, req.S, req.H, res.q_star, res.tc_star,
    )
    return JSONResponse(content=to_dict(res))


@router.post("/epq")
def epq_endpoint(req: EPQRequest):
    try:
        res = eoq_with_production(req.D, req.S, req.H, req.P)
    except ValueError as e:
        logger.warning("EPQ recusado (D=%s S=%s H=%s P=%s): %s", req.D, req.S, req.H, req.P, e)
        raise HTTPException(status_code=400, detail=str(e))
    logger.info("EPQ calculado D=%s P=%s -> q*=%s", req.D, req.P, res["q_star"])
    return JSONResponse(content=res)
