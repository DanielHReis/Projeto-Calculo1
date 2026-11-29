from __future__ import annotations

import io
import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_optimize():
    r = client.post("/api/optimize", json={"D": 1000, "S": 50, "H": 2, "eps": 0.05})
    assert r.status_code == 200
    data = r.json()
    assert data["q_star"] > 0
    assert data["tc_star"] > 0
    assert "minimo" in data["classification"]


def test_optimize_invalid():
    r = client.post("/api/optimize", json={"D": 0, "S": 50, "H": 2})
    assert r.status_code == 422


def test_scenario_crud():
    r = client.post("/api/scenarios", json={"name": "teste", "D": 1000, "S": 50, "H": 2})
    assert r.status_code == 200
    sid = r.json()["id"]
    r2 = client.get(f"/api/scenarios/{sid}")
    assert r2.status_code == 200
    r3 = client.get("/api/scenarios")
    assert any(s["id"] == sid for s in r3.json())
    r4 = client.delete(f"/api/scenarios/{sid}")
    assert r4.status_code == 200
    r5 = client.get(f"/api/scenarios/{sid}")
    assert r5.status_code == 404


def test_fit_demand():
    csv_content = "period,quantity\n1,10\n2,12\n3,11\n"
    files = {"file": ("data.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    r = client.post("/api/fit-demand", files=files)
    assert r.status_code == 200
    data = r.json()
    assert data["n"] == 3
    assert data["inserted"] == 3
    assert data["D_mean"] == 11.0
