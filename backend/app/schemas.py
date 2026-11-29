from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class OptimizeRequest(BaseModel):
    D: float = Field(..., gt=0, description="Demanda (unidades/periodo)")
    S: float = Field(..., gt=0, description="Custo de pedido (R$/pedido)")
    H: float = Field(..., gt=0, description="Custo de manutencao (R$/unid./periodo)")
    eps: float = Field(0.05, ge=0, le=0.5)
    q_atual: Optional[float] = Field(None, gt=0, description="Quantidade atual praticada (opcional)")


class ScenarioCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    D: float = Field(..., gt=0)
    S: float = Field(..., gt=0)
    H: float = Field(..., gt=0)
    params: Optional[Dict[str, Any]] = None


class ScenarioOut(BaseModel):
    id: int
    name: str
    D: float
    S: float
    H: float
    created_at: str
    result: Optional[Dict[str, Any]] = None


class SalesUploadResult(BaseModel):
    n: int
    D_mean: float
    D_median: float
    D_std: float
    D_min: float
    D_max: float
    inserted: int


class EPQRequest(BaseModel):
    D: float = Field(..., gt=0)
    S: float = Field(..., gt=0)
    H: float = Field(..., gt=0)
    P: float = Field(..., gt=0, description="Taxa de producao (unid./periodo)")


class HealthOut(BaseModel):
    status: str
    version: str
