from .product_search import PRODUCT_SEARCH_TOOL, handle_product_search
from .cart_manager import CART_MANAGER_TOOL, handle_cart_action
from .price_compare import PRICE_COMPARE_TOOL, handle_price_compare
from .recommendation import RECOMMENDATION_TOOL, handle_recommendation

ALL_TOOLS = [PRODUCT_SEARCH_TOOL, CART_MANAGER_TOOL, PRICE_COMPARE_TOOL, RECOMMENDATION_TOOL]

TOOL_HANDLERS = {
    "product_search": handle_product_search,
    "cart_action": handle_cart_action,
    "price_compare": handle_price_compare,
    "get_recommendations": handle_recommendation,
}
