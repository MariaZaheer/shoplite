import pytest
import requests

import app as order_app


class FakeReply:
    def __init__(self, status_code, body):
        self.status_code, self._body = status_code, body

    def json(self):
        return self._body


@pytest.fixture
def client(tmp_path):
    return order_app.create_app(f"sqlite:///{tmp_path}/test.db", "http://products").test_client()


def fake_product_service(monkeypatch, reply=None, error=None):
    calls = []

    def post(url, json, timeout):
        calls.append((url, json))
        if error:
            raise error
        return reply

    monkeypatch.setattr(order_app.requests, "post", post)
    return calls


def test_health(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200


def test_create_order(client, monkeypatch):
    calls = fake_product_service(monkeypatch, FakeReply(200, {"name": "Notebook", "price": 250}))
    reply = client.post("/orders", json={"product_id": 1, "quantity": 2})
    assert reply.status_code == 201
    assert reply.json["total"] == 500
    assert calls == [("http://products/products/1/reserve", {"quantity": 2})]
    assert len(client.get("/orders").json) == 1


def test_out_of_stock_order_is_not_saved(client, monkeypatch):
    fake_product_service(monkeypatch, FakeReply(409, {"error": "Not enough stock"}))
    reply = client.post("/orders", json={"product_id": 4, "quantity": 99})
    assert reply.status_code == 409 and reply.json["error"] == "Not enough stock"
    assert client.get("/orders").json == []


def test_product_service_down(client, monkeypatch):
    fake_product_service(monkeypatch, error=requests.ConnectionError())
    assert client.post("/orders", json={"product_id": 1, "quantity": 1}).status_code == 503


@pytest.mark.parametrize("body", [{}, {"product_id": 1}, {"product_id": 1, "quantity": 0}])
def test_bad_input(client, body):
    assert client.post("/orders", json=body).status_code == 400
