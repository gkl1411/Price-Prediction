import pandas as pd

def clean_data(df):

    df["price"] = pd.to_numeric(df.get("price"), errors="coerce")
    df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")

    # ✅ FIXED
    df["reviews"] = pd.to_numeric(df.get("reviews_count"), errors="coerce")

    print("✅ Data Cleaned")
    return df