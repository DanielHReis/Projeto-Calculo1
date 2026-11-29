from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from ..optimization import optimize, eoq_with_production, to_dict
from ..schemas import OptimizeRequest, EPQRequest

router = APIRouter(prefix="/api", tags=["optimize"])


@router.post("/optimize")
def optimize_endpoint(req: OptimizeRequest):
    try:
        res = optimize(req.D, req.S, req.H, req.eps, req.q_atual)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return JSONResponse(content=to_dict(res))


@router.post("/epq")
def epq_endpoint(req: EPQRequest):
    try:
        res = eoq_with_production(req.D, req.S, req.H, req.P)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return JSONResponse(content=res)
