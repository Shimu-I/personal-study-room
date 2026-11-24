"""
baseline.py
-----------
Optional quick check: how well does a simple model beat a dummy on your
table? Uses scikit-learn (listed in requirements.txt). Runs on a sample
of at most 20,000 rows with 3-fold cross-validation, so it finishes in
seconds to a minute on a CPU.
"""

import pandas as pd

MAX_ROWS = 20_000


def run_baseline(df: pd.DataFrame, prof: dict, target: str, task: str) -> dict:
    """Returns {"results": [{"model","score","spread"}], "metric": str, "rows": int, "features": int} or {"error": str}."""
    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.dummy import DummyClassifier, DummyRegressor
        from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LogisticRegression, Ridge
        from sklearn.model_selection import StratifiedKFold, KFold, cross_val_score
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
    except ImportError:
        return {"error": "scikit-learn is not installed. Run: pip install scikit-learn==1.5.2"}

    kinds = {c["name"]: c["kind"] for c in prof["columns"]}
    data = df.dropna(subset=[target])
    if len(data) > MAX_ROWS:
        data = data.sample(MAX_ROWS, random_state=0)
    numeric = [c for c, k in kinds.items() if k == "numeric" and c != target]
    categorical = [c for c, k in kinds.items() if k == "categorical" and c != target
                   and data[c].nunique() <= 50]
    if not numeric and not categorical:
        return {"error": "No usable feature columns (numbers or short categories) were found."}
    X, y = data[numeric + categorical], data[target]

    classification = task != "regression"
    if classification:
        counts = y.value_counts()
        if len(data) < 30 or counts.min() < 3:
            return {"error": "Too few rows in the smallest class (need at least 3) for cross-validation."}
        y = y.astype(str)
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=0)
        scoring, metric = "f1_macro", "F1 (macro)"
    else:
        if len(data) < 30:
            return {"error": "Need at least 30 rows for cross-validation."}
        cv = KFold(n_splits=3, shuffle=True, random_state=0)
        scoring, metric = "r2", "R²"

    def prep(scale):
        num = [("imp", SimpleImputer(strategy="median"))] + ([("sc", StandardScaler())] if scale else [])
        return ColumnTransformer([
            ("num", Pipeline(num), numeric),
            ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                              ("oh", OneHotEncoder(handle_unknown="ignore"))]), categorical),
        ])

    if classification:
        candidates = [
            ("Dummy (most frequent)", Pipeline([("p", prep(False)), ("m", DummyClassifier(strategy="most_frequent"))])),
            ("Logistic Regression", Pipeline([("p", prep(True)), ("m", LogisticRegression(max_iter=500))])),
            ("Random Forest", Pipeline([("p", prep(False)), ("m", RandomForestClassifier(n_estimators=100, max_depth=12, random_state=0, n_jobs=1))])),
        ]
    else:
        candidates = [
            ("Dummy (mean)", Pipeline([("p", prep(False)), ("m", DummyRegressor())])),
            ("Ridge Regression", Pipeline([("p", prep(True)), ("m", Ridge())])),
            ("Random Forest", Pipeline([("p", prep(False)), ("m", RandomForestRegressor(n_estimators=100, max_depth=12, random_state=0, n_jobs=1))])),
        ]
    results = []
    for name, model in candidates:
        try:
            scores = cross_val_score(model, X, y, cv=cv, scoring=scoring)
            results.append({"model": name, "score": float(scores.mean()), "spread": float(scores.std())})
        except Exception as exc:
            results.append({"model": name, "score": None, "spread": None, "error": str(exc)[:100]})
    return {"results": results, "metric": metric, "rows": len(data), "features": len(numeric) + len(categorical)}
