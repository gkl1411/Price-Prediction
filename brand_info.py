import pandas as pd
import os

def generate(file_path):

    df = pd.read_csv(file_path)

    if 'brand' not in df.columns:
        raise ValueError("CSV must contain 'brand' column")

    # 🔥 CLEAN BRAND DATABASE (YOU CAN ADD MORE)
    brand_info = {
        "boat": ("Imagine Marketing", "India", 2016),
        "noise": ("NoiseFit Pvt Ltd", "India", 2014),
        "realme": ("BBK Electronics", "China", 2018),
        "sony": ("Sony Corporation", "Japan", 1946),
        "jbl": ("Harman International", "USA", 1946),
        "ptron": ("Palred Electronics", "India", 2014),
        "aroma": ("Aroma Accessories", "India", 2010),
        "oneplus": ("BBK Electronics", "China", 2013),
        "apple": ("Apple Inc.", "USA", 1976),
        "samsung": ("Samsung Electronics", "South Korea", 1969),
        "skullcandy": ("Skullcandy Inc.", "USA", 2003),
        "philips": ("Philips", "Netherlands", 1891)
    }

    df["brand_lower"] = df["brand"].str.lower()

    df["parent_company"] = df["brand_lower"].map(lambda x: brand_info.get(x, (None, None, None))[0])
    df["country_of_origin"] = df["brand_lower"].map(lambda x: brand_info.get(x, (None, None, None))[1])
    df["year_of_establishment"] = df["brand_lower"].map(lambda x: brand_info.get(x, (None, None, None))[2])

    df.drop(columns=["brand_lower"], inplace=True)

    # SAVE FILE
    base, ext = os.path.splitext(file_path)
    output_file = f"{base}_with_brand_info.csv"

    df.to_csv(output_file, index=False)

    print("✅ Brand info added successfully")
    print(f"📁 Saved as: {output_file}")


if __name__ == "__main__":
    import sys
    generate(sys.argv[1])