from __future__ import annotations

import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import optimize, scenarios
from .schemas import HealthOut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("eoq")

app = FastAPI(
    title="EOQ - Otimizacao de Custo de Estoque",
    description="Sistema full stack para calculo do Lote Economico de Pedido (EOQ) com SymPy.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()
    logger.info("Banco de dados inicializado.")


@app.get("/api/health", response_model=HealthOut)
def health():
    return HealthOut(status="ok", version="1.0.0")


app.include_router(optimize.router)
app.include_router(scenarios.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), reload=True)
