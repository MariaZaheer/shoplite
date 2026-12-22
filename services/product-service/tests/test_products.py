import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(f"sqlite:///{tmp_path}/test.db").test_client()


def test_health(client):
    assert client.get("/health").json["status"] == "ok"
    assert client.get("/ready").status_code == 200


def test_list_has_sample_products(client):
    names = [p["name"] for p in client.get("/products").json]
    assert "Notebook" in names and len(names) == 4


def test_get_missing_product(client):
    assert client.get("/products/999").status_code == 404


def test_add_product(client):
    reply = client.post("/products", json={"name": "Pen", "price": 50, "stock": 10})
    assert reply.status_code == 201
    assert client.get(f"/products/{reply.json['id']}").json["name"] == "Pen"


@pytest.mark.parametrize("body", [{}, {"name": "", "price": 1, "stock": 1},
                                  {"name": "Pen", "price": -5, "stock": 1}])
def test_add_product_rejects_bad_input(client, body):
    assert client.post("/products", json=body).status_code == 400


def test_reserve_reduces_stock(client):
    assert client.post("/products/4/reserve", json={"quantity": 2}).json["stock"] == 3


def test_reserve_more_than_stock(client):
    assert client.post("/products/4/reserve", json={"quantity": 6}).status_code == 409
    assert client.get("/products/4").json["stock"] == 5


def test_release_restores_stock(client):
    client.post("/products/4/reserve", json={"quantity": 2})
    assert client.post("/products/4/release", json={"quantity": 2}).json["stock"] == 5


def test_metrics_are_exposed(client):
    client.get("/products")
    assert b'http_requests_total{endpoint="/products"' in client.get("/metrics").data
