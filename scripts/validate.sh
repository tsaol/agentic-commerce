#!/bin/bash
echo "=== Prerequisites Check ==="

PASS=0
FAIL=0

check() {
    if eval "$2" &>/dev/null; then
        echo "  ✓ $1"
        ((PASS++))
    else
        echo "  ✗ $1"
        ((FAIL++))
    fi
}

check "Python 3.11+" "python3 -c 'import sys; assert sys.version_info >= (3,11)'"
check "AWS CLI" "aws --version"
check "AWS credentials" "aws sts get-caller-identity"
check "boto3" "python3 -c 'import boto3'"
check "rich" "python3 -c 'import rich'"
check "Bedrock access (us-west-2)" "aws bedrock list-foundation-models --region us-west-2 --max-results 1"

echo ""
echo "Results: $PASS passed, $FAIL failed"

if [ $FAIL -gt 0 ]; then
    echo ""
    echo "Fix failed checks before starting the labs."
    echo "For Bedrock access: enable Claude Sonnet 4.6 in the AWS Console → Bedrock → Model access"
    exit 1
fi
