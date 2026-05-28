"""
Agentic Commerce - Lab 3: Multi-Server MCP Demo

Demonstrates the full shopping flow across 3 MCP servers:
1. Commerce server: search products, add to cart
2. Inventory server: check stock, reserve items
3. Payment server: create payment, confirm, complete

Run with --demo flag for scripted mode, or without for interactive mode.
"""

import asyncio
import json
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parents[1]))
from shared.config import Config
from shared.utils import format_response

from agent_with_mcp import MCPAgentClient

console = Console()

# Demo script: pre-defined messages to exercise all servers
DEMO_SCRIPT = [
    "Search for a laptop under $1600",
    "Check if the ThinkPad X1 Carbon (LP-001) is in stock and where it ships from",
    "Reserve one unit of LP-001 for me",
    "Great! Add it to my cart and show me the cart",
    "Create a payment for my cart total and confirm it",
    "Now complete the checkout",
]


async def run_demo():
    """Run the scripted demo that exercises all 3 MCP servers."""
    console.print(Panel(
        "[bold]Lab 3: Multi-Server MCP Demo[/bold]\n\n"
        "This demo shows how a Bedrock agent orchestrates tool calls\n"
        "across 3 independent MCP servers (commerce, inventory, payment).",
        border_style="blue",
    ))

    console.print("\n[dim]Starting MCP servers...[/dim]\n")
    agent = MCPAgentClient()
    await agent.connect_servers()

    # Show tool routing table
    table = Table(title="Tool Routing Map")
    table.add_column("Tool", style="cyan")
    table.add_column("Server", style="green")
    for tool_name, server_name in sorted(agent.tool_to_server.items()):
        table.add_row(tool_name, server_name)
    console.print(table)
    console.print()

    try:
        for i, message in enumerate(DEMO_SCRIPT, 1):
            console.print(f"\n[bold blue]Step {i}/{len(DEMO_SCRIPT)}[/bold blue]")
            console.print(Panel(message, title="User", border_style="cyan"))

            response = await agent.chat(message)
            format_response(response)

            console.print("[dim]" + "-" * 60 + "[/dim]")

        # Print usage summary
        usage = agent.get_usage()
        console.print(Panel(
            f"Input tokens:  {usage['input_tokens']:,}\n"
            f"Output tokens: {usage['output_tokens']:,}\n"
            f"Total tokens:  {usage['total_tokens']:,}",
            title="Token Usage",
            border_style="yellow",
        ))

    finally:
        await agent.disconnect()
        console.print("\n[dim]All MCP servers stopped.[/dim]")


async def run_interactive():
    """Run interactive mode with MCP servers."""
    console.print(Panel(
        "[bold]Lab 3: Bedrock + MCP Interactive Mode[/bold]\n\n"
        "Chat with a shopping agent powered by 3 MCP servers.\n"
        "Type 'quit' to exit.",
        border_style="blue",
    ))

    console.print("\n[dim]Starting MCP servers...[/dim]\n")
    agent = MCPAgentClient()
    await agent.connect_servers()

    # Show tool routing table
    table = Table(title="Tool Routing Map")
    table.add_column("Tool", style="cyan")
    table.add_column("Server", style="green")
    for tool_name, server_name in sorted(agent.tool_to_server.items()):
        table.add_row(tool_name, server_name)
    console.print(table)
    console.print()

    try:
        while True:
            try:
                user_input = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                break

            response = await agent.chat(user_input)
            format_response(response)

    finally:
        usage = agent.get_usage()
        console.print(f"\n[dim]Total tokens: {usage['input_tokens']:,} in / {usage['output_tokens']:,} out[/dim]")
        await agent.disconnect()
        console.print("[dim]All MCP servers stopped.[/dim]")


def main():
    if "--demo" in sys.argv:
        asyncio.run(run_demo())
    else:
        asyncio.run(run_interactive())


if __name__ == "__main__":
    main()
