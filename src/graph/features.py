import networkx as nx
import pandas as pd

def build_account_graph(df):
    G = nx.DiGraph()
    for row in df.itertuples(index=False):
        src = getattr(row, "nameOrig", None)
        dst = getattr(row, "nameDest", None)
        amount = float(getattr(row, "amount", 0.0))
        if src and dst:
            if G.has_edge(src, dst):
                G[src][dst]["weight"] += amount
                G[src][dst]["count"] += 1
            else:
                G.add_edge(src, dst, weight=amount, count=1)
    return G

def graph_features_for_accounts(G, account_ids):
    undirected = G.to_undirected()
    rows = []
    for account in account_ids:
        neighbors = set(undirected.neighbors(account)) if account in undirected else set()
        shared = 0
        for n in neighbors:
            shared += max(0, len(neighbors.intersection(set(undirected.neighbors(n)))) - 1)
        rows.append({
            "account": account,
            "degree": int(undirected.degree(account)) if account in undirected else 0,
            "weighted_degree": float(undirected.degree(account, weight="weight")) if account in undirected else 0.0,
            "shared_neighbours": int(shared),
        })
    return pd.DataFrame(rows)
