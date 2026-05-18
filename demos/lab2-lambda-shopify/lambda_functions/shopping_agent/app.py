"""
Lab 2 - Shopping Agent Lambda Handler

Main Lambda function that implements the Bedrock Converse API tool loop.
State is persisted in DynamoDB between invocations.
Tools call Shopify APIs (or mock data in MOCK_MODE).
"""

import os
import json
import uuid
import time
import boto3

from shopify_client import ShopifyClient

# --- Configuration ---
MODEL_ID = os.getenv("MODEL_ID", "global.anthropic.claude-sonnet-4-6-v1")
REGION = os.getenv("AWS_REGION_NAME", "us-west-2")
SESSIONS_TABLE = os.getenv("SESSIONS_TABLE", "lab2-sessions")
MAX_TURNS = int(os.getenv("MAX_TURNS", "10"))
SESSION_TTL_HOURS = 24

# --- Clients ---
bedrock = boto3.client("bedrock-runtime", region_name=REGION)
dynamodb = boto3.resource("dynamodb", region_name=REGION)
table = dynamodb.Table(SESSIONS_TABLE)
shopify = ShopifyClient()

# --- System Prompt ---
SYSTEM_PROMPT = """You are a shopping assistant for an online store. You help customers:
- Search and discover products
- Get product details and comparisons
- Manage their shopping cart
- Apply discount codes
- Complete purchases

Be concise, friendly, and proactive. Use your tools to fulfill requests rather than
asking unnecessary clarifying questions. When showing products, highlight key differences
to help customers decide.

Available discount codes for testing: SAVE10, SAVE20, FLAT50, WELCOME, FREESHIP"""

# --- Tool Definitions (Bedrock Converse format) ---
TOOLS = [
    {
        "toolSpec": {
            "name": "search_products",
            "description": "Search the product catalog. Use this when customers ask about products, want recommendations, or are browsing.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query (product name, type, or keywords)"
                        },
                        "category": {
                            "type": "string",
                            "description": "Filter by category: electronics, computers, phones, home, fashion, outdoor, books, gaming, wearables, baby, pets, sports, tools, health"
                        },
                        "max_price": {
                            "type": "number",
                            "description": "Maximum price filter"
                        },
                        "min_rating": {
                            "type": "number",
                            "description": "Minimum rating filter (1-5)"
                        }
                    },
                    "required": []
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_product_details",
            "description": "Get detailed information about a specific product by its ID.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "The product ID (e.g., WE-001, LP-002)"
                        }
                    },
                    "required": ["product_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_cart",
            "description": "View the current shopping cart contents and total.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "add_to_cart",
            "description": "Add a product to the shopping cart.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "The product ID to add"
                        },
                        "quantity": {
                            "type": "integer",
                            "description": "Quantity to add (default 1)",
                            "default": 1
                        }
                    },
                    "required": ["product_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "create_order",
            "description": "Create an order from the current cart. Use this when the customer wants to checkout.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "customer_email": {
                            "type": "string",
                            "description": "Customer email for order confirmation",
                            "default": "demo@example.com"
                        }
                    },
                    "required": []
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "apply_discount",
            "description": "Apply a discount code to the current draft order.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "order_id": {
                            "type": "string",
                            "description": "The order ID to apply discount to"
                        },
                        "discount_code": {
                            "type": "string",
                            "description": "The discount code (e.g., SAVE10, SAVE20, WELCOME)"
                        }
                    },
                    "required": ["order_id", "discount_code"]
                }
            }
        }
    },
]


def lambda_handler(event, context):
    """Main Lambda entry point."""
    http_method = event.get("requestContext", {}).get("http", {}).get("method", "POST")
    path = event.get("requestContext", {}).get("http", {}).get("path", "")

    if "session" in path and http_method == "GET":
        return handle_get_session(event)

    return handle_chat(event)


