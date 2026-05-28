"""
Lab 2 - Shopify Webhook Handler Lambda

Receives webhooks from Shopify (order.created, order.fulfilled, etc.).
Validates HMAC signature and routes to appropriate handler.
Updates DynamoDB session with order status changes.
"""

import os
import json
import hmac
import hashlib
import base64
import time
import boto3

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"
SESSIONS_TABLE = os.getenv("SESSIONS_TABLE", "lab2-sessions")
SHOPIFY_WEBHOOK_SECRET = os.getenv("SHOPIFY_WEBHOOK_SECRET", "")

dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION_NAME", "us-west-2"))
table = dynamodb.Table(SESSIONS_TABLE)


def lambda_handler(event, context):
    """
    Handle incoming Shopify webhook.

    Headers include:
    - X-Shopify-Topic: e.g., "orders/create", "orders/fulfilled"
    - X-Shopify-Hmac-Sha256: HMAC signature for validation
    - X-Shopify-Shop-Domain: store domain
    """
    headers = event.get("headers", {})
    body = event.get("body", "")

    # Normalize header keys to lowercase
    headers_lower = {k.lower(): v for k, v in headers.items()}

    topic = headers_lower.get("x-shopify-topic", "")
    hmac_header = headers_lower.get("x-shopify-hmac-sha256", "")
    shop_domain = headers_lower.get("x-shopify-shop-domain", "")

    print(f"Webhook received: topic={topic}, shop={shop_domain}")

    # Validate HMAC signature (skip in mock mode)
    if not MOCK_MODE and SHOPIFY_WEBHOOK_SECRET:
        if not verify_hmac(body, hmac_header):
            print("HMAC validation failed")
            return response(401, {"error": "Invalid HMAC signature"})

    # Parse webhook body
    try:
        payload = json.loads(body) if isinstance(body, str) else body
    except (json.JSONDecodeError, TypeError):
        return response(400, {"error": "Invalid JSON body"})

    # Route to appropriate handler
    result = route_webhook(topic, payload)

    return response(200, result)


def verify_hmac(body: str, hmac_header: str) -> bool:
    """Verify Shopify webhook HMAC-SHA256 signature."""
    if not hmac_header or not SHOPIFY_WEBHOOK_SECRET:
        return False

    # Compute expected HMAC
    body_bytes = body.encode("utf-8") if isinstance(body, str) else body
    computed = hmac.new(
        SHOPIFY_WEBHOOK_SECRET.encode("utf-8"),
        body_bytes,
        hashlib.sha256,
    ).digest()
    computed_b64 = base64.b64encode(computed).decode("utf-8")

    return hmac.compare_digest(computed_b64, hmac_header)


def route_webhook(topic: str, payload: dict) -> dict:
    """Route webhook to the appropriate handler based on topic."""
    handlers = {
        "orders/create": handle_order_created,
        "orders/fulfilled": handle_order_fulfilled,
        "orders/cancelled": handle_order_cancelled,
        "orders/paid": handle_order_paid,
    }

    handler = handlers.get(topic)
    if handler:
        return handler(payload)

    print(f"Unhandled webhook topic: {topic}")
    return {"status": "ignored", "topic": topic}


def handle_order_created(payload: dict) -> dict:
    """Handle orders/create webhook."""
    order_id = payload.get("id", "unknown")
    email = payload.get("email", "")
    total = payload.get("total_price", "0")
    items_count = len(payload.get("line_items", []))

    print(f"Order created: {order_id}, email={email}, total={total}, items={items_count}")

    # Find and update the session associated with this order
    update_order_in_session(order_id, "created", payload)

    return {
        "status": "processed",
        "event": "order_created",
        "order_id": order_id,
    }


def handle_order_fulfilled(payload: dict) -> dict:
    """Handle orders/fulfilled webhook."""
    order_id = payload.get("id", "unknown")
    tracking = payload.get("fulfillments", [{}])[0].get("tracking_number", "")

    print(f"Order fulfilled: {order_id}, tracking={tracking}")

    update_order_in_session(order_id, "fulfilled", {
        "tracking_number": tracking,
        "fulfilled_at": payload.get("updated_at"),
    })

    return {
        "status": "processed",
        "event": "order_fulfilled",
        "order_id": order_id,
        "tracking_number": tracking,
    }


def handle_order_cancelled(payload: dict) -> dict:
    """Handle orders/cancelled webhook."""
    order_id = payload.get("id", "unknown")
    reason = payload.get("cancel_reason", "unknown")

    print(f"Order cancelled: {order_id}, reason={reason}")

    update_order_in_session(order_id, "cancelled", {"reason": reason})

    return {
        "status": "processed",
        "event": "order_cancelled",
        "order_id": order_id,
    }


def handle_order_paid(payload: dict) -> dict:
    """Handle orders/paid webhook."""
    order_id = payload.get("id", "unknown")
    print(f"Order paid: {order_id}")

    update_order_in_session(order_id, "paid", payload)

    return {
        "status": "processed",
        "event": "order_paid",
        "order_id": order_id,
    }


def update_order_in_session(order_id: str, status: str, details: dict):
    """
    Scan for session with this order and update status.
    In production, you'd use a GSI on order_id.
    """
    try:
        # For simplicity in the lab, we use a scan.
        # In production, add a GSI on order_id.
        scan_response = table.scan(
            FilterExpression="contains(messages, :order_id)",
            ExpressionAttributeValues={":order_id": str(order_id)},
            Limit=10,
        )

        for item in scan_response.get("Items", []):
            session_id = item["session_id"]
            table.update_item(
                Key={"session_id": session_id},
                UpdateExpression="SET order_status = :status, webhook_update = :details, updated_at = :ts",
                ExpressionAttributeValues={
                    ":status": status,
                    ":details": json.dumps(details, default=str),
                    ":ts": int(time.time()),
                },
            )
            print(f"Updated session {session_id} with order status: {status}")

    except Exception as e:
        print(f"Warning: Failed to update session for order {order_id}: {e}")


def response(status_code: int, body: dict) -> dict:
    """Format API Gateway response."""
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=str),
    }
