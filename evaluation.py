import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error

def evaluate(models, X_test, y_test):

    results = []

    for name, model in models.items():
        preds = model.predict(X_test)

        preds = np.expm1(preds)
        actual = np.expm1(y_test)

        mae = mean_absolute_error(actual, preds)
        rmse = np.sqrt(mean_squared_error(actual, preds))
        r2 = r2_score(actual, preds)
        mape = (abs((actual - preds) / actual).mean()) * 100

        results.append([name, mae, rmse, r2, mape])

        print(f"\n{name}")
        print(f"MAE: {mae:.2f}")
        print(f"RMSE: {rmse:.2f}")
        print(f"R2: {r2:.2f}")
        print(f"MAPE: {mape:.2f}%")

    df = pd.DataFrame(results, columns=["Model", "MAE", "RMSE", "R2", "MAPE"])
    print("\n📊 Final Comparison:")
    print(df.sort_values("R2", ascending=False))

    return df