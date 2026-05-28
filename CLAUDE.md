# Agentic Commerce Workshop

## Overview
Workshop-style repo teaching AWS customers how to build AI shopping agents using Amazon Bedrock. Three labs with progressive complexity: Bedrock Agents → Lambda + Shopify → MCP Protocol.

## Architecture
- **Lab 1**: Bedrock Converse API tool loop (single process)
- **Lab 2**: Serverless (Lambda + API Gateway + DynamoDB + Shopify)
- **Lab 3**: Distributed MCP servers + Bedrock agent client

## Source of Truth
- Lab code: `labs/` directory (working Python)
- Workshop content: `content/` directory (Workshop Studio markdown)
- Infrastructure: `infrastructure/cfn/` (CloudFormation)

## Configuration
- Model: `us.anthropic.claude-sonnet-4-6-v1` (cross-region inference)
- Region: `us-west-2` (default)
- Python: 3.11+
- All labs support mock mode (no external API keys needed)

## Directory Structure
```
labs/shared/          # Shared config, mock catalog, utils
labs/lab1-*/          # Bedrock Converse API + AgentCore
labs/lab2-*/          # Lambda + Shopify (SAM)
labs/lab3-*/          # MCP servers + agent client
content/              # Workshop Studio bilingual pages
infrastructure/cfn/   # CloudFormation templates
static/               # Images, IAM policy, sample data
scripts/              # Setup, validate, cleanup
```

## Conventions
- Tool definitions: Bedrock Converse API `toolSpec` format
- Workshop pages: `index.en.md` + `index.zh.md` per directory
- Commit messages: English, imperative, short
- Tests: each lab has `test_*.py` runnable in mock mode
- All demos print token usage at the end

## Development
```bash
cd labs/lab1-bedrock-agents && python demo_cli.py     # Lab 1
cd labs/lab2-lambda-shopify && python demo_conversation.py  # Lab 2
cd labs/lab3-bedrock-mcp && python demo_multi_server.py    # Lab 3
```
