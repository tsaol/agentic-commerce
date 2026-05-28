"""
Tests for Lab 3: MCP Server Integration

Verifies:
1. Each MCP server starts and lists its tools
2. Tool calls return expected results
3. Full flow (search -> stock -> reserve -> pay -> checkout) works
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

sys.path.insert(0, str(Path(__file__).parents[1]))

BASE_DIR = Path(__file__).parent / "mcp_servers"


def server_params(filename: str) -> StdioServerParameters:
    return StdioServerParameters(command="python3", args=[str(BASE_DIR / filename)])


async def test_commerce_server():
    """Test commerce server tools."""
    print("\n=== Testing Commerce Server ===")
    async with stdio_client(server_params("commerce_server.py")) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()

            # List tools
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"  Tools: {tool_names}")
            assert "search_products" in tool_names
            assert "get_product_details" in tool_names
            assert "add_to_cart" in tool_names
            assert "view_cart" in tool_names
            assert "checkout" in tool_names
            print("  [PASS] All expected tools present")

            # Search products
            result = await session.call_tool("search_products", {"query": "laptop"})
            data = json.loads(result.content[0].text)
            assert data["count"] > 0
            print(f"  [PASS] search_products: found {data['count']} results")

            # Get product details
            result = await session.call_tool("get_product_details", {"product_id": "LP-001"})
            data = json.loads(result.content[0].text)
            assert data["id"] == "LP-001"
            assert data["name"] == "ThinkPad X1 Carbon Gen 12"
            print(f"  [PASS] get_product_details: {data['name']}")

            # Add to cart
            result = await session.call_tool("add_to_cart", {"product_id": "LP-001"})
            data = json.loads(result.content[0].text)
            assert data["cart_size"] == 1
            print(f"  [PASS] add_to_cart: {data['message']}")

            # View cart
            result = await session.call_tool("view_cart", {})
            data = json.loads(result.content[0].text)
            assert data["item_count"] == 1
            assert data["total"] == 1549.99
            print(f"  [PASS] view_cart: {data['item_count']} item(s), total ${data['total']}")

            # Checkout
            result = await session.call_tool("checkout", {})
            data = json.loads(result.content[0].text)
            assert data["status"] == "confirmed"
            assert data["total"] == 1549.99
            print(f"  [PASS] checkout: order {data['order_id']}")

            # Cart should be empty now
            result = await session.call_tool("view_cart", {})
            data = json.loads(result.content[0].text)
            assert data["total"] == 0
            print("  [PASS] Cart empty after checkout")


async def test_inventory_server():
    """Test inventory server tools."""
    print("\n=== Testing Inventory Server ===")
    async with stdio_client(server_params("inventory_server.py")) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()

            # List tools
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"  Tools: {tool_names}")
            assert "check_stock" in tool_names
            assert "reserve_item" in tool_names
            assert "get_warehouse_info" in tool_names
            assert "release_reservation" in tool_names
            print("  [PASS] All expected tools present")

            # Check stock
            result = await session.call_tool("check_stock", {"product_id": "LP-001"})
            data = json.loads(result.content[0].text)
            assert data["in_stock"] is True
            assert data["available_quantity"] == 34
            print(f"  [PASS] check_stock: {data['available_quantity']} units")

            # Reserve item
            result = await session.call_tool("reserve_item", {"product_id": "LP-001", "quantity": 1})
            data = json.loads(result.content[0].text)
            assert data["status"] == "active"
            reservation_id = data["reservation_id"]
            assert data["remaining_stock"] == 33
            print(f"  [PASS] reserve_item: {reservation_id}")

            # Get warehouse info
            result = await session.call_tool("get_warehouse_info", {"product_id": "LP-001"})
            data = json.loads(result.content[0].text)
            assert data["warehouse_id"] == "US-WEST"
            print(f"  [PASS] get_warehouse_info: ships from {data['warehouse_location']}")

            # Release reservation
            result = await session.call_tool("release_reservation", {"reservation_id": reservation_id})
            data = json.loads(result.content[0].text)
            assert data["status"] == "released"
            assert data["new_available_quantity"] == 34
            print(f"  [PASS] release_reservation: stock restored to {data['new_available_quantity']}")


async def test_payment_server():
    """Test payment server tools."""
    print("\n=== Testing Payment Server ===")
    async with stdio_client(server_params("payment_server.py")) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()

            # List tools
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"  Tools: {tool_names}")
            assert "create_payment_intent" in tool_names
            assert "confirm_payment" in tool_names
            assert "get_payment_status" in tool_names
            assert "issue_refund" in tool_names
            print("  [PASS] All expected tools present")

            # Create payment intent
            result = await session.call_tool("create_payment_intent", {"amount": 1549.99, "currency": "USD"})
            data = json.loads(result.content[0].text)
            assert data["status"] == "created"
            payment_id = data["payment_id"]
            print(f"  [PASS] create_payment_intent: {payment_id}")

            # Check status
            result = await session.call_tool("get_payment_status", {"payment_id": payment_id})
            data = json.loads(result.content[0].text)
            assert data["status"] == "created"
            print(f"  [PASS] get_payment_status: {data['status']}")

            # Confirm payment
            result = await session.call_tool("confirm_payment", {"payment_id": payment_id})
            data = json.loads(result.content[0].text)
            assert data["status"] == "completed"
            print(f"  [PASS] confirm_payment: {data['status']}")

            # Issue refund
            result = await session.call_tool("issue_refund", {"payment_id": payment_id, "reason": "test"})
            data = json.loads(result.content[0].text)
            assert data["status"] == "refunded"
            print(f"  [PASS] issue_refund: {data['refund_id']}")

            # Verify final status
            result = await session.call_tool("get_payment_status", {"payment_id": payment_id})
            data = json.loads(result.content[0].text)
            assert data["status"] == "refunded"
            print(f"  [PASS] Final status: {data['status']}")


async def test_full_flow():
    """Test the complete multi-server flow: search -> stock -> reserve -> pay -> checkout."""
    print("\n=== Testing Full Multi-Server Flow ===")

    async with stdio_client(server_params("commerce_server.py")) as commerce_streams, \
               stdio_client(server_params("inventory_server.py")) as inventory_streams, \
               stdio_client(server_params("payment_server.py")) as payment_streams:

        async with ClientSession(*commerce_streams) as commerce, \
                   ClientSession(*inventory_streams) as inventory, \
                   ClientSession(*payment_streams) as payment:

            await commerce.initialize()
            await inventory.initialize()
            await payment.initialize()

            # 1. Search for a laptop (commerce)
            result = await commerce.call_tool("search_products", {"query": "laptop", "max_price": 1600})
            data = json.loads(result.content[0].text)
            product_id = data["products"][0]["id"]
            product_price = data["products"][0]["price"]
            print(f"  1. Search: found {data['count']} laptops, picking {product_id} (${product_price})")

            # 2. Check stock (inventory)
            result = await inventory.call_tool("check_stock", {"product_id": product_id})
            data = json.loads(result.content[0].text)
            assert data["in_stock"] is True
            print(f"  2. Stock: {data['available_quantity']} units available")

            # 3. Reserve item (inventory)
            result = await inventory.call_tool("reserve_item", {"product_id": product_id, "quantity": 1})
            data = json.loads(result.content[0].text)
            reservation_id = data["reservation_id"]
            print(f"  3. Reserved: {reservation_id}")

            # 4. Add to cart (commerce)
            result = await commerce.call_tool("add_to_cart", {"product_id": product_id})
            data = json.loads(result.content[0].text)
            print(f"  4. Cart: {data['message']}")

            # 5. Create payment (payment)
            result = await payment.call_tool("create_payment_intent", {"amount": product_price})
            data = json.loads(result.content[0].text)
            payment_id = data["payment_id"]
            print(f"  5. Payment created: {payment_id}")

            # 6. Confirm payment (payment)
            result = await payment.call_tool("confirm_payment", {"payment_id": payment_id})
            data = json.loads(result.content[0].text)
            assert data["status"] == "completed"
            print(f"  6. Payment confirmed: {data['status']}")

            # 7. Checkout (commerce)
            result = await commerce.call_tool("checkout", {})
            data = json.loads(result.content[0].text)
            assert data["status"] == "confirmed"
            print(f"  7. Checkout complete: order {data['order_id']}")

            print("\n  [PASS] Full multi-server flow completed successfully!")


async def run_all_tests():
    """Run all test suites."""
    print("=" * 60)
    print("Lab 3: MCP Server Integration Tests")
    print("=" * 60)

    await test_commerce_server()
    await test_inventory_server()
    await test_payment_server()
    await test_full_flow()

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
