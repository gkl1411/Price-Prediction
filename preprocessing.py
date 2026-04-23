import pandas as pd

def preprocess(df):

    # -------- ENSURE REQUIRED COLUMNS -------- #
    df["has_anc"] = df.get("has_anc", 0)

    df["battery_efficiency"] = df["battery_life"] / (df["weight_grams"] + 1)

    if "rating" in df.columns:
        df["build_score"] = df["feature_count"] * 0.6 + df["rating"] * 0.4
    else:
        df["build_score"] = df["feature_count"] * 0.6 + 4 * 0.4

    df["total_features"] = df["feature_count"] + df["has_anc"]

    # -------- FINAL FEATURES -------- #
    features = [
        "battery_life",
        "bluetooth_version",
        "weight_grams",
        "feature_count",
        "driver_size",
        "has_anc",
        "battery_efficiency",
        "build_score",
        "total_features"
    ]

    df_model = df[features + ["price"]].copy()
    df_model = df_model.fillna(0)

    return df_model, features