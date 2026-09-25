from pathlib import Path
import json
import joblib

def save_model(model, path, features):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    with open(Path(path).with_name("transaction_features.json"), "w", encoding="utf-8") as f:
        json.dump(features, f, indent=2)

def load_model(path):
    p = Path(path)
    return joblib.load(p) if p.exists() else None
