import argparse
from pathlib import Path
import pandas as pd
from xgboost import XGBClassifier
from src.transaction.preprocessing import prepare_transaction_table
from src.transaction.model import save_model
from src.graph.features import build_account_graph, graph_features_for_accounts
from src.utils.config import load_config

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv", default="")
    args=ap.parse_args()
    cfg=load_config()
    root=Path(cfg["_root"])
    csv=Path(args.csv) if args.csv else root/"data/raw/transactions/PS_20174392719_1491204439457_log.csv"
    if not csv.exists():
        raise SystemExit(f"PaySim CSV not found: {csv}")
    df=pd.read_csv(csv)
    if "isFraud" not in df:
        raise SystemExit("PaySim file must contain isFraud.")
    work=prepare_transaction_table(df)
    G=build_account_graph(work)
    gf=graph_features_for_accounts(G, work["nameOrig"].astype(str).tolist()).rename(columns={"account":"nameOrig"})
    work=work.merge(gf,on="nameOrig",how="left")
    work["transaction_frequency"]=work.groupby("nameOrig")["nameOrig"].transform("count")
    feature_cols=[c for c in [
        "amount","log_amount","origin_balance_delta","destination_balance_delta",
        "step","degree","weighted_degree","shared_neighbours","transaction_frequency"
    ] if c in work.columns]
    X=work[feature_cols].fillna(0)
    y=work["isFraud"]
    model=XGBClassifier(
        n_estimators=300,max_depth=5,learning_rate=.05,
        subsample=.85,colsample_bytree=.85,
        eval_metric="auc",random_state=42
    )
    model.fit(X,y)
    save_model(model, root/cfg["transaction"]["model_path"], feature_cols)
    print("Saved transaction model.")
    print("IMPORTANT: run a proper held-out/time-aware evaluation before reporting metrics.")

if __name__=="__main__":
    main()
