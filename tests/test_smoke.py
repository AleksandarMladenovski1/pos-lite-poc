import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from app.main import create_app
from app.models import db


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        from app.seed import seed_database
        seed_database()
    return app.test_client()


def test_checkout(client):
    r = client.post("/api/v1/auth/login", json={"email": "cashier@pos.local", "password": "cashier123"})
    token = r.get_json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    prods = client.get("/api/v1/products", headers=h).get_json()
    pid = prods[0]["id"]
    stock_before = prods[0]["stock_quantity"]
    r = client.post("/api/v1/sales", headers=h, json={"items": [{"product_id": pid, "quantity": 1}]})
    assert r.status_code == 201
    prods2 = client.get("/api/v1/products", headers=h).get_json()
    assert prods2[0]["stock_quantity"] == stock_before - 1
