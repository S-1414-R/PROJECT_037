import os
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = "models/demand_model.pkl"


def optimize_price(
    product,
    current_price,
    competitor_price,
    inventory,
    promotion,
    season,
):
    if not os.path.exists(MODEL_PATH):
        # Fallback simulation if model file is not created yet
        price_options = np.linspace(product.min_price, product.max_price, 5)
        results = []
        for p in price_options:
            demand = max(
                0, int(inventory * (1 - (p - product.min_price) / (product.max_price or 1)))
            )
            revenue = p * demand
            profit = (p - product.cost) * demand
            results.append(
                {
                    "price": round(float(p), 2),
                    "predicted_demand": demand,
                    "revenue": round(float(revenue), 2),
                    "profit": round(float(profit), 2),
                }
            )
        best = max(results, key=lambda x: x["profit"])
        return {
            "recommended_price": best["price"],
            "predicted_demand": best["predicted_demand"],
            "expected_revenue": best["revenue"],
            "expected_profit": best["profit"],
            "all_options": results,
        }

    model_data = joblib.load(MODEL_PATH)
    model = model_data["model"]
    encoder = model_data.get("encoder")
    features = model_data["features"]

    season_encoded = 0
    if encoder:
        try:
            season_encoded = encoder.transform([season])[0]
        except Exception:
            season_encoded = 0

    step = max(1.0, round((product.max_price - product.min_price) / 10, 2))
    price_options = sorted(
        set(
            [
                round(product.min_price, 2),
                round(product.max_price, 2),
                *np.arange(product.min_price, product.max_price + step, step),
            ]
        )
    )

    feasible_options = [p for p in price_options if p >= product.cost]
    if not feasible_options:
        feasible_options = [product.cost]

    constrained_options = [
        p for p in feasible_options if p <= competitor_price * 1.15
    ]
    price_options = constrained_options or feasible_options

    results = []
    for price in price_options:
        input_data = pd.DataFrame(
            [[
                price,
                competitor_price,
                product.cost,
                promotion,
                inventory,
                8,
                0,
                season_encoded,
            ]],
            columns=features,
        )

        predicted_demand = model.predict(input_data)[0]
        predicted_demand = max(
            0, min(round(predicted_demand), inventory)
        )

        revenue = price * predicted_demand
        profit = (price - product.cost) * predicted_demand

        results.append(
            {
                "price": round(float(price), 2),
                "predicted_demand": int(predicted_demand),
                "revenue": round(float(revenue), 2),
                "profit": round(float(profit), 2),
            }
        )

    if not results:
        return None

    best = max(results, key=lambda x: x["profit"])

    return {
        "recommended_price": best["price"],
        "predicted_demand": best["predicted_demand"],
        "expected_revenue": best["revenue"],
        "expected_profit": best["profit"],
        "all_options": results,
    }