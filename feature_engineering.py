import re
import pandas as pd

def extract_num(text):
    if pd.isna(text):
        return None
    match = re.search(r"\d+", str(text))
    return float(match.group()) if match else None


def create_features(df):

    # 🔋 Battery
    df["battery_hours"] = df["battery_life"].apply(extract_num)

    # ⚖️ Weight
    df["weight_num"] = pd.to_numeric(df["weight_grams"], errors="coerce")

    # 🔇 Noise Cancelling
    df["noise_cancelling"] = df["noise_cancellation_type"].apply(
        lambda x: 1 if isinstance(x, str) and "anc" in x.lower() else 0
    )

    # 🎧 Extra features (VERY GOOD FOR MODEL)
    df["driver_size"] = pd.to_numeric(df["driver_size"], errors="coerce")
    df["feature_count"] = pd.to_numeric(df["feature_count"], errors="coerce")
    df["discount_percent"] = pd.to_numeric(df["discount_percent"], errors="coerce")

    print("✅ Features Created")
    return df