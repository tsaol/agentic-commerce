"""
Lab 2 - Local Agent Orchestrator

Simulates the Lambda flow locally for testing.
Uses the same Bedrock Converse API tool loop as the Lambda,
but runs in a single process with in-memory state.
"""

import os
import sys
import json
from pathlib import Path

# Ensure mock mode for local testing
os.environ.setdefault("MOCK_MODE", "true")

import boto3

sys.path.insert(0, str(Path(__file__).parent / "lambda_functions" / "shopping_agent"))
sys.path.insert(0, str(Path(__file__).parents[1]))

from shared.config import Config
from shopify_client import ShopifyClient

# --- Configuration ---
MODEL_ID = os.getenv("MODEL_ID", Config.MODEL_ID)
REGION = os.getenv("AWS_REGION_NAME", Config.REGION)
MAX_TURNS = int(os.getenv("MAX_TURNS", "10"))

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

# --- Tool Definitions ---
TOOLS = [
    {
        "toolSpec": {
            "name": "search_products",
            "description": "Search the product catalog. Use this when customers ask about products, want recommendations, or are browsing.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"},
                        "category": {"type": "string", "description": "Filter by category"},
                        "max_price": {"type": "number", "description": "Maximum price"},
                        "min_rating": {"type": "number", "description": "Minimum rating (1-5)"}
                    },
                    "required": []
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_product_details",
            "description": "Get detailed information about a specific product by ID.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "product_id": {"type": "string", "description": "Product ID"}
                    },
                    "required": ["product_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_cart",
            "description": "View the current shopping cart.",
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
                        "product_id": {"type": "string", "description": "Product ID to add"},
                        "quantity": {"type": "integer", "description": "Quantity", "default": 1}
                    },
                    "required": ["product_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "create_order",
            "description": "Create an order from the current cart (checkout).",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "customer_email": {"type": "string", "description": "Customer email"}
                    },
                    "required": []
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "apply_discount",
            "description": "Apply a discount code to a draft order.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "string", "description": "Order ID"},
                        "discount_code": {"type": "string", "description": "Discount code"}
                    },
                    "required": ["order_id", "discount_code"]
                }
            }
        }
    },
]


class LocalShoppingAgent:
    """Local shopping agent that simulates the Lambda flow."""

    def __init__(self):
        self.client = boto3.client("bedrock-runtime", region_name=REGION)
        self.shopify = ShopifyClient()
        self.messages: list[dict] = []
        self.session_id = "local-session"
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def chat(self, user_message: str) -> str:
        """Send a message and get a response through the tool loop."""
        self.messages.append({"role": "user", "content": [{"text": user_message}]})

        for _ in range(MAX_TURNS):
            response = self.client.converse(
                modelId=MODEL_ID,
                system=[{"text": SYSTEM_PROMPT}],
                messages=self.messages,
                toolConfig={"tools": TOOLS},
                inferenceConfig={"temperature": 0.3},
            )

            # Track usage
            usage = response.get("usage", {})
            self.total_input_tokens += usage.get("inputTokens", 0)
            self.total_output_tokens += usage.get("outputTokens", 0)

            stop_reason = response["stopReason"]
            output_message = response["output"]["message"]
            self.messages.append(output_message)

            if stop_reason == "tool_use":
                tool_results = self._execute_tools(output_message)
                self.messages.append({"role": "user", "content": tool_results})
            elif stop_reason == "end_turn":
                return self._extract_text(output_message)
            else:
                return self._extract_text(output_message)

        return "Max turns reached."

    def _execute_tools(self, message: dict) -> list[dict]:
        """Execute tool calls and return results."""
        results = []
        for block in message["content"]:
            if "toolUse" in block:
                tool_use = block["toolUse"]
                tool_name = tool_use["name"]
                tool_input = tool_use["input"]
                tool_id = tool_use["toolUseId"]

                print(f"  > Tool: {tool_name}({json.dumps(tool_input, ensure_ascii=False)[:100]})")

                result = self._run_tool(tool_name, tool_input)

                result_str = json.dumps(result, ensure_ascii=False)
                print(f"  < Result: {result_str[:150]}{'...' if len(result_str) > 150 else ''}")

                results.append({
                    "toolResult": {
                        "toolUseId": tool_id,
                        "content": [{"json": result}],
                    }
                })
        return results

    def _run_tool(self, tool_name: str, tool_input: dict) -> dict:
        """Route tool calls to Shopify client."""
        if tool_name == "search_products":
            return self.shopify.search_products(
                query=tool_input.get("query", ""),
                category=tool_input.get("category", ""),
                max_price=tool_input.get("max_price"),
                min_rating=tool_input.get("min_rating"),
            )
        elif tool_name == "get_product_details":
            return self.shopify.get_product(tool_input["product_id"])
        elif tool_name == "get_cart":
            return self.shopify.get_cart(self.session_id)
        elif tool_name == "add_to_cart":
            return self.shopify.add_to_cart(
                self.session_id,
                tool_input["product_id"],
                tool_input.get("quantity", 1),
            )
        elif tool_name == "create_order":
            return self.shopify.create_draft_order(
                self.session_id,
                tool_input.get("customer_email", "demo@example.com"),
            )
        elif tool_name == "apply_discount":
            return self.shopify.apply_discount(
                tool_input["order_id"],
                tool_input["discount_code"],
            )
        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def _extract_text(self, message: dict) -> str:
        """Extract text from message."""
        parts = []
        for block in message["content"]:
            if "text" in block:
                parts.append(block["text"])
        return "\n".join(parts)

    def get_usage(self) -> dict:
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
        }

    def reset(self):
        self.messages.clear()
        self.total_input_tokens = 0
        self.total_output_tokens = 0


def main():
    """Interactive CLI for local testing."""
    from rich.console import Console
    from rich.panel import Panel

    console = Console()
    console.print(Panel(
        "[bold]Lab 2 - Local Shopping Agent[/bold]\n"
        "Bedrock + Shopify (mock mode)\n"
        "Type 'quit' to exit.",
        border_style="blue"
    ))

    agent = LocalShoppingAgent()

    while True:
        try:
            user_input = console.input("\n[bold blue]You:[/bold blue] ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            break

        try:
            response = agent.chat(user_input)
            console.print(Panel(response, title="Agent", border_style="green"))
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

    usage = agent.get_usage()
    console.print(f"\n[dim]Session: {usage['input_tokens']} in + {usage['output_tokens']} out = {usage['total_tokens']} tokens[/dim]")


if __name__ == "__main__":
    main()
