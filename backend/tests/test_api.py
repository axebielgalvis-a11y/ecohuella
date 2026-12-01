"""Pruebas de la API con repositorios en memoria, no necesitan base de datos

Los identificadores CP-XX corresponden a los casos de prueba de PROJECT_SPEC.md
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.api import dependencies as deps
from app.domain.entities import today_colombia
from app.infrastructure.security import JwtTokenService
from app.main import app
from tests.fakes import FakeActivities, FakeCatalog, FakeChallenges, FakeUsers, Store

TODAY = today_colombia().isoformat()


@pytest.fixture
def client(monkeypatch):
    store = Store()
    monkeypatch.setattr(deps, "PostgresUserRepository", lambda conn: FakeUsers(store))
    monkeypatch.setattr(deps, "PostgresCatalogRepository", lambda conn: FakeCatalog(store))
    monkeypatch.setattr(deps, "PostgresActivityRepository", lambda conn: FakeActivities(store))
    monkeypatch.setattr(deps, "PostgresChallengeRepository", lambda conn: FakeChallenges(store))
    app.dependency_overrides[deps.get_connection] = lambda: None
    app.dependency_overrides[deps.get_token_service] = lambda: JwtTokenService("clave-de-pruebas-ecohuella-0123456789abcdef", 60)
    with TestClient(app) as c:
        c.store = store
        yield c
    app.dependency_overrides.clear()


def register_and_login(client, email="ana@correo.co", password="clave-segura"):
    client.post("/auth/register", json={"name": "Ana Pérez", "email": email, "password": password})
    token = client.post("/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def car_activity(km=20, day=TODAY):
    return {"factor_id": 1, "quantity": km, "date": day}


def test_cp01_register_does_not_return_password(client):
    response = client.post("/auth/register", json={"name": "Ana", "email": "Ana@Correo.co", "password": "12345678"})
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ana@correo.co"
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_cp02_duplicated_email(client):
    register_and_login(client)
    response = client.post("/auth/register", json={"name": "Ana", "email": "ana@correo.co", "password": "12345678"})
    assert response.status_code == 400
    assert response.json()["message"] == "El correo ya está registrado"


def test_cp03_wrong_password(client):
    register_and_login(client)
    response = client.post("/auth/login", json={"email": "ana@correo.co", "password": "otra-clave"})
    assert response.status_code == 401


def test_short_password_rejected_in_spanish(client):
    response = client.post("/auth/register", json={"name": "Ana", "email": "ana@correo.co", "password": "123"})
    assert response.status_code == 422
    assert response.json()["errors"]["password"] == "La contraseña debe tener entre 8 y 72 caracteres"


def test_cp04_factors_by_category(client):
    headers = register_and_login(client)
    factors = client.get("/factors", params={"category_id": 1}, headers=headers).json()
    assert [f["name"] for f in factors] == ["Carro a gasolina"]


def test_cp05_create_activity_calculates_co2(client):
    headers = register_and_login(client)
    response = client.post("/activities", json=car_activity() | {"co2_kg": 0}, headers=headers)
    assert response.status_code == 201
    # RN-01: el co2 enviado por el cliente se ignora
    assert response.json()["co2_kg"] == 3.84


@pytest.mark.parametrize("quantity", [-5, 0])
def test_cp06_invalid_quantity(client, quantity):
    headers = register_and_login(client)
    response = client.post("/activities", json=car_activity(km=quantity), headers=headers)
    assert response.status_code == 422
    assert "quantity" in response.json()["errors"]


def test_cp07_future_date(client):
    headers = register_and_login(client)
    tomorrow = (today_colombia() + timedelta(days=1)).isoformat()
    response = client.post("/activities", json=car_activity(day=tomorrow), headers=headers)
    assert response.status_code == 422
    assert "date" in response.json()["errors"]


def test_inactive_factor_rejected(client):
    headers = register_and_login(client)
    response = client.post("/activities", json=car_activity() | {"factor_id": 3}, headers=headers)
    assert response.status_code == 400
    assert response.json()["message"] == "El factor seleccionado no está disponible"


def test_cp08_update_recalculates(client):
    headers = register_and_login(client)
    activity_id = client.post("/activities", json=car_activity(), headers=headers).json()["id"]
    response = client.put(f"/activities/{activity_id}", json=car_activity(km=10), headers=headers)
    assert response.status_code == 200
    assert response.json()["co2_kg"] == 1.92


def test_cp09_cannot_touch_other_user_activity(client):
    ana = register_and_login(client)
    activity_id = client.post("/activities", json=car_activity(), headers=ana).json()["id"]
    beto = register_and_login(client, email="beto@correo.co")
    assert client.delete(f"/activities/{activity_id}", headers=beto).status_code == 404
    assert client.put(f"/activities/{activity_id}", json=car_activity(), headers=beto).status_code == 404
    assert client.get("/activities", headers=beto).json()["total"] == 0
    assert client.delete(f"/activities/{activity_id}", headers=ana).status_code == 204


def test_cp10_summary_totals_match(client):
    headers = register_and_login(client)
    client.post("/activities", json=car_activity(), headers=headers)
    client.post("/activities", json={"factor_id": 2, "quantity": 100, "date": TODAY}, headers=headers)
    summary = client.get("/stats/summary", headers=headers).json()
    by_category = {c["category_name"]: c["co2_kg"] for c in summary["by_category"]}
    assert by_category == {"Transporte": 3.84, "Energía": 12.6}
    assert summary["total_co2_kg"] == pytest.approx(sum(by_category.values()))
    assert summary["top_category"] == "Energía"
    assert len(summary["recommendations"]) == 3
    assert len(summary["by_month"]) == 6


def test_empty_summary(client):
    headers = register_and_login(client)
    summary = client.get("/stats/summary", headers=headers).json()
    assert summary["total_co2_kg"] == 0
    assert summary["top_category"] is None
    assert summary["change_percentage"] is None


def test_cp11_cannot_join_same_challenge_twice(client):
    headers = register_and_login(client)
    assert client.post("/challenges/1/join", headers=headers).status_code == 201
    response = client.post("/challenges/1/join", headers=headers)
    assert response.status_code == 400
    assert response.json()["message"] == "Ya tienes este reto en curso"


def test_cp12_challenge_failed_when_goal_exceeded(client):
    headers = register_and_login(client)
    client.post("/challenges/1/join", headers=headers)
    client.post("/activities", json=car_activity(km=10), headers=headers)
    mine = client.get("/challenges/mine", headers=headers).json()
    assert mine[0]["status"] == "failed"
    assert mine[0]["emitted_co2_kg"] == 1.92


def test_cp13_user_cannot_create_factor(client):
    headers = register_and_login(client)
    payload = {"category_id": 1, "name": "Avión", "unit": "km", "kg_co2_per_unit": 0.25, "source": "IPCC"}
    assert client.post("/admin/factors", json=payload, headers=headers).status_code == 403
    assert client.get("/admin/factors", headers=headers).status_code == 403


def test_admin_can_create_and_deactivate_factor(client):
    headers = register_and_login(client)
    FakeUsers(client.store).make_admin(1)
    payload = {"category_id": 1, "name": "Avión", "unit": "km", "kg_co2_per_unit": 0.25, "source": "IPCC"}
    created = client.post("/admin/factors", json=payload, headers=headers).json()
    updated = client.put(f"/admin/factors/{created['id']}", json=payload | {"active": False}, headers=headers)
    assert updated.json()["active"] is False
    names = [f["name"] for f in client.get("/factors", headers=headers).json()]
    assert "Avión" not in names


def test_cp14_requires_token(client):
    assert client.get("/activities").status_code == 401
    response = client.get("/activities", headers={"Authorization": "Bearer token-falso"})
    assert response.status_code == 401


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}
