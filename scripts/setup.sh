#!/bin/bash
set -e

echo "=== Agentic Commerce Workshop Setup ==="

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED="3.11"
if [ "$(printf '%s\n' "$REQUIRED" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED" ]; then
    echo "ERROR: Python 3.11+ required (found $PYTHON_VERSION)"
    exit 1
fi
echo "✓ Python $PYTHON_VERSION"

# Create virtual environment
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "✓ Created virtual environment"
fi

source .venv/bin/activate

# Install dependencies
pip install -q -r requirements.txt
echo "✓ Installed base dependencies"

# Install lab-specific deps
pip install -q -r labs/lab1-bedrock-agents/../shared/../lab1-bedrock-agents/../shared/../../requirements.txt 2>/dev/null || true
[ -f labs/lab2-lambda-shopify/requirements.txt ] && pip install -q -r labs/lab2-lambda-shopify/requirements.txt
[ -f labs/lab3-bedrock-mcp/requirements.txt ] && pip install -q -r labs/lab3-bedrock-mcp/requirements.txt
echo "✓ Installed lab dependencies"

# Verify AWS credentials
if aws sts get-caller-identity &>/dev/null; then
    ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
    echo "✓ AWS credentials valid (account: $ACCOUNT)"
else
    echo "⚠ AWS credentials not configured (mock mode still works)"
fi

# Check Bedrock model access
if aws bedrock list-foundation-models --region us-west-2 --query "modelSummaries[?modelId=='anthropic.claude-sonnet-4-6-v1'].modelId" --output text 2>/dev/null | grep -q "claude"; then
    echo "✓ Bedrock model access confirmed"
else
    echo "⚠ Cannot verify Bedrock access (may need to enable model in console)"
fi

echo ""
echo "Setup complete! Run a lab:"
echo "  cd labs/lab1-bedrock-agents && python3 demo_cli.py"
echo ""
echo "Or test without AWS credentials:"
echo "  cd labs/lab1-bedrock-agents && python3 test_agent.py"
