import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# -----------------------------------------------------------------------------
# 1. Generate Synthetic Retail Sales Data
# -----------------------------------------------------------------------------
np.random.seed(42)
n_samples = 2000

# Features
dates = pd.date_range(start="2024-01-01", periods=n_samples, freq="D")
store_ids = np.random.choice(["Store_A", "Store_B", "Store_C"], size=n_samples)
item_categories = np.random.choice(
    ["Electronics", "Apparel", "Groceries"], size=n_samples
)
is_promotion = np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3])
unit_price = np.random.uniform(5.0, 150.0, size=n_samples)

# Derive temporal attributes
day_of_week = dates.dayofweek
month = dates.month

# Simulate demand signal with realistic patterns
base_demand = 50
cat_multiplier = pd.Series(item_categories).map(
    {"Electronics": 0.8, "Apparel": 1.2, "Groceries": 2.5}
)
store_multiplier = pd.Series(store_ids).map(
    {"Store_A": 1.1, "Store_B": 0.9, "Store_C": 1.0}
)
promo_uplift = is_promotion * 25
weekend_uplift = np.where(day_of_week >= 5, 15, 0)
noise = np.random.normal(0, 5, size=n_samples)

# Target: Daily Units Sold
units_sold = np.maximum(
    0,
    (base_demand * cat_multiplier * store_multiplier)
    + promo_uplift
    + weekend_uplift
    + noise,
).astype(int)

# Create DataFrame
df = pd.DataFrame(
    {
        "store_id": store_ids,
        "category": item_categories,
        "unit_price": unit_price,
        "is_promotion": is_promotion,
        "day_of_week": day_of_week,
        "month": month,
        "units_sold": units_sold,
    }
)

# -----------------------------------------------------------------------------
# 2. Preprocess Data and Train Model
# -----------------------------------------------------------------------------
X = df.drop(columns=["units_sold"])
y = df["units_sold"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Column transformers
categorical_features = ["store_id", "category"]
numeric_features = ["unit_price", "is_promotion", "day_of_week", "month"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)

# Build scikit-learn pipeline
pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(n_estimators=100, random_state=42),
        ),
    ]
)

# Train the model
pipeline.fit(X_train, y_train)

# Evaluate performance
predictions = pipeline.predict(X_test)
print(f"MAE: {mean_absolute_error(y_test, predictions):.2f}")
print(f"R² Score: {r2_score(y_test, predictions):.4f}")

# -----------------------------------------------------------------------------
# 3. Save Model to .pkl File
# -----------------------------------------------------------------------------
model_filename = "demand_model.pkl"
joblib.dump(pipeline, model_filename)
print(f"Successfully saved trained model to {model_filename}")