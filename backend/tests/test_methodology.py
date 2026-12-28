from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_simulation_exposes_missingness():
    response = client.post("/v1/methodology/simulate", json={
        "components":[{"code":"a","value":80},{"code":"b","value":None}],
        "weights":{"a":1,"b":1}
    })
    assert response.status_code == 200
    body=response.json()
    assert body["coverage_fraction"] == 0.5
    assert body["components_missing"] == 1
