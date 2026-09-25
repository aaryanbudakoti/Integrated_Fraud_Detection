from pathlib import Path
import pandas as pd
import numpy as np

DEFAULT_DROP = ["isFraud", "isFlaggedFraud", "nameOrig", "nameDest"]

def load_paysim(path):
    return pd.read_csv(path)

def prepare_transaction_table(df):
    work = df.copy()
    if "step" in work:
        work["step"] = pd.to_numeric(work["step"], errors="coerce").fillna(0)
    if "amount" in work:
        work["log_amount"] = np.log1p(work["amount"].clip(lower=0))
    if {"oldbalanceOrg","newbalanceOrig"}.issubset(work.columns):
        work["origin_balance_delta"] = work["oldbalanceOrg"] - work["newbalanceOrig"]
    if {"oldbalanceDest","newbalanceDest"}.issubset(work.columns):
        work["destination_balance_delta"] = work["newbalanceDest"] - work["oldbalanceDest"]
    return work
