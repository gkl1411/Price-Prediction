from data_loader import load_data
from preprocessing import preprocess
from model_training import train_models
from evaluation import evaluate
from prediction import predict_price

print("🚀 Retraining Model...\n")

df = load_data("eda_dataset (1).csv")

# 🔥 ADD THIS HERE
print("\n📊 Price Distribution:")
print(df["price"].describe())

df_model, features = preprocess(df)

models, X_test, y_test = train_models(df_model, features)

results = evaluate(models, X_test, y_test)

best_model = models["CatBoost"]

predict_price(best_model, df_model, features)