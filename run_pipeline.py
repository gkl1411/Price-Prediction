import pandas as pd
import re

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from xgboost import XGBRegressor


# ---------------- 1. LOAD ---------------- #
df = pd.read_csv("amazon_headphones_final_for_EDA.csv")
print("✅ Data Loaded")

# ---------------- 2. CHECK COLUMNS ---------------- #
print("Columns:", df.columns.tolist())


# ---------------- 3. CLEAN ---------------- #
df["price"] = pd.to_numeric(df.get("price"), errors="coerce")
df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")

# Handle reviews safely
review_cols = ["reviews", "review_count", "reviews_count"]
for col in review_cols:
    if col in df.columns:
        df["reviews"] = pd.to_numeric(df[col], errors="coerce")
        break
else:
    df["reviews"] = 0

# Noise cancelling
if "noise_cancelling" in df.columns:
    df["noise_cancelling"] = df["noise_cancelling"].map({"TRUE": 1, "FALSE": 0})

print("✅ Data Cleaned")


# ---------------- 4. FEATURE ENGINEERING ---------------- #
# ---------------- 4. FEATURE ENGINEERING ---------------- #

def extract_num(text):
    if pd.isna(text):
        return None
    match = re.search(r"\d+", str(text))
    return float(match.group()) if match else None

# Battery
df["battery_hours"] = df["battery_life"].apply(extract_num)

# Weight
df["weight_num"] = pd.to_numeric(df["weight_grams"], errors="coerce")

# Reviews
df["reviews"] = pd.to_numeric(df["reviews_count"], errors="coerce")

# Noise Cancelling (FIXED)
df["noise_cancelling"] = df["noise_cancellation_type"].apply(
    lambda x: 1 if isinstance(x, str) and "anc" in x.lower() else 0
)

# Driver size (optional clean)
df["driver_size"] = pd.to_numeric(df["driver_size"], errors="coerce")

# Discount
df["discount_percent"] = pd.to_numeric(df["discount_percent"], errors="coerce")

# Feature count
df["feature_count"] = pd.to_numeric(df["feature_count"], errors="coerce")

print("✅ Features Created")
# ---------------- 5. SELECT FEATURES ---------------- #

df_model = df[[
    "price",
    "rating",
    "reviews",
    "battery_hours",
    "noise_cancelling",
    "weight_num",
    "brand"
]].dropna()

print("✅ Feature Selection Done")


# ---------------- 6. ENCODE ---------------- #

le = LabelEncoder()
df_model["brand"] = le.fit_transform(df_model["brand"])

print("✅ Encoding Done")


# ---------------- 7. SPLIT ---------------- #

X = df_model.drop("price", axis=1)
y = df_model["price"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("✅ Train-Test Split Done")


# ---------------- 8. MODELS ---------------- #

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=100),
    "XGBoost": XGBRegressor(),
    "SVR": SVR()
}


# ---------------- 9. TRAIN + EVALUATE ---------------- #

results = []

for name, model in models.items():
    model.fit(X_train, y_train)
    preds = model.predict(X_test)

    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    results.append([name, mae, r2])

    print(f"\n{name}")
    print(f"MAE: {mae:.2f}")
    print(f"R2: {r2:.2f}")

print("\n✅ All Models Trained")


# ---------------- 10. FINAL PREDICTION ---------------- #

best_model = models["XGBoost"]

sample = [[4.3, 5000, 50, 1, 250, 2]]

pred = best_model.predict(sample)

print("\n💰 Recommended Price:", int(pred[0]))