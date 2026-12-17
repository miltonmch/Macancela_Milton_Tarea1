from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_salud_activo_por_defecto(monkeypatch):
    monkeypatch.delenv("MAINTENANCE_MODE", raising=False)
    response = client.get("/salud")
    assert response.status_code == 200
    assert response.json() == {"estado": "activo"}

def test_salud_modo_mantenimiento(monkeypatch):
    monkeypatch.setenv("MAINTENANCE_MODE", "true")
    response = client.get("/salud")
    assert response.status_code == 503
    assert response.json() == {"estado": "mantenimiento"}