"""
MCP Server: Inventory
Manages stock checking, reservations, and warehouse information.
"""

import json
import uuid
from datetime import datetime

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("inventory")

# In-memory stock database (product_id -> available qty)
stock_db: dict[str, int] = {
    "WE-001": 156, "WE-002": 89, "WE-003": 432, "WE-004": 23, "WE-005": 201,
    "LP-001": 34, "LP-002": 67, "LP-003": 12, "LP-004": 45, "LP-005": 178,
    "PH-001": 89, "PH-002": 123, "PH-003": 56, "PH-004": 98, "PH-005": 67,
    "HM-001": 34, "HM-002": 56, "HM-003": 234, "HM-004": 189, "HM-005": 145,
    "FT-001": 78, "FT-002": 112, "FT-003": 56, "FT-004": 134, "FT-005": 45,
    "OD-001": 34, "OD-002": 23, "OD-003": 67, "OD-004": 12, "OD-005": 234,
    "BK-001": 456, "BK-002": 34,
    "GM-001": 23, "GM-002": 45, "GM-003": 67,
    "WL-001": 34, "WL-002": 89, "WL-003": 123,
    "BB-001": 23, "BB-002": 345, "BB-003": 67,
    "PT-001": 89, "PT-002": 34,
    "SP-001": 56, "SP-002": 12, "SP-003": 23,
    "TL-001": 134, "TL-002": 89, "TL-003": 234,
    "HE-001": 156, "HE-002": 78,
}

# Reservations: reservation_id -> {product_id, quantity, timestamp}
reservations: dict[str, dict] = {}

# Warehouse info
WAREHOUSES = {
    "US-WEST": {"location": "Los Angeles, CA", "shipping_days": 2},
    "US-EAST": {"location": "Newark, NJ", "shipping_days": 3},
    "US-CENTRAL": {"location": "Dallas, TX", "shipping_days": 2},
}


@mcp.tool()
def check_stock(product_id: str) -> str:
    """Check if a product is available in stock and get the quantity.

    Args:
        product_id: The product ID to check (e.g. 'LP-001')
    """
    if product_id not in stock_db:
        return json.dumps({"error": f"Product '{product_id}' not found in inventory"})

    qty = stock_db[product_id]
    return json.dumps({
        "product_id": product_id,
        "available_quantity": qty,
        "in_stock": qty > 0,
        "low_stock": qty < 10,
    })


@mcp.tool()
def reserve_item(product_id: str, quantity: int = 1) -> str:
    """Reserve stock for a pending order. Returns a reservation ID.

    Args:
        product_id: The product ID to reserve
        quantity: Number of units to reserve (default 1)
    """
    if product_id not in stock_db:
        return json.dumps({"error": f"Product '{product_id}' not found in inventory"})

    available = stock_db[product_id]
    if available < quantity:
        return json.dumps({
            "error": f"Insufficient stock. Requested {quantity}, available {available}",
            "available_quantity": available,
        })

    # Deduct from available stock
    stock_db[product_id] -= quantity

    reservation_id = f"RSV-{uuid.uuid4().hex[:8].upper()}"
    reservations[reservation_id] = {
        "product_id": product_id,
        "quantity": quantity,
        "timestamp": datetime.now().isoformat(),
        "status": "active",
    }

    return json.dumps({
        "reservation_id": reservation_id,
        "product_id": product_id,
        "quantity": quantity,
        "status": "active",
        "message": f"Reserved {quantity} unit(s) of {product_id}",
        "remaining_stock": stock_db[product_id],
    })


@mcp.tool()
def get_warehouse_info(product_id: str) -> str:
    """Get warehouse location and estimated shipping time for a product.

    Args:
        product_id: The product ID to look up
    """
    if product_id not in stock_db:
        return json.dumps({"error": f"Product '{product_id}' not found in inventory"})

    # Assign warehouse based on product prefix
    prefix = product_id.split("-")[0]
    if prefix in ("WE", "LP", "GM"):
        warehouse_id = "US-WEST"
    elif prefix in ("PH", "BK", "WL"):
        warehouse_id = "US-EAST"
    else:
        warehouse_id = "US-CENTRAL"

    wh = WAREHOUSES[warehouse_id]
    return json.dumps({
        "product_id": product_id,
        "warehouse_id": warehouse_id,
        "warehouse_location": wh["location"],
        "estimated_shipping_days": wh["shipping_days"],
        "ships_from": wh["location"],
    })


@mcp.tool()
def release_reservation(reservation_id: str) -> str:
    """Cancel a reservation and return stock to available inventory.

    Args:
        reservation_id: The reservation ID to cancel (e.g. 'RSV-A1B2C3D4')
    """
    if reservation_id not in reservations:
        return json.dumps({"error": f"Reservation '{reservation_id}' not found"})

    reservation = reservations[reservation_id]
    if reservation["status"] != "active":
        return json.dumps({"error": f"Reservation is already {reservation['status']}"})

    # Return stock
    product_id = reservation["product_id"]
    quantity = reservation["quantity"]
    stock_db[product_id] += quantity

    reservation["status"] = "released"
    return json.dumps({
        "reservation_id": reservation_id,
        "status": "released",
        "message": f"Released {quantity} unit(s) of {product_id} back to inventory",
        "new_available_quantity": stock_db[product_id],
    })


if __name__ == "__main__":
    mcp.run()
