from __future__ import annotations

import math
import pytest

from app.optimization import optimize, fit_demand, eoq_with_production


def test_basic_eoq():
    r = optimize(D=1000, S=50, H=2)
    assert r.q_star == pytest.approx(math.sqrt(2 * 1000 * 50 / 2), rel=1e-6)
    assert r.tc_star == pytest.approx(math.sqrt(2 * 1000 * 50 * 2), rel=1e-6)
    assert "minimo" in r.classification


def test_derivatives_strings():
    r = optimize(D=500, S=20, H=5)
    assert "q" in r.derivative_first
    assert "q" in r.derivative_second


def test_domain_and_steps():
    r = optimize(D=100, S=10, H=1)
    assert r.domain.startswith("q > 0")
    assert len(r.steps) >= 6


def test_sensitivity():
    r = optimize(D=1000, S=50, H=2)
    assert len(r.sensitivity) >= 7
    # at factor 1.0 delta is 0
    one = [s for s in r.sensitivity if s["factor"] == 1.0][0]
    assert one["delta_tc_pct"] == pytest.approx(0.0, abs=1e-6)


def test_validation():
    with pytest.raises(ValueError):
        optimize(D=0, S=50, H=2)
    with pytest.raises(ValueError):
        optimize(D=100, S=0, H=2)
    with pytest.raises(ValueError):
        optimize(D=100, S=50, H=0)


def test_fit_demand():
    stats = fit_demand([10, 12, 11, 9, 13])
    assert stats["n"] == 5
    assert stats["D_mean"] == pytest.approx(11.0)
    assert stats["D_min"] == 9.0
    assert stats["D_max"] == 13.0


def test_fit_demand_empty():
    with pytest.raises(ValueError):
        fit_demand([])


def test_epq():
    r = eoq_with_production(D=1000, S=50, H=2, P=2000)
    assert r["model"] == "EPQ"
    assert r["q_star"] > 0


def test_epq_invalid():
    with pytest.raises(ValueError):
        eoq_with_production(D=1000, S=50, H=2, P=500)
