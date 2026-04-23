import pandas as pd
import requests
import urllib.parse

TOMTOM_KEY = "In1qT875fwTdiaivjFDJiYeHqrjP8bei"

# Cache to avoid repeated API calls
popularity_cache = {}


def get_store_popularity(brand):
    if brand in popularity_cache:
        return popularity_cache[brand]

    try:
        query = urllib.parse.quote(f"{brand} electronics")

        url = f"https://api.tomtom.com/search/2/poiSearch/{query}.json"

        params = {
            "lat": 17.3850,
            "lon": 78.4867,
            "radius": 20000,
            "limit": 50,
            "key": TOMTOM_KEY
        }

        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        results = data.get("results", [])
        total = data.get("summary", {}).get("totalResults", 0)

        if total == 0:
            popularity = 0
        else:
            score = 0
            for r in results:
                dist = r.get("dist", 20000)
                score += max(0, (20000 - dist) / 20000)

            popularity = (score / len(results)) * 100

        popularity_cache[brand] = round(popularity, 2)
        return popularity_cache[brand]

    except Exception as e:
        print(f"Error for brand {brand}: {e}")
        return 0


# ✅ FIXED FUNCTION
def append_popularity(input_file, output_file):
    df = pd.read_csv(input_file)

    if 'brand' not in df.columns:
        raise ValueError("CSV must contain a 'brand' column")

    print("🚀 Calculating store popularity...")

    # Get unique brands first (IMPORTANT OPTIMIZATION)
    unique_brands = df['brand'].unique()

    brand_popularity = {}
    for brand in unique_brands:
        brand_popularity[brand] = get_store_popularity(brand)

    # Map back
    df['store_popularity'] = df['brand'].map(brand_popularity)

    df.to_csv(output_file, index=False)

    print(f"✅ Updated file saved as {output_file}")


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    append_popularity(
        "amazon_headphones_final_for_EDA.csv",
        "updated_with_popularity.csv"
    )