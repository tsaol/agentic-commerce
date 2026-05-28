import json
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[2]))
from shared.mock_catalog import MockCatalog

catalog = MockCatalog()

PRODUCT_SEARCH_TOOL = {
    "toolSpec": {
        "name": "product_search",
        "description": "Search the product catalog. Returns matching products sorted by rating and price.",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search keywords (e.g. 'wireless earbuds', 'laptop for gaming')"
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter by category: electronics, computers, phones, home, fashion, outdoor, gaming, wearables, baby, pets, sports, tools, health, books"
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price in USD"
                    },
                    "min_rating": {
                        "type": "number",
                        "description": "Minimum rating (1.0 - 5.0)"
                    }
                },
                "required": ["query"]
            }
        }
    }
}


def handle_product_search(input_data: dict) -> str:
    results = catalog.search(
        query=input_data.get("query", ""),
        category=input_data.get("category", ""),
        max_price=input_data.get("max_price"),
        min_rating=input_data.get("min_rating"),
    )
    if not results:
        return json.dumps({"message": "No products found matching your criteria.", "results": []})
    return json.dumps({"count": len(results), "results": results}, ensure_ascii=False)
