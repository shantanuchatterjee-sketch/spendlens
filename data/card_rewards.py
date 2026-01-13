# Indian Credit Card Reward Profiles
# Format: { "card_name": { "category": reward_rate_percent, ... } }

CARD_REWARDS = {
    "HDFC Regalia": {
        "dining": 5.0,
        "food_delivery": 5.0,
        "travel": 3.0,
        "groceries": 1.5,
        "shopping": 1.5,
        "fuel": 1.0,
        "default": 1.0
    },
    "HDFC Millennia": {
        "dining": 2.5,
        "travel": 2.5,
        "groceries": 2.5,
        "shopping": 2.5,
        "amazon": 5.0,
        "flipkart": 5.0,
        "default": 1.0
    },
    "ICICI Amazon Pay": {
        "amazon": 5.0,
        "shopping": 2.0,
        "groceries": 2.0,
        "fuel": 2.0,
        "dining": 1.0,
        "default": 1.0
    },
    "ICICI Coral": {
        "dining": 2.0,
        "groceries": 2.0,
        "travel": 2.0,
        "default": 1.0
    },
    "ICICI MakeMyTrip": {
        "travel": 4.0,
        "dining": 2.0,
        "default": 1.0
    },
    "Axis Flipkart": {
        "flipkart": 5.0,
        "shopping": 4.0,
        "food_delivery": 4.0,
        "quick_commerce": 4.0,
        "transport": 4.0,
        "default": 1.5
    },
    "Axis Magnus": {
        "travel": 5.0,
        "dining": 3.0,
        "shopping": 2.0,
        "default": 1.5
    },
    "SBI SimplyCLICK": {
        "amazon": 5.0,
        "entertainment": 10.0,
        "travel": 10.0,
        "dining": 2.5,
        "shopping": 2.5,
        "default": 1.0
    },
    "SBI Elite": {
        "dining": 5.0,
        "groceries": 5.0,
        "quick_commerce": 5.0,
        "travel": 3.0,
        "shopping": 2.0,
        "default": 1.0
    },
    "Amex Platinum Travel": {
        "travel": 5.0,
        "dining": 3.0,
        "fuel": 2.0,
        "default": 1.0
    },
    "Amex SmartEarn": {
        "flipkart": 10.0,
        "transport": 10.0,
        "groceries": 2.0,
        "default": 1.0
    },
    "HSBC Cashback": {
        "dining": 1.5,
        "groceries": 1.5,
        "telecom": 1.5,
        "default": 1.5
    },
    "OneCard": {
        "dining": 5.0,
        "travel": 2.0,
        "shopping": 2.0,
        "default": 1.0
    },
    "Slice": {
        "default": 2.0
    },
    "Diners Club Black": {
        "dining": 5.0,
        "travel": 5.0,
        "entertainment": 5.0,
        "shopping": 3.0,
        "default": 2.0
    },
    "UPI": {
        "default": 0.0
    },
    "Google Pay": {
        "default": 0.0
    },
    "PhonePe": {
        "default": 0.0
    },
    "Paytm": {
        "default": 0.0
    },
    "Credit Card": {
        "default": 1.0
    },
    "Other": {
        "default": 1.0
    }
}

# Mapping from detected names to reward profile names
CARD_NAME_MAPPING = {
    "hdfc credit card": "HDFC Regalia",
    "hdfc regalia": "HDFC Regalia",
    "hdfc millennia": "HDFC Millennia",
    "icici credit card": "ICICI Coral",
    "icici amazon": "ICICI Amazon Pay",
    "icici amazon pay": "ICICI Amazon Pay",
    "icici makemytrip": "ICICI MakeMyTrip",
    "icici coral": "ICICI Coral",
    "axis credit card": "Axis Flipkart",
    "axis flipkart": "Axis Flipkart",
    "axis magnus": "Axis Magnus",
    "sbi credit card": "SBI SimplyCLICK",
    "sbi simplyclick": "SBI SimplyCLICK",
    "sbi elite": "SBI Elite",
    "amex credit card": "Amex Platinum Travel",
    "amex platinum": "Amex Platinum Travel",
    "amex smartearn": "Amex SmartEarn",
    "hsbc credit card": "HSBC Cashback",
    "onecard": "OneCard",
    "slice": "Slice",
    "diners club": "Diners Club Black",
    "diners club black": "Diners Club Black",
    "google pay": "Google Pay",
    "phonepe": "PhonePe",
    "paytm": "Paytm",
    "upi": "UPI",
    "credit card": "Credit Card",
}

# Cards available for recommendation (popular cards not in user's wallet)
RECOMMENDABLE_CARDS = [
    "HDFC Regalia",
    "HDFC Millennia",
    "ICICI Amazon Pay",
    "Axis Flipkart",
    "SBI Elite",
    "Amex Platinum Travel",
    "OneCard",
    "Diners Club Black",
]

def get_card_names():
    return list(CARD_REWARDS.keys())

def map_detected_to_profile(detected_name):
    """Map a detected card name to its reward profile."""
    detected_lower = detected_name.lower()

    # Direct match
    if detected_lower in CARD_NAME_MAPPING:
        return CARD_NAME_MAPPING[detected_lower]

    # Partial match
    for key, value in CARD_NAME_MAPPING.items():
        if key in detected_lower or detected_lower in key:
            return value

    # Check if it's UPI-like
    if any(x in detected_lower for x in ['upi', 'pay', 'phonepe', 'paytm', 'gpay']):
        return "UPI"

    return "Other"

def get_reward_rate(card_name, category):
    """Get reward rate for a card and category."""
    profile_name = map_detected_to_profile(card_name)
    card = CARD_REWARDS.get(profile_name, CARD_REWARDS["Other"])
    return card.get(category, card.get("default", 1.0))

def find_best_card_for_category(category, user_cards):
    """Find the best card from user's cards for a given category."""
    best_card = None
    best_rate = 0
    for card in user_cards:
        rate = get_reward_rate(card, category)
        if rate > best_rate:
            best_rate = rate
            best_card = card
    return best_card, best_rate

def get_card_recommendations(category_spend, user_cards):
    """Recommend cards based on spending patterns."""
    recommendations = []

    # Get user's mapped card profiles
    user_profiles = set(map_detected_to_profile(c) for c in user_cards)

    # Sort categories by spend
    sorted_categories = sorted(category_spend.items(), key=lambda x: x[1], reverse=True)
    top_categories = sorted_categories[:3]

    for rec_card in RECOMMENDABLE_CARDS:
        if rec_card in user_profiles:
            continue

        card_rewards = CARD_REWARDS.get(rec_card, {})

        for category, spend in top_categories:
            rec_rate = card_rewards.get(category, card_rewards.get("default", 1.0))

            # Find current best rate for this category
            current_best = 0
            for user_card in user_cards:
                rate = get_reward_rate(user_card, category)
                if rate > current_best:
                    current_best = rate

            if rec_rate > current_best and rec_rate >= 3.0:
                potential_savings = spend * (rec_rate - current_best) / 100
                if potential_savings > 100:  # Only recommend if meaningful savings
                    recommendations.append({
                        'card': rec_card,
                        'category': category,
                        'rate': rec_rate,
                        'current_rate': current_best,
                        'monthly_savings': potential_savings
                    })

    # Dedupe by card, keeping highest savings
    seen_cards = {}
    for rec in recommendations:
        card = rec['card']
        if card not in seen_cards or rec['monthly_savings'] > seen_cards[card]['monthly_savings']:
            seen_cards[card] = rec

    return sorted(seen_cards.values(), key=lambda x: x['monthly_savings'], reverse=True)[:3]
