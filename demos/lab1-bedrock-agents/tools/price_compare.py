import json
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[2]))
from shared.mock_catalog import MockCatalog

catalog = MockCatalog()

PRICE_COMPARE_TOOL = {
    "toolSpec": {
        "name": "price_compare",
        "description": "Compare multiple products side by side on price, rating, and features.",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "product_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of product IDs to compare (2-5 products)"
                    }
                },
                "required": ["product_ids"]
            }
        }
    }
}


def handle_price_compare(input_data: dict) -> str:
    product_ids = input_data.get("product_ids", [])
    if len(product_ids) < 2:
        return json.dumps({"error": "Need at least 2 products to compare"})
    if len(product_ids) > 5:
        return json.dumps({"error": "Maximum 5 products for comparison"})

    products = []
    for pid in product_ids:
        p = catalog.get_product(pid)
        if p:
            products.append(p)

    if len(products) < 2:
        return json.dumps({"error": "Could not find enough products to compare"})

    comparison = {
        "products": [
            {
                "id": p["id"],
                "name": p["name"],
                "price": p["price"],
                "rating": p["rating"],
                "reviews": p["reviews"],
                "brand": p["brand"],
                "in_stock": p["in_stock"],
                "description": p["description"],
            }
            for p in products
        ],
        "cheapest": min(products, key=lambda x: x["price"])["name"],
        "highest_rated": max(products, key=lambda x: x["rating"])["name"],
        "best_value": min(products, key=lambda x: x["price"] / x["rating"])["name"],
    }
    return json.dumps(comparison, ensure_ascii=False)
