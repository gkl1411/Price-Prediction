from flask import Flask, request, render_template
import numpy as np
import pandas as pd

from data_loader import load_data
from preprocessing import preprocess
from model_training import train_models

app = Flask(__name__)

# -------- LOAD -------- #
df = load_data("final_ml_ready_dataset.csv")
df_model, features = preprocess(df)

models, _, _ = train_models(df_model, features)
best_model = models["LightGBM"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.form.to_dict()

    # convert inputs
    for key in data:
        data[key] = float(data[key])

    # -------- AUTO-FIX LOGIC (IMPORTANT) -------- #

    # recompute derived features (override user mistakes)
    data["battery_efficiency"] = data["battery_life"] / (data["weight_grams"] + 1)

    data["build_score"] = data["feature_count"] * 0.6 + 4 * 0.4

    data["total_features"] = data["feature_count"] + data["has_anc"]

    sample = pd.DataFrame([data])[features]

    pred = np.expm1(best_model.predict(sample))

    return render_template("index.html", prediction=int(pred[0]))


if __name__ == "__main__":
    app.run(debug=True)