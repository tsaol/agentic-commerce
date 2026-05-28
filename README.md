# Agentic Commerce

> AI agents that shop, compare, negotiate, and buy on behalf of humans — built on AWS.

This repo is a knowledge hub and implementation guide for **agentic commerce**: the emerging paradigm where AI agents autonomously complete purchases for consumers and businesses.

## What's Inside

| Section | Description |
|---------|-------------|
| `reports/` | Industry trends, market analysis, protocol deep-dives |
| `labs/` | Working demo code — 3 progressively complex implementations |
| `content/` | Workshop walkthrough (guided labs for events) |
| `infrastructure/` | CloudFormation templates for deployment |

## The Market

- **McKinsey**: AI agents will mediate $3-5 trillion in global commerce by 2030
- **Gartner**: 90% of B2B purchases handled by AI agents by 2028
- **Shopify**: AI-driven orders up 15x since January 2025
- **Adobe**: Generative AI traffic to US retail sites grew 4,700% YoY

## Labs

### Lab 1: Bedrock Agents — Shopping Agent (30 min)

Build an AI shopping agent using Amazon Bedrock's Converse API with native tool use. The agent searches products, compares prices, manages a cart, and makes recommendations.

```bash
cd labs/lab1-bedrock-agents
python3 demo_cli.py
```

**Services:** Amazon Bedrock, Bedrock AgentCore

### Lab 2: Bedrock + Lambda + Shopify (45 min)

Full-stack serverless commerce agent. Lambda functions integrate with Shopify's Storefront API, with DynamoDB for session state and EventBridge for order events.

```bash
cd labs/lab2-lambda-shopify
python3 demo_conversation.py
```

**Services:** Amazon Bedrock, Lambda, API Gateway, DynamoDB, EventBridge

### Lab 3: Bedrock + MCP Protocol (45 min)

Distributed commerce using the Model Context Protocol. Three specialized MCP servers (commerce, inventory, payment) orchestrated by a Bedrock-powered agent client.

```bash
cd labs/lab3-bedrock-mcp
python3 demo_multi_server.py --demo
```

**Services:** Amazon Bedrock, ECS Fargate, Bedrock AgentCore

## Quick Start

```bash
git clone https://github.com/cc6776/agentic-commerce.git
cd agentic-commerce

# Install dependencies
pip install -r requirements.txt

# Run Lab 1 (mock mode — no AWS credentials needed for tool tests)
cd labs/lab1-bedrock-agents
python3 test_agent.py

# Run Lab 1 with Bedrock (requires AWS credentials with Bedrock access)
python3 demo_cli.py
```

## Prerequisites

- Python 3.11+
- AWS CLI v2 configured
- Bedrock model access: Claude Sonnet 4.6 (`us.anthropic.claude-sonnet-4-6-v1`)
- Region: `us-west-2` (default)

## Key Protocols

| Protocol | Backed By | Purpose |
|----------|-----------|---------|
| ACP | OpenAI + Stripe | Agent-to-merchant checkout |
| UCP | Google + Shopify | Open standard for agent transactions |
| MCP | Anthropic | Agent-to-tool communication |
| MPP | Linux Foundation | Machine-to-machine payments (HTTP 402) |

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                    User / Frontend                    │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│              Amazon Bedrock (Claude)                  │
│              Converse API + Tool Use                  │
└──────┬──────────────┬──────────────────┬────────────┘
       │              │                  │
  ┌────▼────┐   ┌────▼────┐      ┌─────▼─────┐
  │ Lab 1   │   │ Lab 2   │      │  Lab 3    │
  │ Direct  │   │ Lambda  │      │  MCP      │
  │ Tools   │   │ +Shopify│      │  Servers  │
  └─────────┘   └─────────┘      └───────────┘
```

## Reports & Trends

See `reports/` for industry analysis including:
- Agentic commerce market landscape
- Protocol comparison (ACP vs UCP vs MCP)
- Key player strategies (Shopify, OpenAI, Google, Amazon)
- B2B procurement transformation

## License

Apache 2.0
