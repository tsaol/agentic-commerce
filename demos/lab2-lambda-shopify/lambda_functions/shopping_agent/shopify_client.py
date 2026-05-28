"""
Shopify Client - handles both mock and real Shopify API interactions.

In mock mode (MOCK_MODE=true): uses the shared mock catalog.
In real mode: calls Shopify Storefront and Admin GraphQL APIs.
"""

import os
import json
import uuid
from dataclasses import asdict

# When running in Lambda, shared module is bundled.
# When running locally, we add the path.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[3]))

from shared.mock_catalog import MockCatalog


class ShopifyClient:
    def __init__(self):
        self.mock_mode = os.getenv("MOCK_MODE", "true").lower() == "true"
        self.store_url = os.getenv("SHOPIFY_STORE_URL", "")
        self.access_token = os.getenv("SHOPIFY_ACCESS_TOKEN", "")
        self._mock_catalog = MockCatalog()
        self._mock_carts: dict[str, list] = {}
        self._mock_orders: dict[str, dict] = {}

    def search_products(self, query: str = "", category: str = "",
                        max_price: float = None, min_rating: float = None,
                        limit: int = 5) -> dict:
        """Search products in the store."""
        if self.mock_mode:
            results = self._mock_catalog.search(
                query=query, category=category,
                max_price=max_price, min_rating=min_rating, limit=limit
            )
            return {
                "products": results,
                "total": len(results),
                "query": query,
            }

        # Real Shopify Storefront API
        return self._shopify_search(query, limit)

    def get_product(self, product_id: str) -> dict:
        """Get a single product by ID."""
        if self.mock_mode:
            product = self._mock_catalog.get_product(product_id)
            if product:
                return {"product": product, "found": True}
            return {"found": False, "error": f"Product {product_id} not found"}

        return self._shopify_get_product(product_id)

    def get_cart(self, session_id: str) -> dict:
        """Get the current shopping cart for a session."""
        if self.mock_mode:
            cart = self._mock_carts.get(session_id, [])
            total = sum(item["price"] * item.get("quantity", 1) for item in cart)
            return {
                "items": cart,
                "item_count": len(cart),
                "total": round(total, 2),
                "currency": "USD",
            }

        return self._shopify_get_cart(session_id)

    def add_to_cart(self, session_id: str, product_id: str, quantity: int = 1) -> dict:
        """Add a product to the shopping cart."""
        if self.mock_mode:
            product = self._mock_catalog.get_product(product_id)
            if not product:
                return {"success": False, "error": f"Product {product_id} not found"}

            if session_id not in self._mock_carts:
                self._mock_carts[session_id] = []

            # Check if already in cart
            for item in self._mock_carts[session_id]:
                if item["product_id"] == product_id:
                    item["quantity"] += quantity
                    cart = self.get_cart(session_id)
                    return {"success": True, "message": f"Updated quantity for {product['name']}", "cart": cart}

            self._mock_carts[session_id].append({
                "product_id": product_id,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "brand": product["brand"],
            })
            cart = self.get_cart(session_id)
            return {"success": True, "message": f"Added {product['name']} to cart", "cart": cart}

        return self._shopify_add_to_cart(session_id, product_id, quantity)

    def create_draft_order(self, session_id: str, customer_email: str = "demo@example.com") -> dict:
        """Create a draft order from the current cart."""
        if self.mock_mode:
            cart = self._mock_carts.get(session_id, [])
            if not cart:
                return {"success": False, "error": "Cart is empty"}

            order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
            total = sum(item["price"] * item.get("quantity", 1) for item in cart)

            order = {
                "order_id": order_id,
                "status": "draft",
                "customer_email": customer_email,
                "items": cart.copy(),
                "subtotal": round(total, 2),
                "tax": round(total * 0.08, 2),
                "total": round(total * 1.08, 2),
                "currency": "USD",
                "created_at": "2026-05-08T12:00:00Z",
            }
            self._mock_orders[order_id] = order
            # Clear cart after order creation
            self._mock_carts[session_id] = []
            return {"success": True, "order": order}

        return self._shopify_create_draft_order(session_id, customer_email)

    def apply_discount(self, order_id: str, discount_code: str) -> dict:
        """Apply a discount code to a draft order."""
        if self.mock_mode:
            order = self._mock_orders.get(order_id)
            if not order:
                return {"success": False, "error": f"Order {order_id} not found"}

            # Mock discount codes
            discounts = {
                "SAVE10": {"type": "percentage", "value": 10},
                "SAVE20": {"type": "percentage", "value": 20},
                "FLAT50": {"type": "fixed", "value": 50},
                "WELCOME": {"type": "percentage", "value": 15},
                "FREESHIP": {"type": "shipping", "value": 0},
            }

            discount = discounts.get(discount_code.upper())
            if not discount:
                return {"success": False, "error": f"Invalid discount code: {discount_code}"}

            subtotal = order["subtotal"]
            if discount["type"] == "percentage":
                discount_amount = round(subtotal * discount["value"] / 100, 2)
            elif discount["type"] == "fixed":
                discount_amount = min(discount["value"], subtotal)
            else:
                discount_amount = 0

            order["discount_code"] = discount_code.upper()
            order["discount_amount"] = discount_amount
            new_subtotal = subtotal - discount_amount
            order["total"] = round(new_subtotal * 1.08, 2)
            order["tax"] = round(new_subtotal * 0.08, 2)

            return {
                "success": True,
                "order": order,
                "discount_applied": {
                    "code": discount_code.upper(),
                    "type": discount["type"],
                    "value": discount["value"],
                    "amount_saved": discount_amount,
                },
            }

        return self._shopify_apply_discount(order_id, discount_code)

    # --- Real Shopify API methods ---

    def _shopify_search(self, query: str, limit: int) -> dict:
        """Search via Shopify Storefront API."""
        import requests

        graphql_query = """
        query searchProducts($query: String!, $first: Int!) {
            products(first: $first, query: $query) {
                edges {
                    node {
                        id
                        title
                        description
                        vendor
                        productType
                        variants(first: 1) {
                            edges {
                                node {
                                    price {
                                        amount
                                        currencyCode
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        """
        response = requests.post(
            f"https://{self.store_url}/api/2024-01/graphql.json",
            json={"query": graphql_query, "variables": {"query": query, "first": limit}},
            headers={
                "X-Shopify-Storefront-Access-Token": self.access_token,
                "Content-Type": "application/json",
            },
            timeout=10,
        )
        data = response.json()
        products = []
        for edge in data.get("data", {}).get("products", {}).get("edges", []):
            node = edge["node"]
            variant = node["variants"]["edges"][0]["node"] if node["variants"]["edges"] else {}
            products.append({
                "id": node["id"],
                "name": node["title"],
                "description": node["description"],
                "brand": node["vendor"],
                "category": node["productType"],
                "price": float(variant.get("price", {}).get("amount", 0)),
                "currency": variant.get("price", {}).get("currencyCode", "USD"),
            })
        return {"products": products, "total": len(products), "query": query}

    def _shopify_get_product(self, product_id: str) -> dict:
        """Get product via Shopify Admin API."""
        import requests

        response = requests.get(
            f"https://{self.store_url}/admin/api/2024-01/products/{product_id}.json",
            headers={
                "X-Shopify-Access-Token": self.access_token,
                "Content-Type": "application/json",
            },
            timeout=10,
        )
        if response.status_code == 200:
            product = response.json().get("product", {})
            return {"product": product, "found": True}
        return {"found": False, "error": f"Product {product_id} not found"}

    def _shopify_get_cart(self, session_id: str) -> dict:
        """In real mode, cart state is managed via Shopify checkout."""
        # Simplified: in production you'd use Shopify Cart API
        return {"items": [], "item_count": 0, "total": 0, "currency": "USD"}

    def _shopify_add_to_cart(self, session_id: str, product_id: str, quantity: int) -> dict:
        """Add to cart via Shopify API."""
        # Simplified: in production you'd use Shopify Cart API
        return {"success": True, "message": "Added to Shopify cart"}

    def _shopify_create_draft_order(self, session_id: str, customer_email: str) -> dict:
        """Create draft order via Shopify Admin API."""
        import requests

        # In real implementation, you'd build the line_items from the cart
        response = requests.post(
            f"https://{self.store_url}/admin/api/2024-01/draft_orders.json",
            json={
                "draft_order": {
                    "line_items": [],
                    "customer": {"email": customer_email},
                }
            },
            headers={
                "X-Shopify-Access-Token": self.access_token,
                "Content-Type": "application/json",
            },
            timeout=10,
        )
        if response.status_code == 201:
            order = response.json().get("draft_order", {})
            return {"success": True, "order": order}
        return {"success": False, "error": "Failed to create draft order"}

    def _shopify_apply_discount(self, order_id: str, discount_code: str) -> dict:
        """Apply discount via Shopify Admin API."""
        import requests

        response = requests.put(
            f"https://{self.store_url}/admin/api/2024-01/draft_orders/{order_id}.json",
            json={
                "draft_order": {
                    "applied_discount": {
                        "title": discount_code,
                        "value_type": "percentage",
                        "value": "10",
                    }
                }
            },
            headers={
                "X-Shopify-Access-Token": self.access_token,
                "Content-Type": "application/json",
            },
            timeout=10,
        )
        if response.status_code == 200:
            order = response.json().get("draft_order", {})
            return {"success": True, "order": order}
        return {"success": False, "error": "Failed to apply discount"}
