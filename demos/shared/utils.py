import json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_usage(response: dict):
    usage = response.get("usage", {})
    input_tokens = usage.get("inputTokens", 0)
    output_tokens = usage.get("outputTokens", 0)
    console.print(f"\n[dim]Tokens: {input_tokens} in / {output_tokens} out[/dim]")


def format_response(text: str):
    console.print(Panel(text, title="Agent", border_style="green"))


def format_tool_call(tool_name: str, tool_input: dict):
    console.print(f"  [yellow]> Tool:[/yellow] {tool_name}({json.dumps(tool_input, ensure_ascii=False)[:120]})")


def format_tool_result(result: str):
    truncated = result[:200] + "..." if len(result) > 200 else result
    console.print(f"  [cyan]< Result:[/cyan] {truncated}")


def print_welcome():
    console.print(Panel(
        "[bold]Agentic Commerce Demo[/bold]\n"
        "Ask me to find products, compare prices, or manage your cart.\n"
        "Type 'quit' to exit.",
        border_style="blue"
    ))


def print_cart(cart: list[dict]):
    if not cart:
        console.print("[dim]Cart is empty[/dim]")
        return

    table = Table(title="Shopping Cart")
    table.add_column("Product", style="cyan")
    table.add_column("Price", justify="right", style="green")
    table.add_column("Qty", justify="center")

    total = 0
    for item in cart:
        table.add_row(item["name"], f"${item['price']:.2f}", str(item.get("qty", 1)))
        total += item["price"] * item.get("qty", 1)

    table.add_section()
    table.add_row("[bold]Total[/bold]", f"[bold]${total:.2f}[/bold]", "")
    console.print(table)
