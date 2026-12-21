"""frontend: web pages. product-service aur order-service ko call karta hai."""
import os

import requests
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from metrics import init_metrics

TIMEOUT = 8


def create_app(product_url=None, order_url=None):
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY", "dev-only-key")
    product_url = product_url or os.getenv("PRODUCT_SERVICE_URL", "http://product-service:5001")
    order_url = order_url or os.getenv("ORDER_SERVICE_URL", "http://order-service:5002")
    version = os.getenv("APP_VERSION", "dev")
    init_metrics(app, "frontend")

    @app.context_processor
    def inject_version():
        return {"version": version}

    @app.after_request
    def version_header(response):
        response.headers["X-App-Version"] = version
        return response

    def fetch(url):
        """(data, error) return karta hai, taake backend band ho to bhi page khule."""
        try:
            reply = requests.get(url, timeout=TIMEOUT)
            reply.raise_for_status()
            return reply.json(), None
        except (requests.RequestException, ValueError):
            return [], "Service is temporarily unavailable. Please try again."

    def send(url, payload, success):
        try:
            reply = requests.post(url, json=payload, timeout=TIMEOUT)
            body = reply.json()
        except (requests.RequestException, ValueError):
            flash("Service is temporarily unavailable. Please try again.", "error")
            return
        if reply.status_code == 201:
            flash(success(body), "success")
        else:
            flash(body.get("error", "Request failed"), "error")

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=version)

    @app.get("/")
    def home():
        products, error = fetch(f"{product_url}/products")
        return render_template("index.html", products=products, error=error), 503 if error else 200

    @app.get("/orders")
    def orders():
        items, error = fetch(f"{order_url}/orders")
        return render_template("orders.html", orders=items, error=error), 503 if error else 200

    @app.post("/order")
    def place_order():
        payload = {
            "product_id": request.form.get("product_id", type=int),
            "quantity": request.form.get("quantity", type=int),
        }
        send(f"{order_url}/orders", payload, lambda o: f"Order #{o['id']} placed successfully")
        return redirect(url_for("home"))

    @app.post("/products")
    def add_product():
        payload = {
            "name": request.form.get("name", ""),
            "price": request.form.get("price", type=int),
            "stock": request.form.get("stock", type=int),
        }
        send(f"{product_url}/products", payload, lambda p: f"Product {p['name']} added")
        return redirect(url_for("home"))

    return app
