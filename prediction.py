import numpy as np

def predict_price(model, df, features):

    # pick a real product (best approach)
    sample = df.sample(1, random_state=42)[features]

    pred = np.expm1(model.predict(sample))

    print("\n💰 Recommended Price:", int(pred[0]))