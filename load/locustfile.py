"""Users ki tarah app use karta hai. Chalane ka tareeqa guide ke Step 9 mein hai."""
import random

from locust import HttpUser, between, task


class Shopper(HttpUser):
    wait_time = between(0.5, 1.5)

    def on_start(self):
        # Har request naya connection banati hai, taake naye pods ko bhi traffic mile.
        self.client.headers["Connection"] = "close"

    @task(6)
    def view_products(self):
        self.client.get("/")

    @task(2)
    def view_orders(self):
        self.client.get("/orders")

    @task(1)
    def place_order(self):
        data = {"product_id": random.choice([1, 2, 3]), "quantity": 1}
        with self.client.post("/order", data=data, catch_response=True) as reply:
            if "placed successfully" not in reply.text:
                reply.failure("order not placed")
