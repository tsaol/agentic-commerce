#!/bin/bash
set -e

echo "=== Agentic Commerce Workshop Cleanup ==="
echo "This will delete all workshop AWS resources."
read -p "Continue? (y/N) " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled."
    exit 0
fi

REGION=${AWS_REGION:-us-west-2}

# Lab 2: SAM stack
echo "Deleting Lab 2 stack..."
aws cloudformation delete-stack --stack-name agentic-commerce-lab2 --region $REGION 2>/dev/null || true

# Lab 3: ECS resources
echo "Deleting Lab 3 stack..."
aws cloudformation delete-stack --stack-name agentic-commerce-lab3 --region $REGION 2>/dev/null || true

# Base stack
echo "Deleting base stack..."
aws cloudformation delete-stack --stack-name agentic-commerce-base --region $REGION 2>/dev/null || true

# Wait for deletions
echo "Waiting for stack deletions..."
aws cloudformation wait stack-delete-complete --stack-name agentic-commerce-lab2 --region $REGION 2>/dev/null || true
aws cloudformation wait stack-delete-complete --stack-name agentic-commerce-lab3 --region $REGION 2>/dev/null || true
aws cloudformation wait stack-delete-complete --stack-name agentic-commerce-base --region $REGION 2>/dev/null || true

echo "✓ All workshop resources deleted."
