"""EOQ (Economic Order Quantity) optimization with SymPy.

Model:
    TC(q) = (D/q) * S + (q/2) * H,  q > 0
    TC'(q) = -D*S/q**2 + H/2  ->  q* = sqrt(2*D*S/H)
    TC''(q) = 2*D*S/q**3 > 0  -> minimum
    TC* = sqrt(2*D*S*H)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from typing import Any, Dict, List

import numpy as np
import sympy as sp


@dataclass
class EOQResult:
    D: float
    S: float
    H: float
    q_star: float
    tc_star: float
    derivative_first: str
    derivative_second: str
    critical_point: str
    classification: str
    domain: str
    sensitivity: List[Dict[str, Any]]
    formula_q: str
    formula_tc: str
    steps: List[str]


def _validate(D: float, S: float, H: float) -> None:
    if D <= 0:
        raise ValueError("D (demanda) deve ser > 0")
    if S <= 0:
        raise ValueError("S (custo de pedido) deve ser > 0")
    if H <= 0:
        raise ValueError("H (custo de manutencao) deve ser > 0")


def optimize(D: float, S: float, H: float, eps: float = 0.05) -> EOQResult:
    """Compute EOQ optimum, derivatives and sensitivity."""
    _validate(D, S, H)

    q = sp.symbols("q", positive=True)
    TC = (D / q) * S + (q / 2) * H
    d1 = sp.diff(TC, q)
    d2 = sp.diff(TC, q, 2)
    crit = sp.solve(sp.Eq(d1, 0), q)
    # pick positive critical point
    crit_pos = [c for c in crit if c.is_positive][0] if crit else None
    q_star_sym = crit_pos if crit_pos is not None else sp.sqrt(2 * D * S / H)
    q_star = float(q_star_sym.evalf())
    tc_star = float(TC.subs(q, q_star_sym).evalf())

    # classification via second derivative sign at q*
    d2_val = float(d2.subs(q, q_star_sym).evalf())
    if d2_val > 0:
        classification = "minimo local (e global, por convexidade)"
    elif d2_val < 0:
        classification = "maximo local"
    else:
        classification = "ponto de inflexao / inconclusivo"

    # sensitivity: TC for q in [0.5*q*, 1.5*q*]
    sens = []
    for factor in [0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5]:
        qq = q_star * factor
        tc = (D / qq) * S + (qq / 2) * H
        sens.append({
            "q": round(qq, 4),
            "factor": factor,
            "tc": round(float(tc), 4),
            "delta_tc_pct": round((float(tc) - tc_star) / tc_star * 100, 2),
        })

    # also sensitivity to eps% change in q*
    q_eps = q_star * (1 + eps)
    tc_eps = (D / q_eps) * S + (q_eps / 2) * H
    sens.append({
        "q": round(q_eps, 4),
        "factor": 1 + eps,
        "tc": round(float(tc_eps), 4),
        "delta_tc_pct": round((float(tc_eps) - tc_star) / tc_star * 100, 2),
        "note": f"sensibilidade a +{int(eps*100)}% em q",
    })

    steps = [
        "1. Funcao objetivo: TC(q) = (D/q)*S + (q/2)*H",
        "2. Dominio: q > 0",
        f"3. Primeira derivada: TC'(q) = {sp.simplify(d1)}",
        f"4. Ponto critico (TC'=0): q* = {sp.simplify(q_star_sym)}",
        f"5. Segunda derivada: TC''(q) = {sp.simplify(d2)}",
        f"6. TC''(q*) = {round(d2_val,6)} > 0 -> minimo",
        f"7. Custo minimo TC* = {round(tc_star,4)}",
    ]

    return EOQResult(
        D=float(D),
        S=float(S),
        H=float(H),
        q_star=round(q_star, 6),
        tc_star=round(tc_star, 6),
        derivative_first=str(sp.simplify(d1)),
        derivative_second=str(sp.simplify(d2)),
        critical_point=str(sp.simplify(q_star_sym)),
        classification=classification,
        domain="q > 0 (quantidade por pedido positiva)",
        sensitivity=sens,
        formula_q="q* = sqrt(2*D*S/H)",
        formula_tc="TC* = sqrt(2*D*S*H)",
        steps=steps,
    )


def fit_demand(prices_or_qty: List[float]) -> Dict[str, Any]:
    """Estimate constant demand D from a list of observed quantities.

    For EOQ we need a single demand rate D. We compute mean and std of
    observed daily/period quantities and return summary stats.
    """
    arr = np.asarray(prices_or_qty, dtype=float)
    if arr.size == 0:
        raise ValueError("lista vazia")
    if np.any(arr < 0):
        raise ValueError("quantidades nao podem ser negativas")
    return {
        "n": int(arr.size),
        "D_mean": float(np.mean(arr)),
        "D_median": float(np.median(arr)),
        "D_std": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
        "D_min": float(np.min(arr)),
        "D_max": float(np.max(arr)),
    }


def eoq_with_production(D: float, S: float, H: float, P: float) -> Dict[str, Any]:
    """EPQ (Economic Production Quantity) variant: q* = sqrt(2*D*S/(H*(1-D/P)))."""
    _validate(D, S, H)
    if P <= D:
        raise ValueError("P (taxa de producao) deve ser > D")
    q = math.sqrt(2 * D * S / (H * (1 - D / P)))
    tc = (D / q) * S + (q / 2) * H * (1 - D / P)
    return {"model": "EPQ", "q_star": round(q, 6), "tc_star": round(tc, 6)}


def to_dict(r: EOQResult) -> Dict[str, Any]:
    return asdict(r)
