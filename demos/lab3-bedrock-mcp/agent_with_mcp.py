"""
Agentic Commerce - Lab 3: Bedrock Agent with MCP Servers

Architecture:
- 3 MCP servers (commerce, inventory, payment) run as subprocesses
- Agent discovers tools from each server via MCP protocol
- Bedrock Converse API uses the combined tool set
- Tool calls are routed to the correct MCP server transparently
"""

import asyncio
import json
import sys
from contextlib import AsyncExitStack
from pathlib import Path

import boto3
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rich.console import Console

sys.path.insert(0, str(Path(__file__).parents[1]))
from shared.config import Config
from shared.utils import format_tool_call, format_tool_result, print_usage

console = Console()

# MCP server configurations
MCP_SERVERS = {
    "commerce": StdioServerParameters(
        command="python3",
        args=[str(Path(__file__).parent / "mcp_servers" / "commerce_server.py")],
    ),
    "inventory": StdioServerParameters(
        command="python3",
        args=[str(Path(__file__).parent / "mcp_servers" / "inventory_server.py")],
    ),
    "payment": StdioServerParameters(
        command="python3",
        args=[str(Path(__file__).parent / "mcp_servers" / "payment_server.py")],
    ),
}


def mcp_tool_to_bedrock_spec(tool) -> dict:
    """Convert an MCP tool definition to Bedrock Converse toolSpec format."""
    input_schema = tool.inputSchema if tool.inputSchema else {"type": "object", "properties": {}}

    return {
        "toolSpec": {
            "name": tool.name,
            "description": tool.description or f"Tool: {tool.name}",
            "inputSchema": {"json": input_schema},
        }
    }


class MCPAgentClient:
    """Agent that connects to multiple MCP servers and uses Bedrock for reasoning."""

    def __init__(self, model_id: str = None, region: str = None):
        self.model_id = model_id or Config.MODEL_ID
        self.bedrock = boto3.client("bedrock-runtime", region_name=region or Config.REGION)
        self.messages: list[dict] = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0

        # MCP state
        self.sessions: dict[str, ClientSession] = {}
        self.tool_to_server: dict[str, str] = {}  # tool_name -> server_name
        self.bedrock_tools: list[dict] = []  # Bedrock format tool specs

        # Lifecycle management
        self._exit_stack = AsyncExitStack()

    async def connect_servers(self):
        """Start and connect to all MCP servers, discover their tools."""
        for server_name, params in MCP_SERVERS.items():
            console.print(f"  [dim]Connecting to MCP server: {server_name}...[/dim]")
            try:
                streams = await self._exit_stack.enter_async_context(stdio_client(params))
                session = await self._exit_stack.enter_async_context(ClientSession(*streams))
                await session.initialize()
                self.sessions[server_name] = session

                # Discover tools
                tools_result = await session.list_tools()
                for tool in tools_result.tools:
                    self.tool_to_server[tool.name] = server_name
                    self.bedrock_tools.append(mcp_tool_to_bedrock_spec(tool))

                console.print(
                    f"  [green]Connected:[/green] {server_name} "
                    f"({len(tools_result.tools)} tools: "
                    f"{', '.join(t.name for t in tools_result.tools)})"
                )
            except Exception as e:
                console.print(f"  [red]Failed to connect to {server_name}: {e}[/red]")

        console.print(
            f"\n[bold green]Ready![/bold green] "
            f"{len(self.bedrock_tools)} tools from {len(self.sessions)} servers\n"
        )

    async def disconnect(self):
        """Clean up all MCP server connections."""
        await self._exit_stack.aclose()
        self.sessions.clear()

    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        """Route a tool call to the correct MCP server."""
        server_name = self.tool_to_server.get(tool_name)
        if not server_name:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})

        session = self.sessions.get(server_name)
        if not session:
            return json.dumps({"error": f"Server '{server_name}' not connected"})

        result = await session.call_tool(tool_name, arguments)

        # Extract text content from MCP result
        texts = []
        for content in result.content:
            if hasattr(content, "text"):
                texts.append(content.text)
        return "\n".join(texts) if texts else json.dumps({"result": "ok"})

    async def chat(self, user_message: str) -> str:
        """Run the agentic loop: Bedrock Converse + MCP tool routing."""
        self.messages.append({"role": "user", "content": [{"text": user_message}]})

        for _ in range(Config.MAX_TURNS):
            response = self.bedrock.converse(
                modelId=self.model_id,
                system=[{"text": Config.SYSTEM_PROMPT}],
                messages=self.messages,
                toolConfig={"tools": self.bedrock_tools},
                inferenceConfig={"temperature": Config.TEMPERATURE},
            )

            self._track_usage(response)
            stop_reason = response["stopReason"]
            output_message = response["output"]["message"]
            self.messages.append(output_message)

            if stop_reason == "tool_use":
                tool_results = await self._handle_tool_use(output_message)
                self.messages.append({"role": "user", "content": tool_results})
            elif stop_reason == "end_turn":
                return self._extract_text(output_message)
            else:
                return self._extract_text(output_message)

        return "I've reached the maximum number of steps. Please try a simpler request."

    async def _handle_tool_use(self, message: dict) -> list[dict]:
        """Process tool_use blocks by routing to MCP servers."""
        results = []
        for block in message["content"]:
            if "toolUse" in block:
                tool_use = block["toolUse"]
                tool_name = tool_use["name"]
                tool_input = tool_use["input"]
                tool_id = tool_use["toolUseId"]

                server_name = self.tool_to_server.get(tool_name, "?")
                format_tool_call(tool_name, tool_input)
                console.print(f"    [dim](routed to: {server_name})[/dim]")

                result_str = await self.call_tool(tool_name, tool_input)
                format_tool_result(result_str)

                # Parse result as JSON for Bedrock
                try:
                    result_json = json.loads(result_str)
                except json.JSONDecodeError:
                    result_json = {"text": result_str}

                results.append({
                    "toolResult": {
                        "toolUseId": tool_id,
                        "content": [{"json": result_json}],
                    }
                })
        return results

    def _extract_text(self, message: dict) -> str:
        parts = []
        for block in message["content"]:
            if "text" in block:
                parts.append(block["text"])
        return "\n".join(parts)

    def _track_usage(self, response: dict):
        usage = response.get("usage", {})
        self.total_input_tokens += usage.get("inputTokens", 0)
        self.total_output_tokens += usage.get("outputTokens", 0)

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


async def main():
    """Interactive chat loop with MCP-powered agent."""
    from shared.utils import print_welcome, format_response

    console.print("\n[bold]Lab 3: Bedrock + MCP Agent[/bold]")
    console.print("[dim]Starting MCP servers...[/dim]\n")

    agent = MCPAgentClient()
    await agent.connect_servers()
    print_welcome()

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
        console.print(f"\n[dim]Total tokens: {usage['input_tokens']} in / {usage['output_tokens']} out[/dim]")
        await agent.disconnect()
        console.print("[dim]MCP servers stopped.[/dim]")


if __name__ == "__main__":
    asyncio.run(main())
