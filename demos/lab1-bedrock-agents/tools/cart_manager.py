import json
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[2]))
from shared.mock_catalog import MockCatalog

catalog = MockCatalog()

_cart: list[dict] = []

CART_MANAGER_TOOL = {
    "toolSpec": {
        "name": "cart_action",
        "description": "Manage the shopping cart: add items, remove items, view cart, or clear cart.",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["add", "remove", "view", "clear"],
                        "description": "The cart action to perform"
                    },
                    "product_id": {
                        "type": "string",
                        "description": "Product ID (required for add/remove)"
                    },
                    "quantity": {
                        "type": "integer",
                        "description": "Quantity (default: 1)"
                    }
                },
                "required": ["action"]
            }
        }
    }
}


def handle_cart_action(input_data: dict) -> str:
    action = input_data["action"]
    product_id = input_data.get("product_id", "")
    quantity = input_data.get("quantity", 1)

    if action == "add":
        product = catalog.get_product(product_id)
        if not product:
            return json.dumps({"error": f"Product {product_id} not found"})
        if not product["in_stock"]:
            return json.dumps({"error": f"{product['name']} is out of stock"})
        existing = next((item for item in _cart if item["id"] == product_id), None)
        if existing:
            existing["qty"] += quantity
        else:
            _cart.append({"id": product_id, "name": product["name"], "price": product["price"], "qty": quantity})
        total = sum(item["price"] * item["qty"] for item in _cart)
        return json.dumps({"message": f"Added {quantity}x {product['name']} to cart", "cart_total": total, "cart_items": len(_cart)})

    elif action == "remove":
        item = next((item for item in _cart if item["id"] == product_id), None)
        if not item:
            return json.dumps({"error": f"Product {product_id} not in cart"})
        _cart.remove(item)
        total = sum(item["price"] * item["qty"] for item in _cart)
        return json.dumps({"message": f"Removed {item['name']} from cart", "cart_total": total})

    elif action == "view":
        if not _cart:
            return json.dumps({"message": "Cart is empty", "items": [], "total": 0})
        total = sum(item["price"] * item["qty"] for item in _cart)
        return json.dumps({"items": _cart, "total": total, "item_count": len(_cart)})

    elif action == "clear":
        _cart.clear()
        return json.dumps({"message": "Cart cleared"})

    return json.dumps({"error": f"Unknown action: {action}"})
