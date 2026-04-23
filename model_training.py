import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR

from xgboost import XGBRegressor
import lightgbm as lgb
import catboost as cb


def train_models(df_model, features):

    X = df_model[features]
    y = np.log1p(df_model["price"])  # log transform

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {

        # -------- LINEAR MODELS (WITH SCALING) --------
        "Linear Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LinearRegression())
        ]),

        "Ridge Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Ridge())
        ]),

        "Lasso Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Lasso())
        ]),

        # -------- TREE MODELS --------
        "Decision Tree": DecisionTreeRegressor(random_state=42),

        "Random Forest": RandomForestRegressor(
            n_estimators=400,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        ),

        # -------- SVR (NEEDS SCALING) --------
        "SVR": Pipeline([
            ("scaler", StandardScaler()),
            ("model", SVR())
        ]),

        # -------- BOOSTING MODELS --------
        "XGBoost": XGBRegressor(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=6,
            random_state=42
        ),

        "LightGBM": lgb.LGBMRegressor(
            n_estimators=300,
            learning_rate=0.05,
            random_state=42
        ),

        "CatBoost": cb.CatBoostRegressor(
            iterations=300,
            learning_rate=0.05,
            depth=6,
            verbose=0,
            random_state=42
        )
    }

    print("\n🚀 Training ALL Models...\n")

    for name, model in models.items():
        model.fit(X_train, y_train)
        print(f"✅ {name} trained")

    return models, X_test, y_test