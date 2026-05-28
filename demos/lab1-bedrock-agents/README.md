# Lab 1: Bedrock Agents — Shopping Agent with Tool Use

Build an AI shopping agent using Amazon Bedrock's Converse API with native tool use.

## What You'll Build

A conversational shopping agent that can:
- Search a product catalog (50 items across 12 categories)
- Compare products on price, rating, and features
- Manage a shopping cart (add, remove, view)
- Make personalized recommendations

## Architecture

```
User Input → Bedrock Converse API (Claude Sonnet 4.6)
                    │
                    ├─ tool_use → product_search → tool_result ─┐
                    ├─ tool_use → cart_action → tool_result ─────┤
                    ├─ tool_use → price_compare → tool_result ───┤
                    ├─ tool_use → get_recommendations → result ──┤
                    │                                            │
                    ◄────────────────────────────────────────────┘
                    │
                    └─ end_turn → Final Response to User
```

## Quick Start

```bash
# Test tools locally (no AWS needed)
python3 test_agent.py

# Interactive demo (requires Bedrock access)
python3 demo_cli.py

# Deploy as HTTP service
python3 demo_agentcore.py
```

## Example Conversation

```
You: Find me wireless earbuds under $100 with good reviews
Agent: [searches catalog, compares options]
      I found 3 options under $100:
      1. SoundPods Pro X ($79.99, 4.7★) - ANC, 36h battery
      2. SportFlex Buds ($59.99, 4.4★) - Sweatproof, ear hooks
      3. BudLite Mini ($34.99, 4.2★) - Compact, everyday use

You: Compare the first two
Agent: [price_compare tool]
      SoundPods Pro X vs SportFlex Buds:
      - Price: SportFlex is $20 cheaper
      - Rating: SoundPods rated higher (4.7 vs 4.4)
      - Best for: SoundPods for commuting (ANC), SportFlex for gym

You: Add the SoundPods to my cart
Agent: [cart_action: add]
      Added SoundPods Pro X to cart. Total: $79.99
```

## Files

| File | Purpose |
|------|---------|
| `agent.py` | Core agentic loop (Converse API + tool dispatch) |
| `tools/` | Tool definitions and handlers |
| `demo_cli.py` | Interactive CLI demo |
| `demo_agentcore.py` | AgentCore Runtime deployment |
| `test_agent.py` | Tool unit tests (no AWS needed) |
