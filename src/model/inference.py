import json, os, joblib
import numpy as np, pandas as pd


def model_fn(model_dir):
    return joblib.load(os.path.join(model_dir, "model.joblib"))

def input_fn(body, content_type):
    if content_type != "application/json":
        raise ValueError(f"Unsupported content type: {content_type}")
    df = pd.DataFrame(json.loads(body), columns=["day_name", "hour", "holiday", "month"])
    df[['hour', 'month']] = df[['hour', 'month']].astype(int)
    return df

def predict_fn(df, model):
    return model.predict(df)

def output_fn(prediction, accept):
    return json.dumps({"prediction_value": prediction.tolist()}), "application/json"