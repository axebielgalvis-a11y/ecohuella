"""Prueba de integración contra una base PostgreSQL real

Solo se ejecuta si existe la variable TEST_DATABASE_URL. Usa una base de pruebas
(por ejemplo una rama de Neon), nunca la de producción: la prueba crea las tablas
y borra los usuarios que registra
"""

import os
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import dependencies as deps
from app.domain.entities import today_colombia
from app.infrastructure.database import connect
from app.infrastructure.security import JwtTokenService
from app.main import app

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
SCHEMA = Path(__file__).resolve().parents[2] / "database" / "schema.sql"

pytestmark = pytest.mark.skipif(not TEST_DATABASE_URL, reason="Define TEST_DATABASE_URL para ejecutarla")


@pytest.fixture
def client():
    with connect(TEST_DATABASE_URL) as conn:
        conn.execute(SCHEMA.read_text(encoding="utf-8"))

    def connection():
        with connect(TEST_DATABASE_URL) as conn:
            yield conn

    app.dependency_overrides[deps.get_connection] = connection
    app.dependency_overrides[deps.get_token_service] = lambda: JwtTokenService("clave-de-pruebas-ecohuella-0123456789abcdef", 60)
    email = f"prueba-{uuid.uuid4().hex[:8]}@ecohuella.co"
    with TestClient(app) as c:
        c.email = email
        yield c
    app.dependency_overrides.clear()
    with connect(TEST_DATABASE_URL) as conn:
        conn.execute("DELETE FROM users WHERE email = %s", (email,))


def test_full_flow_against_postgres(client):
    assert client.post("/auth/register", json={"name": "Prueba", "email": client.email, "password": "clave-segura"}
                       ).status_code == 201
    token = client.post("/auth/login", json={"email": client.email, "password": "clave-segura"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    factors = client.get("/factors", headers=headers).json()
    car = next(f for f in factors if f["name"] == "Carro a gasolina")
    challenge = next(c for c in client.get("/challenges", headers=headers).json()
                     if c["title"] == "Semana de movilidad limpia")
    assert client.post(f"/challenges/{challenge['id']}/join", headers=headers).status_code == 201

    created = client.post(
        "/activities",
        json={"factor_id": car["id"], "quantity": 20, "date": today_colombia().isoformat(), "note": "Universidad"},
        headers=headers,
    )
    assert created.status_code == 201
    assert created.json()["co2_kg"] == 3.84  # CA-02

    activity_id = created.json()["id"]
    updated = client.put(f"/activities/{activity_id}",
                         json={"factor_id": car["id"], "quantity": 10, "date": today_colombia().isoformat()},
                         headers=headers)
    assert updated.json()["co2_kg"] == 1.92  # CA-03

    page = client.get("/activities", headers=headers).json()
    assert page["total"] == 1

    summary = client.get("/stats/summary", headers=headers).json()
    assert summary["total_co2_kg"] == 1.92
    assert summary["top_category"] == "Transporte"

    mine = client.get("/challenges/mine", headers=headers).json()
    assert mine[0]["status"] == "failed"  # CA-06

    assert client.delete(f"/activities/{activity_id}", headers=headers).status_code == 204
