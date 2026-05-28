"""
Lab 2 - Order Processor Lambda

Processes order creation events from EventBridge.
In real mode: calls Shopify Admin API to finalize orders.
In mock mode: logs the order confirmation.
"""

import os
import json
import time
import boto3

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"
SESSIONS_TABLE = os.getenv("SESSIONS_TABLE", "lab2-sessions")
SHOPIFY_STORE_URL = os.getenv("SHOPIFY_STORE_URL", "")
SHOPIFY_ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN", "")

dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION_NAME", "us-west-2"))
table = dynamodb.Table(SESSIONS_TABLE)


def lambda_handler(event, context):
    """
    Handle EventBridge event for order creation.

    Event structure:
    {
        "source": "agentic-commerce",
        "detail-type": "OrderCreated",
        "detail": {
            "order_id": "ORD-ABC12345",
            "session_id": "uuid",
            "customer_email": "demo@example.com",
            "items": [...],
            "total": 123.45
        }
    }
    """
    print(f"Processing order event: {json.dumps(event, default=str)}")

    detail = event.get("detail", {})
    order_id = detail.get("order_id", "unknown")
    session_id = detail.get("session_id", "")
    customer_email = detail.get("customer_email", "demo@example.com")
    items = detail.get("items", [])
    total = detail.get("total", 0)

    if MOCK_MODE:
        result = process_mock_order(order_id, customer_email, items, total)
    else:
        result = process_shopify_order(order_id, customer_email, items, total)

    # Update session with order status
    if session_id:
        update_session_order_status(session_id, order_id, result)

    return {
        "statusCode": 200,
        "body": json.dumps(result, default=str),
    }


def process_mock_order(order_id: str, customer_email: str,
                       items: list, total: float) -> dict:
    """Process order in mock mode - just log it."""
    print(f"[MOCK] Finalizing order {order_id}")
    print(f"[MOCK] Customer: {customer_email}")
    print(f"[MOCK] Items: {len(items)}")
    print(f"[MOCK] Total: ${total:.2f}")
    print(f"[MOCK] Sending confirmation email to {customer_email}")

    return {
        "order_id": order_id,
        "status": "confirmed",
        "confirmation_sent": True,
        "message": f"Order {order_id} confirmed. Confirmation sent to {customer_email}.",
    }


def process_shopify_order(order_id: str, customer_email: str,
                          items: list, total: float) -> dict:
    """Finalize order via Shopify Admin API."""
    import requests

    try:
        # Complete the draft order in Shopify
        response = requests.put(
            f"https://{SHOPIFY_STORE_URL}/admin/api/2024-01/draft_orders/{order_id}/complete.json",
            headers={
                "X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN,
                "Content-Type": "application/json",
            },
            json={"payment_pending": False},
            timeout=10,
        )

        if response.status_code == 200:
            shopify_order = response.json().get("draft_order", {})
            return {
                "order_id": order_id,
                "shopify_order_id": shopify_order.get("order_id"),
                "status": "confirmed",
                "confirmation_sent": True,
                "message": f"Order finalized in Shopify. Confirmation sent to {customer_email}.",
            }
        else:
            return {
                "order_id": order_id,
                "status": "failed",
                "error": f"Shopify API returned {response.status_code}: {response.text}",
            }

    except Exception as e:
        return {
            "order_id": order_id,
            "status": "failed",
            "error": str(e),
        }


def update_session_order_status(session_id: str, order_id: str, result: dict):
    """Update the session record with order processing result."""
    try:
        table.update_item(
            Key={"session_id": session_id},
            UpdateExpression="SET order_status = :status, order_result = :result, updated_at = :ts",
            ExpressionAttributeValues={
                ":status": result.get("status", "unknown"),
                ":result": json.dumps(result, default=str),
                ":ts": int(time.time()),
            },
        )
    except Exception as e:
        print(f"Warning: Failed to update session order status: {e}")
