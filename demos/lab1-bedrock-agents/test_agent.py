#!/usr/bin/env python3
"""
Automated test scenarios for the shopping agent.
Tests the tool logic without requiring Bedrock API calls.

Usage:
    python test_agent.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from tools import TOOL_HANDLERS


def test_product_search():
    result = json.loads(TOOL_HANDLERS["product_search"]({"query": "earbuds"}))
    assert result["count"] > 0
    assert any("earbuds" in r["name"].lower() or "earbuds" in r["description"].lower() for r in result["results"])
    print(f"  search 'earbuds': found {result['count']} results")

    result = json.loads(TOOL_HANDLERS["product_search"]({"query": "laptop", "max_price": 1000}))
    assert all(r["price"] <= 1000 for r in result["results"])
    print(f"  search 'laptop' under $1000: found {result['count']} results")

    result = json.loads(TOOL_HANDLERS["product_search"]({"query": "nonexistent_xyz_product"}))
    assert result["results"] == []
    print("  search nonexistent: 0 results")


def test_cart_manager():
    TOOL_HANDLERS["cart_action"]({"action": "clear"})

    result = json.loads(TOOL_HANDLERS["cart_action"]({"action": "add", "product_id": "WE-001"}))
    assert "Added" in result["message"]
    print(f"  add WE-001: {result['message']}")

    result = json.loads(TOOL_HANDLERS["cart_action"]({"action": "add", "product_id": "LP-002", "quantity": 2}))
    assert result["cart_items"] == 2
    print(f"  add 2x LP-002: total=${result['cart_total']:.2f}")

    result = json.loads(TOOL_HANDLERS["cart_action"]({"action": "view"}))
    assert result["item_count"] == 2
    assert result["total"] == 79.99 + 1199.99 * 2
    print(f"  view cart: {result['item_count']} items, ${result['total']:.2f}")

    result = json.loads(TOOL_HANDLERS["cart_action"]({"action": "remove", "product_id": "WE-001"}))
    assert "Removed" in result["message"]
    print(f"  remove WE-001: {result['message']}")

    TOOL_HANDLERS["cart_action"]({"action": "clear"})


def test_price_compare():
    result = json.loads(TOOL_HANDLERS["price_compare"]({"product_ids": ["WE-001", "WE-002", "WE-003"]}))
    assert len(result["products"]) == 3
    assert result["cheapest"] == "BudLite Mini"
    assert result["highest_rated"] == "SoundPods Pro X"
    print(f"  compare 3 earbuds: cheapest={result['cheapest']}, best={result['highest_rated']}")


def test_recommendations():
    result = json.loads(TOOL_HANDLERS["get_recommendations"]({"based_on_product_id": "WE-001"}))
    assert len(result["recommendations"]) > 0
    assert result["based_on"] == "SoundPods Pro X"
    print(f"  recs for WE-001: got {len(result['recommendations'])} suggestions")

    result = json.loads(TOOL_HANDLERS["get_recommendations"]({"preferences": {"budget": 200, "categories": ["outdoor"]}}))
    assert len(result["recommendations"]) > 0
    assert all(r["price"] <= 200 for r in result["recommendations"])
    print(f"  recs outdoor <$200: got {len(result['recommendations'])} items")


def main():
    print("Running tool tests...\n")

    print("[product_search]")
    test_product_search()

    print("\n[cart_manager]")
    test_cart_manager()

    print("\n[price_compare]")
    test_price_compare()

    print("\n[recommendations]")
    test_recommendations()

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
