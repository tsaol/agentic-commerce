"""
Agentic Commerce - Lab 1: Shopping Agent using Bedrock Converse API

This implements the core agentic loop pattern:
1. Send user message to Claude via Converse API
2. If Claude responds with tool_use, execute the tool
3. Feed tool_result back to Claude
4. Repeat until Claude gives a final text response
"""

import json
import boto3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from shared.config import Config
from shared.utils import format_tool_call, format_tool_result
from tools import ALL_TOOLS, TOOL_HANDLERS


class ShoppingAgent:
    def __init__(self, model_id: str = None, region: str = None):
        self.model_id = model_id or Config.MODEL_ID
        self.client = boto3.client("bedrock-runtime", region_name=region or Config.REGION)
        self.messages: list[dict] = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def chat(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": [{"text": user_message}]})

        for _ in range(Config.MAX_TURNS):
            response = self.client.converse(
                modelId=self.model_id,
                system=[{"text": Config.SYSTEM_PROMPT}],
                messages=self.messages,
                toolConfig={"tools": ALL_TOOLS},
                inferenceConfig={"temperature": Config.TEMPERATURE},
            )

            self._track_usage(response)
            stop_reason = response["stopReason"]
            output_message = response["output"]["message"]
            self.messages.append(output_message)

            if stop_reason == "tool_use":
                tool_results = self._handle_tool_use(output_message)
                self.messages.append({"role": "user", "content": tool_results})
            elif stop_reason == "end_turn":
                return self._extract_text(output_message)
            else:
                return self._extract_text(output_message)

        return "I've reached the maximum number of steps. Please try a simpler request."

    def _handle_tool_use(self, message: dict) -> list[dict]:
        results = []
        for block in message["content"]:
            if "toolUse" in block:
                tool_use = block["toolUse"]
                tool_name = tool_use["name"]
                tool_input = tool_use["input"]
                tool_id = tool_use["toolUseId"]

                format_tool_call(tool_name, tool_input)

                handler = TOOL_HANDLERS.get(tool_name)
                if handler:
                    result = handler(tool_input)
                else:
                    result = json.dumps({"error": f"Unknown tool: {tool_name}"})

                format_tool_result(result)
                results.append({
                    "toolResult": {
                        "toolUseId": tool_id,
                        "content": [{"json": json.loads(result)}],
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
