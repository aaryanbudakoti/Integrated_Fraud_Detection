import numpy as np

def explain_xgboost(model, X, feature_names, top_n=5):
    try:
        import shap
        explainer = shap.TreeExplainer(model)
        values = explainer.shap_values(X)
        if isinstance(values, list):
            values = values[-1]
        row = np.asarray(values)[0]
        pairs = sorted(zip(feature_names, row), key=lambda x: abs(x[1]), reverse=True)
        return [(name, float(value)) for name, value in pairs[:top_n]]
    except Exception as exc:
        return [("SHAP unavailable", 0.0)]
