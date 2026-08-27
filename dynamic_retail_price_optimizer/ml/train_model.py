import os
import pandas as pd
import joblib

from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


DATA_PATH = "data/sales_data.csv"

MODEL_PATH = "models/demand_model.pkl"


df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(
    df["date"]
)

df["month"] = df["date"].dt.month

df["day_of_week"] = df["date"].dt.dayofweek


encoder = LabelEncoder()

df["season_encoded"] = encoder.fit_transform(
    df["season"]
)


features = [

    "price",

    "competitor_price",

    "cost",

    "promotion",

    "inventory",

    "month",

    "day_of_week",

    "season_encoded"

]


X = df[features]

y = df["units_sold"]


X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.2,

    random_state=42

)


model = RandomForestRegressor(

    n_estimators=100,

    random_state=42

)


model.fit(

    X_train,

    y_train

)


os.makedirs(

    "models",

    exist_ok=True

)


joblib.dump(

    {

        "model": model,

        "encoder": encoder,

        "features": features

    },

    MODEL_PATH

)


print("Model trained successfully!")

print("Model saved to:", MODEL_PATH)