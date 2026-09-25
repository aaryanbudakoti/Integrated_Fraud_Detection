import pandas as pd
from src.graph.features import build_account_graph, graph_features_for_accounts

def test_graph():
    df=pd.DataFrame([
        {"nameOrig":"A","nameDest":"B","amount":10},
        {"nameOrig":"A","nameDest":"C","amount":20},
    ])
    g=build_account_graph(df)
    f=graph_features_for_accounts(g,["A"])
    assert int(f.iloc[0]["degree"])==2
