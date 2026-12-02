from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import optimize, scenarios
from .schemas import HealthOut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("eoq")

DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    logger.info("Banco de dados inicializado.")
    yield


app = FastAPI(
    title="EOQ - Otimizacao de Custo de Estoque",
    description="Sistema full stack para calculo do Lote Economico de Pedido (EOQ) com SymPy.",
    version="1.0.0",
    lifespan=lifespan,
)

# Origens do frontend (proxy do Vite). Ajustavel via variavel de ambiente.
_origins = [
    o.strip()
    for o in os.environ.get("EOQ_CORS_ORIGINS", DEFAULT_ORIGINS).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Erro em %s %s", request.method, request.url.path)
        raise
    logger.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    return response


@app.get("/api/health", response_model=HealthOut)
def health():
    return HealthOut(status="ok", version="1.0.0")


app.include_router(optimize.router)
app.include_router(scenarios.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), reload=True)
