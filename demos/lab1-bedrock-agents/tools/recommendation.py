import json
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[2]))
from shared.mock_catalog import MockCatalog

catalog = MockCatalog()

RECOMMENDATION_TOOL = {
    "toolSpec": {
        "name": "get_recommendations",
        "description": "Get personalized product recommendations based on a product or user preferences.",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "based_on_product_id": {
                        "type": "string",
                        "description": "Get recommendations similar to this product"
                    },
                    "preferences": {
                        "type": "object",
                        "properties": {
                            "budget": {"type": "number", "description": "Max budget in USD"},
                            "categories": {"type": "array", "items": {"type": "string"}, "description": "Preferred categories"},
                            "use_case": {"type": "string", "description": "What the product will be used for"}
                        },
                        "description": "User preferences for recommendations"
                    }
                }
            }
        }
    }
}


def handle_recommendation(input_data: dict) -> str:
    product_id = input_data.get("based_on_product_id")
    preferences = input_data.get("preferences", {})

    if product_id:
        source = catalog.get_product(product_id)
        if not source:
            return json.dumps({"error": f"Product {product_id} not found"})
        results = catalog.search(
            query="",
            category=source["category"],
            max_price=source["price"] * 1.5,
            min_rating=source["rating"] - 0.5,
            limit=5,
        )
        results = [r for r in results if r["id"] != product_id]
        return json.dumps({
            "based_on": source["name"],
            "recommendations": results[:4],
            "reason": f"Similar items in {source['category']} within 50% price range"
        }, ensure_ascii=False)

    budget = preferences.get("budget")
    categories = preferences.get("categories", [])
    results = []
    for cat in (categories or catalog.get_categories()):
        cat_results = catalog.search(query="", category=cat, max_price=budget, min_rating=4.0, limit=3)
        results.extend(cat_results)

    results.sort(key=lambda x: (-x["rating"], x["price"]))
    return json.dumps({
        "recommendations": results[:6],
        "criteria": {"budget": budget, "categories": categories or "all"},
    }, ensure_ascii=False)
