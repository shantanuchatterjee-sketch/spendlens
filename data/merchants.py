# Merchant to Category Mapping + Fee Detection

MERCHANT_CATEGORIES = {
    # Food Delivery
    "swiggy": "food_delivery",
    "zomato": "food_delivery",
    "eatsure": "food_delivery",
    "box8": "food_delivery",
    "faasos": "food_delivery",
    "behrouz": "food_delivery",

    # Quick Commerce
    "blinkit": "quick_commerce",
    "zepto": "quick_commerce",
    "instamart": "quick_commerce",
    "bigbasket": "quick_commerce",
    "bb daily": "quick_commerce",
    "dunzo": "quick_commerce",
    "jiomart": "quick_commerce",

    # Dining
    "starbucks": "dining",
    "cafe coffee day": "dining",
    "ccd": "dining",
    "mcdonald": "dining",
    "domino": "dining",
    "pizza hut": "dining",
    "kfc": "dining",
    "burger king": "dining",
    "subway": "dining",
    "haldiram": "dining",
    "barbeque nation": "dining",
    "restaurant": "dining",
    "cafe": "dining",

    # Travel & Transport
    "uber": "transport",
    "ola": "transport",
    "rapido": "transport",
    "makemytrip": "travel",
    "mmt": "travel",
    "cleartrip": "travel",
    "goibibo": "travel",
    "irctc": "travel",
    "indigo": "travel",
    "air india": "travel",
    "spicejet": "travel",
    "vistara": "travel",
    "redbus": "travel",
    "yatra": "travel",

    # Shopping
    "amazon": "amazon",
    "flipkart": "flipkart",
    "myntra": "shopping",
    "ajio": "shopping",
    "nykaa": "shopping",
    "meesho": "shopping",
    "tata cliq": "shopping",
    "croma": "shopping",
    "reliance digital": "shopping",
    "vijay sales": "shopping",

    # Groceries
    "dmart": "groceries",
    "more": "groceries",
    "reliance fresh": "groceries",
    "nature's basket": "groceries",
    "spar": "groceries",
    "star bazaar": "groceries",

    # Subscriptions
    "netflix": "subscription",
    "hotstar": "subscription",
    "disney": "subscription",
    "prime video": "subscription",
    "amazon prime": "subscription",
    "spotify": "subscription",
    "youtube": "subscription",
    "google one": "subscription",
    "icloud": "subscription",
    "apple": "subscription",
    "linkedin": "subscription",
    "adobe": "subscription",
    "notion": "subscription",
    "chatgpt": "subscription",
    "openai": "subscription",

    # Fitness
    "cult.fit": "fitness",
    "cultfit": "fitness",
    "cure.fit": "fitness",
    "gym": "fitness",
    "gold's gym": "fitness",
    "fitpass": "fitness",

    # Fuel
    "hp": "fuel",
    "bharat petroleum": "fuel",
    "indian oil": "fuel",
    "iocl": "fuel",
    "bpcl": "fuel",
    "hpcl": "fuel",
    "shell": "fuel",
    "petrol": "fuel",
    "fuel": "fuel",

    # Utilities & Telecom
    "jio": "telecom",
    "airtel": "telecom",
    "vodafone": "telecom",
    "vi": "telecom",
    "bsnl": "telecom",
    "electricity": "utilities",
    "bescom": "utilities",
    "water": "utilities",
    "gas": "utilities",
    "mahanagar gas": "utilities",

    # Entertainment
    "bookmyshow": "entertainment",
    "pvr": "entertainment",
    "inox": "entertainment",
    "cinepolis": "entertainment",
}

# Platforms known for hidden fees
FEE_INDICATORS = {
    "quick_commerce": {
        "platform_fee_range": (5, 30),
        "delivery_fee_range": (15, 50),
        "handling_fee_range": (5, 15),
        "small_cart_fee_threshold": 199,
        "typical_fee_percent": 15  # ~15% extra on average
    },
    "food_delivery": {
        "platform_fee_range": (5, 50),
        "delivery_fee_range": (20, 80),
        "gst_percent": 5,
        "surge_multiplier_range": (1.0, 2.0),
        "typical_fee_percent": 20  # ~20% extra on average
    },
    "transport": {
        "surge_multiplier_range": (1.0, 2.5),
        "convenience_fee_range": (5, 20),
        "typical_surge_percent": 25  # ~25% surge on avg peak hours
    }
}

# Subscription services with typical costs (for overlap detection)
SUBSCRIPTION_SERVICES = {
    # Video Streaming
    "netflix": {"category": "video", "typical_cost": 199},
    "hotstar": {"category": "video", "typical_cost": 299},
    "prime video": {"category": "video", "typical_cost": 179},  # part of prime
    "amazon prime": {"category": "video+shopping", "typical_cost": 179},
    "sony liv": {"category": "video", "typical_cost": 299},
    "zee5": {"category": "video", "typical_cost": 99},
    "jio cinema": {"category": "video", "typical_cost": 89},

    # Music
    "spotify": {"category": "music", "typical_cost": 119},
    "youtube music": {"category": "music", "typical_cost": 109},
    "youtube premium": {"category": "music+video", "typical_cost": 129},
    "gaana": {"category": "music", "typical_cost": 99},
    "wynk": {"category": "music", "typical_cost": 99},

    # Food Delivery
    "swiggy one": {"category": "food_delivery_sub", "typical_cost": 149},
    "zomato gold": {"category": "food_delivery_sub", "typical_cost": 299},

    # Quick Commerce
    "blinkit": {"category": "quick_commerce_sub", "typical_cost": 50},  # per month estimate
    "bb star": {"category": "quick_commerce_sub", "typical_cost": 299},
    "zepto pass": {"category": "quick_commerce_sub", "typical_cost": 99},

    # Cloud Storage
    "google one": {"category": "storage", "typical_cost": 130},
    "icloud": {"category": "storage", "typical_cost": 75},
    "onedrive": {"category": "storage", "typical_cost": 140},

    # Fitness
    "cult.fit": {"category": "fitness", "typical_cost": 599},
}

def categorize_merchant(description):
    """Categorize a transaction based on merchant description"""
    desc_lower = description.lower()

    for merchant, category in MERCHANT_CATEGORIES.items():
        if merchant in desc_lower:
            return category

    return "other"

def is_quick_commerce(description):
    return categorize_merchant(description) == "quick_commerce"

def is_food_delivery(description):
    return categorize_merchant(description) == "food_delivery"

def is_subscription(description):
    return categorize_merchant(description) == "subscription"

def estimate_platform_fees(category, amount):
    """Estimate hidden fees based on category and amount"""
    if category in FEE_INDICATORS:
        fee_percent = FEE_INDICATORS[category]["typical_fee_percent"]
        return amount * (fee_percent / (100 + fee_percent))  # Extract fee from total
    return 0

def detect_subscription_overlaps(subscriptions):
    """Detect overlapping subscriptions in same category"""
    category_map = {}
    overlaps = []

    for sub in subscriptions:
        sub_info = SUBSCRIPTION_SERVICES.get(sub.lower())
        if sub_info:
            cat = sub_info["category"]
            if cat in category_map:
                overlaps.append({
                    "category": cat,
                    "services": [category_map[cat], sub],
                    "message": f"Both {category_map[cat]} and {sub} serve similar purpose"
                })
            else:
                category_map[cat] = sub

    return overlaps
