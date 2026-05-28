#!/usr/bin/env python3
"""
Deploy the shopping agent to Bedrock AgentCore Runtime.

This wraps the same agent logic in an AgentCore HTTP endpoint,
making it accessible as a managed service.

Usage:
    # Local testing (HTTP server on port 8080)
    python3 demo_agentcore.py

    # Then test with curl:
    curl -X POST http://localhost:8080/invoke \
      -H "Content-Type: application/json" \
      -d '{"message": "Find me wireless earbuds under $100"}'
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from shared.config import Config
from tools import ALL_TOOLS, TOOL_HANDLERS

try:
    from bedrock_agentcore.runtime import BedrockAgentCoreApp, InvokeAgentRequest
    HAS_AGENTCORE = True
except ImportError:
    HAS_AGENTCORE = False

import boto3


def create_agent_handler():
    client = boto3.client("bedrock-runtime", region_name=Config.REGION)
    messages = []

    def handle(user_message: str) -> str:
        messages.append({"role": "user", "content": [{"text": user_message}]})

        for _ in range(Config.MAX_TURNS):
            response = client.converse(
                modelId=Config.MODEL_ID,
                system=[{"text": Config.SYSTEM_PROMPT}],
                messages=messages,
                toolConfig={"tools": ALL_TOOLS},
                inferenceConfig={"temperature": Config.TEMPERATURE},
            )

            output_message = response["output"]["message"]
            messages.append(output_message)

            if response["stopReason"] == "tool_use":
                tool_results = []
                for block in output_message["content"]:
                    if "toolUse" in block:
                        tool_use = block["toolUse"]
                        handler = TOOL_HANDLERS.get(tool_use["name"])
                        result = handler(tool_use["input"]) if handler else '{"error": "unknown tool"}'
                        tool_results.append({
                            "toolResult": {
                                "toolUseId": tool_use["toolUseId"],
                                "content": [{"json": json.loads(result)}],
                            }
                        })
                messages.append({"role": "user", "content": tool_results})
            else:
                text_parts = [b["text"] for b in output_message["content"] if "text" in b]
                return "\n".join(text_parts)

        return "Max turns reached."

    return handle


if HAS_AGENTCORE:
    app = BedrockAgentCoreApp()

    @app.invoke_agent
    async def invoke(request: InvokeAgentRequest):
        handler = create_agent_handler()
        response = handler(request.input_text)
        return {"output_text": response}

    if __name__ == "__main__":
        app.run(port=8080)

else:
    # Fallback: simple HTTP server for local testing without AgentCore SDK
    from http.server import HTTPServer, BaseHTTPRequestHandler

    agent_handler = create_agent_handler()

    class AgentHTTPHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(content_length))
            message = body.get("message", "")

            response_text = agent_handler(message)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"response": response_text}).encode())

        def log_message(self, format, *args):
            print(f"[AgentCore Local] {args[0]}")

    if __name__ == "__main__":
        print("Starting AgentCore local server on http://localhost:8080")
        print("POST /invoke with {\"message\": \"your query\"}")
        print("Press Ctrl+C to stop\n")
        server = HTTPServer(("0.0.0.0", 8080), AgentHTTPHandler)
        server.serve_forever()
