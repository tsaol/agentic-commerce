"""
MCP Server: Commerce
Exposes product search, details, cart management, and checkout tools.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))
from shared.mock_catalog import MockCatalog

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("commerce")
catalog = MockCatalog()

# In-memory cart
cart: list[dict] = []


@mcp.tool()
def search_products(query: str, max_price: float = None, category: str = None) -> str:
    """Search the product catalog by keyword, optional max price, and optional category.

    Args:
        query: Search keywords (e.g. 'laptop', 'wireless earbuds')
        max_price: Maximum price filter (optional)
        category: Category filter like 'electronics', 'computers', 'phones' (optional)
    """
    results = catalog.search(query=query, max_price=max_price, category=category or "")
    if not results:
        return json.dumps({"message": "No products found matching your query.", "products": []})
    return json.dumps({"products": results, "count": len(results)})


@mcp.tool()
def get_product_details(product_id: str) -> str:
    """Get full details for a specific product by its ID.

    Args:
        product_id: The product ID (e.g. 'LP-001', 'WE-003')
    """
    product = catalog.get_product(product_id)
    if not product:
        return json.dumps({"error": f"Product '{product_id}' not found"})
    return json.dumps(product)


@mcp.tool()
def add_to_cart(product_id: str, quantity: int = 1) -> str:
    """Add a product to the shopping cart.

    Args:
        product_id: The product ID to add
        quantity: How many to add (default 1)
    """
    product = catalog.get_product(product_id)
    if not product:
        return json.dumps({"error": f"Product '{product_id}' not found"})

    # Check if already in cart
    for item in cart:
        if item["product_id"] == product_id:
            item["quantity"] += quantity
            return json.dumps({
                "message": f"Updated quantity of '{product['name']}' to {item['quantity']}",
                "cart_size": len(cart),
            })

    cart.append({
        "product_id": product_id,
        "name": product["name"],
        "price": product["price"],
        "quantity": quantity,
    })
    return json.dumps({
        "message": f"Added '{product['name']}' (x{quantity}) to cart",
        "cart_size": len(cart),
    })


@mcp.tool()
def view_cart() -> str:
    """View all items currently in the shopping cart."""
    if not cart:
        return json.dumps({"message": "Cart is empty", "items": [], "total": 0})

    total = sum(item["price"] * item["quantity"] for item in cart)
    return json.dumps({
        "items": cart,
        "total": round(total, 2),
        "item_count": len(cart),
    })


@mcp.tool()
def checkout() -> str:
    """Finalize the purchase for all items in the cart. Returns an order summary."""
    if not cart:
        return json.dumps({"error": "Cannot checkout with an empty cart"})

    total = sum(item["price"] * item["quantity"] for item in cart)
    order = {
        "order_id": "ORD-" + "".join([item["product_id"][:2] for item in cart]) + "-001",
        "items": list(cart),
        "total": round(total, 2),
        "status": "confirmed",
        "message": "Order placed successfully!",
    }

    cart.clear()
    return json.dumps(order)


if __name__ == "__main__":
    mcp.run()
