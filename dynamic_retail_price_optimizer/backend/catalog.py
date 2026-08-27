from datetime import date

FRUIT_CATALOG = [
    {
        "product_id": "P101",
        "product_name": "Apple",
        "category": "Fruit",
        "cost": 80.0,
        "min_price": 100.0,
        "max_price": 200.0,
    },
    {
        "product_id": "P102",
        "product_name": "Banana",
        "category": "Fruit",
        "cost": 30.0,
        "min_price": 40.0,
        "max_price": 80.0,
    },
]


def market_details(product_name, category, min_price, max_price):
    # Provides fallback market metadata for custom products or default fruit catalog
    avg_price = round((min_price + max_price) / 2, 2)
    return {
        "current_price": avg_price,
        "competitor_price": round(avg_price * 1.05, 2),
        "season": "Normal",
        "price_source": "Estimated Regional Market Data",
        "reference_date": str(date.today()),
    }