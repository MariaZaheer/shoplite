import pytest
import requests

import app as frontend_app


class FakeReply:
    def __init__(self, status_code, body):
        self.status_code, self._body = status_code, body

    def json(self):
        return self._body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError()


@pytest.fixture
def client():
    return frontend_app.create_app("http://products", "http://orders").test_client()


def test_health_and_version_header(client):
    reply = client.get("/health")
    assert reply.status_code == 200 and "X-App-Version" in reply.headers


def test_home_lists_products(client, monkeypatch):
    product = {"id": 1, "name": "Notebook", "price": 250, "stock": 10}
    monkeypatch.setattr(frontend_app.requests, "get", lambda url, timeout: FakeReply(200, [product]))
    assert b"Notebook" in client.get("/").data


def test_home_when_backend_is_down(client, monkeypatch):
    def fail(url, timeout):
        raise requests.ConnectionError()

    monkeypatch.setattr(frontend_app.requests, "get", fail)
    reply = client.get("/")
    assert reply.status_code == 503 and b"temporarily unavailable" in reply.data


def test_place_order_calls_order_service(client, monkeypatch):
    sent = {}

    def post(url, json, timeout):
        sent.update(url=url, json=json)
        return FakeReply(201, {"id": 7})

    monkeypatch.setattr(frontend_app.requests, "post", post)
    assert client.post("/order", data={"product_id": "1", "quantity": "2"}).status_code == 302
    assert sent == {"url": "http://orders/orders", "json": {"product_id": 1, "quantity": 2}}
