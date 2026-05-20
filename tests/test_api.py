import pytest
from fastapi.testclient import TestClient

@pytest.fixture(scope="module")
def client():
    from api.main import app
    return TestClient(app)

def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["api"] == "Nifty50 1-Min OHLCV API"

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_ohlc_basic(client):
    r = client.get("/ohlc", params={"start":"2023-01-02","end":"2023-01-06","freq":"1d"})
    assert r.status_code == 200
    data = r.json()
    assert data["rows"] > 0
    assert all(k in data["data"][0] for k in ["open","high","low","close"])

def test_ohlc_invalid_range(client):
    r = client.get("/ohlc", params={"start":"2023-12-31","end":"2023-01-01"})
    assert r.status_code == 400

def test_features_basic(client):
    r = client.get("/features", params={"start":"2023-06-01","end":"2023-06-30","freq":"15min"})
    assert r.status_code == 200
    assert "rsi_14" in r.json()["indicators"]

def test_expiry_2023(client):
    r = client.get("/expiry", params={"year":2023})
    assert r.status_code == 200
    assert len(r.json()["monthly_expiries"]) == 12