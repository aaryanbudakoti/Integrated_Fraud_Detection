from pathlib import Path
import json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from src.transaction.model import save_model
from src.graph.features import build_account_graph, graph_features_for_accounts
from src.utils.config import load_config

ROOT = Path(__file__).resolve().parents[1]

def make_document():
    out = ROOT / "data/sample_case"
    out.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (900, 560), "#e9eef0")
    d = ImageDraw.Draw(img)
    d.rectangle((35,35,865,525), outline="#2c3640", width=5)
    d.rectangle((75,85,300,320), fill="#c9d2d8", outline="#3d4954", width=3)
    d.ellipse((125,125,250,250), fill="#9daab3")
    d.rectangle((350,100,780,135), fill="#3d4954")
    d.rectangle((350,160,720,185), fill="#7b8790")
    d.rectangle((350,205,690,230), fill="#7b8790")
    d.rectangle((350,250,740,275), fill="#7b8790")
    d.text((75,390), "SAMPLE ID DOCUMENT · SYNTHETIC DEMO", fill="#2c3640")
    img.save(out / "document.jpg", quality=92)

    # Add a synthetic edited/recompressed-looking patch for ELA demonstration.
    edited = img.copy()
    ed = ImageDraw.Draw(edited)
    ed.rectangle((610,290,790,390), fill="#f0a93a")
    ed.text((625,325), "EDIT", fill="#2c3640")
    edited.save(out / "document_edited.jpg", quality=70)

    return out

def make_transactions():
    out = ROOT / "data/sample_case"
    rows = []
    random.seed(7)
    accounts = [f"A{i:03d}" for i in range(1, 15)]
    for i in range(250):
        src = random.choice(accounts)
        dst = random.choice([a for a in accounts if a != src])
        amount = float(np.random.lognormal(6.0, 1.0))
        fraud = int(amount > 1200 and random.random() < .7)
        rows.append({
            "step": i // 10,
            "type": random.choice(["PAYMENT","TRANSFER","CASH_OUT"]),
            "amount": amount,
            "nameOrig": src,
            "nameDest": dst,
            "oldbalanceOrg": amount + random.random()*2000,
            "newbalanceOrig": max(0, amount * random.random()),
            "oldbalanceDest": random.random()*1000,
            "newbalanceDest": random.random()*3000,
            "isFraud": fraud,
        })
    df = pd.DataFrame(rows)
    df.to_csv(out / "transactions_demo.csv", index=False)
    return df

def train_demo_transaction(df):
    # Simple real XGBoost demo model. Not a research result.
    G = build_account_graph(df)
    gf = graph_features_for_accounts(G, df["nameOrig"].tolist())
    gf = gf.rename(columns={"account":"nameOrig"})
    work = df.copy()
    work["log_amount"] = np.log1p(work["amount"])
    work["transaction_frequency"] = work.groupby("nameOrig")["nameOrig"].transform("count")
    work = work.merge(gf, on="nameOrig", how="left")
    feature_cols = ["amount","log_amount","transaction_frequency","degree","weighted_degree","shared_neighbours"]
    X = work[feature_cols].fillna(0)
    y = work["isFraud"]
    model = XGBClassifier(
        n_estimators=80,
        max_depth=3,
        learning_rate=0.08,
        subsample=.9,
        colsample_bytree=.9,
        eval_metric="logloss",
        random_state=7,
    )
    model.fit(X, y)
    save_model(model, ROOT / "models/fraud_xgboost.joblib", feature_cols)

def write_case(df):
    path = ROOT / "data/sample_case.json"
    case = json.loads(path.read_text(encoding="utf-8"))
    # Generate a deterministic sample row.
    row = df.iloc[0]
    case["transaction"]["transaction_id"] = "DEMO-TX-0001"
    case["transaction"]["amount"] = float(row["amount"])
    case["transaction"]["source_account"] = row["nameOrig"]
    case["transaction"]["destination_account"] = row["nameDest"]
    path.write_text(json.dumps(case, indent=2), encoding="utf-8")

if __name__ == "__main__":
    ROOT.joinpath("models").mkdir(exist_ok=True)
    make_document()
    df = make_transactions()
    train_demo_transaction(df)
    write_case(df)
    print("Demo assets and a local XGBoost demo model were created.")
    print("Run: streamlit run app.py")
