from sklearn.preprocessing import LabelEncoder

def encode_data(df):
    le = LabelEncoder()
    df["brand"] = le.fit_transform(df["brand"])
    print("✅ Encoding Done")
    return df, le