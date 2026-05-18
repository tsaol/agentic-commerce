#!/usr/bin/env python3
"""
Lab 2 - Demo Conversation: Full Purchase Flow

Pre-scripted conversation demonstrating:
1. Search for products
2. Compare options
3. Add to cart
4. Apply discount code
5. Checkout

Works in mock mode without any AWS resources (uses Bedrock only).

Usage:
    python demo_conversation.py
    MOCK_MODE=true python demo_conversation.py
"""

import os
import sys
import time
from pathlib import Path

# Force mock mode
os.environ.setdefault("MOCK_MODE", "true")

sys.path.insert(0, str(Path(__file__).parent / "lambda_functions" / "shopping_agent"))
sys.path.insert(0, str(Path(__file__).parents[1]))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from agent_orchestrator import LocalShoppingAgent

console = Console()

# Pre-scripted conversation steps
CONVERSATION = [
    {
        "message": "I'm looking for wireless earbuds under $100. What do you recommend?",
        "description": "Step 1: Product Search",
    },
    {
        "message": "Compare the SoundPods Pro X and SportFlex Buds for me. I mainly use them for running.",
        "description": "Step 2: Product Comparison",
    },
    {
        "message": "Add the SportFlex Buds to my cart. Also add a headlamp for night running.",
        "description": "Step 3: Add to Cart",
    },
    {
        "message": "Show me what's in my cart.",
        "description": "Step 4: View Cart",
    },
    {
        "message": "Let's checkout. Use my email runner@example.com.",
        "description": "Step 5: Create Order",
    },
    {
        "message": "I have a discount code SAVE20. Can you apply it?",
        "description": "Step 6: Apply Discount",
    },
]


def run_demo():
    """Run the pre-scripted demo conversation."""
    console.print(Panel(
        "[bold]Lab 2 Demo - Full Purchase Flow[/bold]\n"
        "Bedrock Converse API + Shopify Client (Mock Mode)\n"
        f"Model: {os.getenv('MODEL_ID', 'global.anthropic.claude-sonnet-4-6-v1')}",
        border_style="blue",
    ))

    agent = LocalShoppingAgent()
    step_times = []

    for i, step in enumerate(CONVERSATION, 1):
        console.print(f"\n{'='*60}")
        console.print(f"[bold yellow]{step['description']}[/bold yellow]")
        console.print(f"{'='*60}")

        # Show user message
        console.print(f"\n[bold blue]Customer:[/bold blue] {step['message']}")

        # Get agent response
        start = time.time()
        try:
            response = agent.chat(step["message"])
            elapsed = time.time() - start
            step_times.append(elapsed)

            console.print(Panel(response, title="Shopping Agent", border_style="green"))
            console.print(f"[dim]({elapsed:.1f}s)[/dim]")

        except Exception as e:
            elapsed = time.time() - start
            step_times.append(elapsed)
            console.print(f"[red]Error: {e}[/red]")

    # Print summary
    console.print(f"\n{'='*60}")
    console.print("[bold]Demo Summary[/bold]")
    console.print(f"{'='*60}")

    usage = agent.get_usage()

    summary = Table(show_header=False, border_style="dim")
    summary.add_column("Key", style="cyan")
    summary.add_column("Value", style="white")
    summary.add_row("Steps completed", str(len(CONVERSATION)))
    summary.add_row("Total time", f"{sum(step_times):.1f}s")
    summary.add_row("Avg per step", f"{sum(step_times)/len(step_times):.1f}s")
    summary.add_row("Input tokens", f"{usage['input_tokens']:,}")
    summary.add_row("Output tokens", f"{usage['output_tokens']:,}")
    summary.add_row("Total tokens", f"{usage['total_tokens']:,}")
    console.print(summary)


if __name__ == "__main__":
    run_demo()
