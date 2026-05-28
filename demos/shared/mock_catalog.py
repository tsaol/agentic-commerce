import json
from dataclasses import dataclass, asdict


@dataclass
class Product:
    id: str
    name: str
    category: str
    price: float
    currency: str
    brand: str
    rating: float
    reviews: int
    in_stock: bool
    stock_qty: int
    description: str
    tags: list[str]


CATALOG = [
    Product("WE-001", "SoundPods Pro X", "electronics", 79.99, "USD", "SoundTech", 4.7, 2341, True, 156, "Active noise cancelling wireless earbuds with 36h battery life", ["wireless", "anc", "earbuds"]),
    Product("WE-002", "BassElite 500", "electronics", 129.99, "USD", "AudioMax", 4.5, 1893, True, 89, "Over-ear wireless headphones with spatial audio", ["wireless", "over-ear", "spatial"]),
    Product("WE-003", "BudLite Mini", "electronics", 34.99, "USD", "SoundTech", 4.2, 5621, True, 432, "Compact true wireless earbuds for everyday use", ["wireless", "compact", "earbuds"]),
    Product("WE-004", "StudioMonitor M7", "electronics", 249.99, "USD", "AudioMax", 4.9, 876, True, 23, "Reference-grade studio headphones for music production", ["wired", "studio", "professional"]),
    Product("WE-005", "SportFlex Buds", "electronics", 59.99, "USD", "FitAudio", 4.4, 3102, True, 201, "Sweatproof wireless earbuds with ear hooks for workouts", ["wireless", "sport", "waterproof"]),
    Product("LP-001", "ThinkPad X1 Carbon Gen 12", "computers", 1549.99, "USD", "Lenovo", 4.6, 1245, True, 34, "14-inch ultralight business laptop, Intel Core Ultra 7", ["laptop", "business", "ultralight"]),
    Product("LP-002", "MacBook Air M4", "computers", 1199.99, "USD", "Apple", 4.8, 3421, True, 67, "15-inch Liquid Retina display, 18h battery, fanless", ["laptop", "creative", "apple"]),
    Product("LP-003", "ROG Zephyrus G16", "computers", 1899.99, "USD", "ASUS", 4.5, 892, True, 12, "16-inch gaming laptop with RTX 4070, 240Hz display", ["laptop", "gaming", "nvidia"]),
    Product("LP-004", "Surface Pro 11", "computers", 1399.99, "USD", "Microsoft", 4.4, 2103, True, 45, "2-in-1 tablet laptop with Snapdragon X Elite", ["tablet", "2in1", "arm"]),
    Product("LP-005", "ChromeBook Plus", "computers", 449.99, "USD", "HP", 4.1, 1567, True, 178, "14-inch ChromeOS laptop with Google AI features", ["laptop", "chromebook", "budget"]),
    Product("PH-001", "Galaxy S26 Ultra", "phones", 1299.99, "USD", "Samsung", 4.7, 4523, True, 89, "6.8-inch flagship with S Pen and 200MP camera", ["phone", "flagship", "android"]),
    Product("PH-002", "iPhone 17 Pro", "phones", 1199.99, "USD", "Apple", 4.8, 6234, True, 123, "6.3-inch ProMotion display with A19 Pro chip", ["phone", "flagship", "ios"]),
    Product("PH-003", "Pixel 10 Pro", "phones", 999.99, "USD", "Google", 4.6, 2341, True, 56, "AI-first phone with Tensor G5 and 7 years updates", ["phone", "ai", "android"]),
    Product("PH-004", "OnePlus 14", "phones", 699.99, "USD", "OnePlus", 4.5, 1876, True, 98, "Flagship killer with Snapdragon 8 Gen 4", ["phone", "value", "android"]),
    Product("PH-005", "Nothing Phone (3)", "phones", 549.99, "USD", "Nothing", 4.3, 1234, True, 67, "Unique Glyph interface with transparent design", ["phone", "design", "android"]),
    Product("HM-001", "Roborock S9 MaxV", "home", 1199.99, "USD", "Roborock", 4.7, 2890, True, 34, "Robot vacuum with AI obstacle avoidance and auto-empty", ["vacuum", "robot", "smart-home"]),
    Product("HM-002", "Dyson V15 Detect", "home", 749.99, "USD", "Dyson", 4.6, 3456, True, 56, "Cordless vacuum with laser dust detection", ["vacuum", "cordless", "premium"]),
    Product("HM-003", "Instant Pot Pro Plus", "home", 129.99, "USD", "Instant Brands", 4.5, 8923, True, 234, "10-in-1 pressure cooker with smart programs", ["kitchen", "cooker", "smart"]),
    Product("HM-004", "Philips Hue Starter Kit", "home", 199.99, "USD", "Philips", 4.4, 5678, True, 189, "Smart lighting kit with bridge and 4 color bulbs", ["lighting", "smart-home", "color"]),
    Product("HM-005", "Nespresso Vertuo Next", "home", 179.99, "USD", "Nespresso", 4.3, 4321, True, 145, "Coffee machine with centrifusion brewing and WiFi", ["coffee", "smart", "kitchen"]),
    Product("FT-001", "Nike Air Max DN", "fashion", 159.99, "USD", "Nike", 4.5, 3421, True, 78, "Dynamic Air cushioning running shoes", ["shoes", "running", "nike"]),
    Product("FT-002", "Allbirds Tree Dashers", "fashion", 139.99, "USD", "Allbirds", 4.4, 2341, True, 112, "Sustainable running shoes made from eucalyptus fiber", ["shoes", "running", "sustainable"]),
    Product("FT-003", "Patagonia Nano Puff", "fashion", 229.99, "USD", "Patagonia", 4.7, 4567, True, 56, "Lightweight insulated jacket with recycled materials", ["jacket", "outdoor", "sustainable"]),
    Product("FT-004", "Lululemon ABC Pants", "fashion", 128.00, "USD", "Lululemon", 4.6, 3890, True, 134, "Anti-ball crushing mens pants for office and gym", ["pants", "athleisure", "mens"]),
    Product("FT-005", "Ray-Ban Meta Smart Glasses", "fashion", 299.99, "USD", "Ray-Ban", 4.2, 1567, True, 45, "Smart glasses with camera, speakers, and Meta AI", ["glasses", "smart", "wearable"]),
    Product("OD-001", "Osprey Atmos AG 65", "outdoor", 319.99, "USD", "Osprey", 4.8, 2341, True, 34, "Anti-gravity backpack for multi-day hiking", ["backpack", "hiking", "camping"]),
    Product("OD-002", "REI Co-op Flash 3 Tent", "outdoor", 349.99, "USD", "REI", 4.6, 1876, True, 23, "3-person ultralight backpacking tent, 3.5 lbs", ["tent", "backpacking", "ultralight"]),
    Product("OD-003", "YETI Tundra 45 Cooler", "outdoor", 325.00, "USD", "YETI", 4.7, 5678, True, 67, "Rotomolded hard cooler with 5-day ice retention", ["cooler", "camping", "premium"]),
    Product("OD-004", "Garmin Fenix 8", "outdoor", 899.99, "USD", "Garmin", 4.8, 3456, True, 12, "GPS multisport watch with solar charging and maps", ["watch", "gps", "fitness"]),
    Product("OD-005", "Black Diamond Spot 400", "outdoor", 49.99, "USD", "Black Diamond", 4.5, 7890, True, 234, "Compact 400-lumen headlamp with red night mode", ["headlamp", "hiking", "camping"]),
    Product("BK-001", "Kindle Paperwhite Signature", "books", 189.99, "USD", "Amazon", 4.7, 12345, True, 456, "6.8-inch e-reader with wireless charging and auto-brightness", ["ereader", "kindle", "reading"]),
    Product("BK-002", "reMarkable 2", "books", 449.00, "USD", "reMarkable", 4.4, 3456, True, 34, "E-ink tablet for writing and reading with paper-like feel", ["tablet", "writing", "eink"]),
    Product("GM-001", "Steam Deck OLED 1TB", "gaming", 649.99, "USD", "Valve", 4.8, 4567, True, 23, "Portable PC gaming handheld with OLED HDR display", ["handheld", "pc-gaming", "portable"]),
    Product("GM-002", "PS5 Pro", "gaming", 699.99, "USD", "Sony", 4.6, 8901, True, 45, "Enhanced PlayStation 5 with GPU ray tracing and 2TB SSD", ["console", "playstation", "4k"]),
    Product("GM-003", "Nintendo Switch 2", "gaming", 449.99, "USD", "Nintendo", 4.7, 6789, True, 67, "Hybrid console with 8-inch LCD and backwards compatibility", ["console", "portable", "nintendo"]),
    Product("WL-001", "Apple Watch Ultra 3", "wearables", 799.99, "USD", "Apple", 4.7, 2341, True, 34, "Titanium smartwatch with satellite SOS and 72h battery", ["watch", "fitness", "apple"]),
    Product("WL-002", "Oura Ring Gen 4", "wearables", 349.99, "USD", "Oura", 4.5, 3456, True, 89, "Smart ring for sleep, activity, and readiness tracking", ["ring", "health", "sleep"]),
    Product("WL-003", "Whoop 5.0", "wearables", 239.99, "USD", "Whoop", 4.3, 1890, True, 123, "Screenless fitness band with strain and recovery coaching", ["band", "fitness", "recovery"]),
    Product("BB-001", "UPPAbaby Vista V3", "baby", 1099.99, "USD", "UPPAbaby", 4.8, 4567, True, 23, "Convertible stroller for 1-3 kids with bassinet", ["stroller", "convertible", "premium"]),
    Product("BB-002", "Hatch Rest+ Sound Machine", "baby", 69.99, "USD", "Hatch", 4.6, 8901, True, 345, "Smart night light and sound machine with app control", ["sound-machine", "sleep", "smart"]),
    Product("BB-003", "Nanit Pro Camera", "baby", 299.99, "USD", "Nanit", 4.5, 3456, True, 67, "AI baby monitor with sleep tracking and breathing wear", ["monitor", "ai", "sleep"]),
    Product("PT-001", "Furbo 360 Dog Camera", "pets", 199.99, "USD", "Furbo", 4.4, 5678, True, 89, "360-degree pet camera with treat tossing and bark alert", ["camera", "dog", "smart"]),
    Product("PT-002", "Litter-Robot 4", "pets", 699.99, "USD", "Whisker", 4.3, 2341, True, 34, "Self-cleaning litter box with app monitoring", ["cat", "litter", "automatic"]),
    Product("SP-001", "Theragun Pro Plus", "sports", 499.99, "USD", "Therabody", 4.7, 3456, True, 56, "Smart percussive therapy device with app-guided routines", ["massage", "recovery", "smart"]),
    Product("SP-002", "Peloton Bike+", "sports", 2495.00, "USD", "Peloton", 4.5, 6789, True, 12, "Indoor cycling bike with rotating 24-inch screen", ["bike", "cycling", "fitness"]),
    Product("SP-003", "Hydrow Wave Rower", "sports", 1495.00, "USD", "Hydrow", 4.6, 1234, True, 23, "Connected rowing machine with live outdoor reality workouts", ["rowing", "cardio", "connected"]),
    Product("TL-001", "Milwaukee M18 Fuel Drill", "tools", 199.99, "USD", "Milwaukee", 4.8, 5678, True, 134, "Brushless cordless drill with 1400 in-lbs torque", ["drill", "cordless", "professional"]),
    Product("TL-002", "DeWalt 20V Max Circular Saw", "tools", 179.99, "USD", "DeWalt", 4.6, 3456, True, 89, "Cordless 7-1/4 inch circular saw with brake", ["saw", "cordless", "woodworking"]),
    Product("TL-003", "Dremel 4300 Rotary Tool", "tools", 99.99, "USD", "Dremel", 4.7, 7890, True, 234, "Variable speed rotary tool with 40 accessories", ["rotary", "craft", "versatile"]),
    Product("HE-001", "Levoit Core 400S", "health", 189.99, "USD", "Levoit", 4.6, 8901, True, 156, "Smart air purifier for large rooms with HEPA H13", ["purifier", "air", "smart"]),
    Product("HE-002", "Withings Body Comp Scale", "health", 199.99, "USD", "Withings", 4.4, 2345, True, 78, "Smart scale with body composition and nerve health", ["scale", "health", "smart"]),
]


class MockCatalog:
    def __init__(self):
        self.products = {p.id: p for p in CATALOG}

    def search(self, query: str = "", category: str = "", max_price: float = None, min_rating: float = None, limit: int = 10) -> list[dict]:
        results = list(self.products.values())

        if query:
            q = query.lower()
            results = [p for p in results if q in p.name.lower() or q in p.description.lower() or any(q in t for t in p.tags)]

        if category:
            results = [p for p in results if p.category == category.lower()]

        if max_price is not None:
            results = [p for p in results if p.price <= max_price]

        if min_rating is not None:
            results = [p for p in results if p.rating >= min_rating]

        results.sort(key=lambda p: (-p.rating, p.price))
        return [asdict(p) for p in results[:limit]]

    def get_product(self, product_id: str) -> dict | None:
        p = self.products.get(product_id)
        return asdict(p) if p else None

    def get_categories(self) -> list[str]:
        return sorted(set(p.category for p in self.products.values()))
