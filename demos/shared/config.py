import os


class Config:
    MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "global.anthropic.claude-sonnet-4-6")
    REGION = os.getenv("BEDROCK_REGION", "us-west-2")
    MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"
    MAX_TURNS = int(os.getenv("MAX_TURNS", "10"))
    TEMPERATURE = 0.3

    SYSTEM_PROMPT = """You are a shopping assistant agent. You help customers find products,
compare prices, manage their cart, and complete purchases. Be concise and helpful.
When you have enough information to act, use your tools rather than asking more questions."""
