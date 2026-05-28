"""
MCP Server: Payment
Mock payment processing with state machine: created -> confirmed -> completed (or refunded).
"""

import json
import uuid
from datetime import datetime

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("payment")

# In-memory payment store: payment_id -> payment record
payments: dict[str, dict] = {}

# Valid state transitions
VALID_TRANSITIONS = {
    "created": ["confirmed", "cancelled"],
    "confirmed": ["completed", "cancelled"],
    "completed": ["refunded"],
}


@mcp.tool()
def create_payment_intent(amount: float, currency: str = "USD", order_id: str = None) -> str:
    """Create a new payment intent for a given amount. Returns a payment_id.

    Args:
        amount: The payment amount (e.g. 1549.99)
        currency: Currency code (default 'USD')
        order_id: Optional order reference ID
    """
    if amount <= 0:
        return json.dumps({"error": "Amount must be greater than zero"})

    payment_id = f"PAY-{uuid.uuid4().hex[:8].upper()}"
    payment = {
        "payment_id": payment_id,
        "amount": round(amount, 2),
        "currency": currency,
        "status": "created",
        "order_id": order_id,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    payments[payment_id] = payment

    return json.dumps({
        "payment_id": payment_id,
        "amount": payment["amount"],
        "currency": currency,
        "status": "created",
        "message": f"Payment intent created for {currency} {amount:.2f}",
    })


@mcp.tool()
def confirm_payment(payment_id: str, payment_method: str = "card_visa_4242") -> str:
    """Confirm and process a payment. Simulates charging the payment method.

    Args:
        payment_id: The payment ID to confirm (e.g. 'PAY-A1B2C3D4')
        payment_method: Payment method identifier (default mock Visa)
    """
    if payment_id not in payments:
        return json.dumps({"error": f"Payment '{payment_id}' not found"})

    payment = payments[payment_id]
    current_status = payment["status"]

    if "confirmed" not in VALID_TRANSITIONS.get(current_status, []):
        return json.dumps({
            "error": f"Cannot confirm payment in '{current_status}' state",
            "current_status": current_status,
        })

    # Simulate payment processing (always succeeds in mock)
    payment["status"] = "confirmed"
    payment["payment_method"] = payment_method
    payment["confirmed_at"] = datetime.now().isoformat()
    payment["updated_at"] = datetime.now().isoformat()

    # Auto-transition to completed
    payment["status"] = "completed"
    payment["completed_at"] = datetime.now().isoformat()

    return json.dumps({
        "payment_id": payment_id,
        "status": "completed",
        "amount": payment["amount"],
        "currency": payment["currency"],
        "payment_method": payment_method,
        "message": f"Payment of {payment['currency']} {payment['amount']:.2f} completed successfully",
    })


@mcp.tool()
def get_payment_status(payment_id: str) -> str:
    """Check the current status of a payment.

    Args:
        payment_id: The payment ID to check (e.g. 'PAY-A1B2C3D4')
    """
    if payment_id not in payments:
        return json.dumps({"error": f"Payment '{payment_id}' not found"})

    payment = payments[payment_id]
    return json.dumps({
        "payment_id": payment_id,
        "status": payment["status"],
        "amount": payment["amount"],
        "currency": payment["currency"],
        "created_at": payment["created_at"],
        "updated_at": payment["updated_at"],
    })


@mcp.tool()
def issue_refund(payment_id: str, reason: str = "customer_request") -> str:
    """Issue a refund for a completed payment.

    Args:
        payment_id: The payment ID to refund (e.g. 'PAY-A1B2C3D4')
        reason: Reason for the refund
    """
    if payment_id not in payments:
        return json.dumps({"error": f"Payment '{payment_id}' not found"})

    payment = payments[payment_id]
    current_status = payment["status"]

    if "refunded" not in VALID_TRANSITIONS.get(current_status, []):
        return json.dumps({
            "error": f"Cannot refund payment in '{current_status}' state. Must be 'completed'.",
            "current_status": current_status,
        })

    refund_id = f"RFD-{uuid.uuid4().hex[:8].upper()}"
    payment["status"] = "refunded"
    payment["refund_id"] = refund_id
    payment["refund_reason"] = reason
    payment["refunded_at"] = datetime.now().isoformat()
    payment["updated_at"] = datetime.now().isoformat()

    return json.dumps({
        "refund_id": refund_id,
        "payment_id": payment_id,
        "amount": payment["amount"],
        "currency": payment["currency"],
        "status": "refunded",
        "reason": reason,
        "message": f"Refund of {payment['currency']} {payment['amount']:.2f} processed",
    })


if __name__ == "__main__":
    mcp.run()
