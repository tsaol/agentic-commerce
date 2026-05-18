#!/usr/bin/env python3
"""
Interactive CLI demo for the Agentic Commerce shopping agent.

Usage:
    python demo_cli.py
    python demo_cli.py --model global.anthropic.claude-sonnet-4-6-v1
    MOCK_MODE=true python demo_cli.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from agent import ShoppingAgent
from shared.utils import console, print_welcome, format_response


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Agentic Commerce Shopping Agent")
    parser.add_argument("--model", default=None, help="Bedrock model ID")
    parser.add_argument("--region", default=None, help="AWS region")
    args = parser.parse_args()

    print_welcome()
    agent = ShoppingAgent(model_id=args.model, region=args.region)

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
            format_response(response)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

    usage = agent.get_usage()
    console.print(f"\n[dim]Session total: {usage['input_tokens']} input + {usage['output_tokens']} output = {usage['total_tokens']} tokens[/dim]")


if __name__ == "__main__":
    main()
