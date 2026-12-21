"""product-service: products aur unka stock. Database: PostgreSQL."""
import os
import time

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

from metrics import init_metrics

db = SQLAlchemy()

SEED = [
    (1, "Notebook", 250, 100000),
    (2, "USB Cable", 600, 100000),
    (3, "Headphones", 3500, 100000),
    (4, "Desk Lamp", 2200, 5),
]


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price, "stock": self.stock}


def init_db(app, attempts=30):
    """Table banao aur sample data dalo. Database late start ho to dobara koshish karo."""
    for attempt in range(1, attempts + 1):
        try:
            with app.app_context():
                db.create_all()
                if db.session.query(Product).count() == 0:
                    db.session.add_all(
                        Product(id=i, name=n, price=p, stock=s) for i, n, p, s in SEED
                    )
                    db.session.flush()
                    if db.engine.dialect.name == "postgresql":
                        db.session.execute(text("SELECT setval('products_id_seq', 100)"))
                    db.session.commit()
            return
        except Exception as exc:
            if attempt == attempts:
                raise
            app.logger.warning("Database not ready (%s), attempt %s", type(exc).__name__, attempt)
            time.sleep(2)


def positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def create_app(database_url=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url or os.environ["DATABASE_URL"]
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
    db.init_app(app)
    init_metrics(app, "product-service")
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

    @app.get("/products")
    def list_products():
        return jsonify([p.to_dict() for p in Product.query.order_by(Product.id).all()])

    @app.get("/products/<int:product_id>")
    def get_product(product_id):
        product = db.session.get(Product, product_id)
        if product is None:
            return jsonify(error="Product not found"), 404
        return jsonify(product.to_dict())

    @app.post("/products")
    def add_product():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        if not name or not positive_int(data.get("price")) or not positive_int(data.get("stock")):
            return jsonify(error="name, price and stock are required"), 400
        product = Product(name=name[:100], price=data["price"], stock=data["stock"])
        db.session.add(product)
        db.session.commit()
        return jsonify(product.to_dict()), 201

    def change_stock(product_id, sign):
        quantity = (request.get_json(silent=True) or {}).get("quantity")
        if not positive_int(quantity):
            return jsonify(error="quantity must be a positive number"), 400
        query = Product.query.filter(Product.id == product_id)
        if sign < 0:
            query = query.filter(Product.stock >= quantity)
        # Ek hi UPDATE query: do orders ek sath aayen to bhi stock negative nahi hota.
        changed = query.update(
            {Product.stock: Product.stock + sign * quantity}, synchronize_session=False
        )
        db.session.commit()
        product = db.session.get(Product, product_id)
        if product is None:
            return jsonify(error="Product not found"), 404
        if not changed:
            return jsonify(error="Not enough stock"), 409
        return jsonify(product.to_dict())

    @app.post("/products/<int:product_id>/reserve")
    def reserve(product_id):
        return change_stock(product_id, -1)

    @app.post("/products/<int:product_id>/release")
    def release(product_id):
        return change_stock(product_id, +1)

    return app
