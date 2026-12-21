"""order-service: orders. Stock ke liye product-service ko call karta hai."""
import os
import time
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

from metrics import init_metrics

db = SQLAlchemy()
TIMEOUT = 5


class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)

    def to_dict(self):
        return {
            "id": self.id, "product_id": self.product_id, "product_name": self.product_name,
            "quantity": self.quantity, "total": self.total,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }


def init_db(app, attempts=30):
    for attempt in range(1, attempts + 1):
        try:
            with app.app_context():
                db.create_all()
            return
        except Exception as exc:
            if attempt == attempts:
                raise
            app.logger.warning("Database not ready (%s), attempt %s", type(exc).__name__, attempt)
            time.sleep(2)


def create_app(database_url=None, product_url=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url or os.environ["DATABASE_URL"]
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
    product_url = product_url or os.getenv("PRODUCT_SERVICE_URL", "http://product-service:5001")
    db.init_app(app)
    init_metrics(app, "order-service")
    init_db(app)

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=os.getenv("APP_VERSION", "dev"))

    @app.get("/ready")
    def ready():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify(status="ready")
        except Exception:
            return jsonify(status="database unavailable"), 503

    @app.get("/orders")
    def list_orders():
        orders = Order.query.order_by(Order.id.desc()).limit(50).all()
        return jsonify([o.to_dict() for o in orders])

    @app.post("/orders")
    def create_order():
        data = request.get_json(silent=True) or {}
        product_id, quantity = data.get("product_id"), data.get("quantity")
        if type(product_id) is not int or type(quantity) is not int or quantity < 1:
            return jsonify(error="product_id and a positive quantity are required"), 400
        stock_url = f"{product_url}/products/{product_id}"
        try:
            reply = requests.post(
                f"{stock_url}/reserve", json={"quantity": quantity}, timeout=TIMEOUT
            )
            body = reply.json()
        except (requests.RequestException, ValueError):
            return jsonify(error="Product service unavailable"), 503
        if reply.status_code != 200:
            return jsonify(error=body.get("error", "Order failed")), reply.status_code
        try:
            order = Order(
                product_id=product_id, product_name=body["name"], quantity=quantity,
                total=body["price"] * quantity,
                created_at=datetime.now(timezone.utc).replace(tzinfo=None),
            )
            db.session.add(order)
            db.session.commit()
        except Exception:
            # Order save nahi hua, is liye reserved stock wapas kar do.
            db.session.rollback()
            requests.post(f"{stock_url}/release", json={"quantity": quantity}, timeout=TIMEOUT)
            raise
        return jsonify(order.to_dict()), 201

    return app