def handle_chat(event):
    """Handle a chat message - run the Converse API tool loop."""
    try:
        body = json.loads(event.get("body", "{}"))
    except (json.JSONDecodeError, TypeError):
        body = {}

    user_message = body.get("message", "")
    session_id = body.get("session_id", str(uuid.uuid4()))

    if not user_message:
        return response_json(400, {"error": "Missing 'message' field"})

    # Load conversation from DynamoDB
    messages = load_session(session_id)

    # Add user message
    messages.append({"role": "user", "content": [{"text": user_message}]})

    # Run Converse API tool loop
    total_input_tokens = 0
    total_output_tokens = 0

    for _ in range(MAX_TURNS):
        converse_response = bedrock.converse(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=messages,
            toolConfig={"tools": TOOLS},
            inferenceConfig={"temperature": 0.3},
        )

        # Track tokens
        usage = converse_response.get("usage", {})
        total_input_tokens += usage.get("inputTokens", 0)
        total_output_tokens += usage.get("outputTokens", 0)

        stop_reason = converse_response["stopReason"]
        output_message = converse_response["output"]["message"]
        messages.append(output_message)

        if stop_reason == "tool_use":
            # Execute tools and feed results back
            tool_results = execute_tools(output_message, session_id)
            messages.append({"role": "user", "content": tool_results})
        elif stop_reason == "end_turn":
            # Final response
            assistant_text = extract_text(output_message)
            save_session(session_id, messages)

            return response_json(200, {
                "session_id": session_id,
                "response": assistant_text,
                "usage": {
                    "input_tokens": total_input_tokens,
                    "output_tokens": total_output_tokens,
                },
            })
        else:
            # Unexpected stop reason
            assistant_text = extract_text(output_message)
            save_session(session_id, messages)
            return response_json(200, {
                "session_id": session_id,
                "response": assistant_text,
                "usage": {
                    "input_tokens": total_input_tokens,
                    "output_tokens": total_output_tokens,
                },
            })

    # Max turns reached
    save_session(session_id, messages)
    return response_json(200, {
        "session_id": session_id,
        "response": "I've reached the maximum number of steps. Please try again with a simpler request.",
        "usage": {
            "input_tokens": total_input_tokens,
            "output_tokens": total_output_tokens,
        },
    })


def handle_get_session(event):
    """Return session conversation history."""
    path_params = event.get("pathParameters", {}) or {}
    session_id = path_params.get("session_id", "")

    if not session_id:
        return response_json(400, {"error": "Missing session_id"})

    messages = load_session(session_id)
    return response_json(200, {"session_id": session_id, "messages": messages})


def execute_tools(message: dict, session_id: str) -> list[dict]:
    """Execute all tool calls in a message and return results."""
    results = []
    for block in message["content"]:
        if "toolUse" in block:
            tool_use = block["toolUse"]
            tool_name = tool_use["name"]
            tool_input = tool_use["input"]
            tool_id = tool_use["toolUseId"]

            result = run_tool(tool_name, tool_input, session_id)

            results.append({
                "toolResult": {
                    "toolUseId": tool_id,
                    "content": [{"json": result}],
                }
            })
    return results


def run_tool(tool_name: str, tool_input: dict, session_id: str) -> dict:
    """Route tool calls to the appropriate handler."""
    try:
        if tool_name == "search_products":
            return shopify.search_products(
                query=tool_input.get("query", ""),
                category=tool_input.get("category", ""),
                max_price=tool_input.get("max_price"),
                min_rating=tool_input.get("min_rating"),
            )
        elif tool_name == "get_product_details":
            return shopify.get_product(tool_input["product_id"])
        elif tool_name == "get_cart":
            return shopify.get_cart(session_id)
        elif tool_name == "add_to_cart":
            return shopify.add_to_cart(
                session_id,
                tool_input["product_id"],
                tool_input.get("quantity", 1),
            )
        elif tool_name == "create_order":
            return shopify.create_draft_order(
                session_id,
                tool_input.get("customer_email", "demo@example.com"),
            )
        elif tool_name == "apply_discount":
            return shopify.apply_discount(
                tool_input["order_id"],
                tool_input["discount_code"],
            )
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}


def extract_text(message: dict) -> str:
    """Extract text blocks from a Converse API message."""
    parts = []
    for block in message["content"]:
        if "text" in block:
            parts.append(block["text"])
    return "\n".join(parts)


# --- DynamoDB Session Management ---

def load_session(session_id: str) -> list[dict]:
    """Load conversation messages from DynamoDB."""
    try:
        response = table.get_item(Key={"session_id": session_id})
        item = response.get("Item")
        if item:
            return json.loads(item.get("messages", "[]"))
    except Exception:
        pass
    return []


def save_session(session_id: str, messages: list[dict]):
    """Save conversation messages to DynamoDB."""
    try:
        ttl = int(time.time()) + (SESSION_TTL_HOURS * 3600)
        table.put_item(Item={
            "session_id": session_id,
            "messages": json.dumps(messages, default=str),
            "ttl": ttl,
            "updated_at": int(time.time()),
        })
    except Exception as e:
        print(f"Warning: Failed to save session: {e}")


# --- Helpers ---

def response_json(status_code: int, body: dict) -> dict:
    """Format API Gateway response."""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body, default=str),
    }
