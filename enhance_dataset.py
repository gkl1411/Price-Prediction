import pandas as pd
import re


def extract_num(text):
    if pd.isna(text):
        return None
    match = re.search(r"\d+", str(text))
    return float(match.group()) if match else None


def enhance_dataset(input_file, output_file):
    df = pd.read_csv(input_file)

    # ---------------- CREATE MISSING FEATURES ---------------- #

    # Battery
    df["battery_hours"] = df["battery_life"].apply(extract_num)

    # Reviews
    df["reviews"] = pd.to_numeric(df.get("reviews_count"), errors="coerce")

    # Weight
    df["weight_num"] = pd.to_numeric(df.get("weight_grams"), errors="coerce")

    # Feature count
    df["feature_count"] = pd.to_numeric(df.get("feature_count"), errors="coerce")

    # ---------------- VALUE SCORE ---------------- #

    df["rating_norm"] = df["rating"] / 5
    df["battery_norm"] = df["battery_hours"] / df["battery_hours"].max()
    df["reviews_norm"] = df["reviews"] / df["reviews"].max()
    df["features_norm"] = df["feature_count"] / df["feature_count"].max()

    # Optional: popularity
    if "store_popularity" in df.columns:
        df["popularity_norm"] = df["store_popularity"] / df["store_popularity"].max()
    else:
        df["popularity_norm"] = 0

    df["benefit_score"] = (
        0.25 * df["rating_norm"] +
        0.20 * df["battery_norm"] +
        0.15 * df["reviews_norm"] +
        0.20 * df["features_norm"] +
        0.20 * df["popularity_norm"]
    )

    df["value_score"] = df["benefit_score"] / df["price"]

    # ---------------- PRICE CATEGORY ---------------- #

    def categorize_price(price):
        if price < 1000:
            return "Budget"
        elif price < 3000:
            return "Mid-Range"
        elif price < 7000:
            return "Premium"
        else:
            return "Luxury"

    df["price_category"] = df["price"].apply(categorize_price)

    # ---------------- SAVE ---------------- #

    df.to_csv(output_file, index=False)

    print("✅ Value Score + Price Category added")
    print(f"📁 Saved as: {output_file}")


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    enhance_dataset(
        "amazon_headphones_final_for_EDA.csv",
        "final_enhanced_dataset.csv"
    )