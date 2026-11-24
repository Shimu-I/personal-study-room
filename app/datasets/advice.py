"""
advice.py
---------
Rule-based machine-learning recommendations for a table + chosen target
column, and for image folders. These are deterministic rules (not AI
guesses), so the reasons are always shown next to each tip.
"""

import pandas as pd


def infer_task(series: pd.Series) -> str:
    """'regression', 'binary classification' or 'multiclass classification'."""
    s = series.dropna()
    n_unique = s.nunique()
    if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
        integer_like = bool((s % 1 == 0).all())
        if n_unique > 20 or (not integer_like and n_unique > 10):
            return "regression"
    return "binary classification" if n_unique == 2 else "multiclass classification"


def recommend(df: pd.DataFrame, prof: dict, target: str) -> dict:
    """Returns {"task", "models", "preprocessing", "metrics", "warnings", "drop"} (lists of text)."""
    rows = len(df)
    cols = {c["name"]: c for c in prof["columns"]}
    y = df[target]
    task = infer_task(y)
    classification = task != "regression"
    features = [c for c in cols if c != target]

    warnings, preprocessing, models, metrics, drop = [], [], [], [], []

    # -- target problems
    miss = int(y.isna().sum())
    if miss:
        preprocessing.append(f"Remove the {miss} rows where '{target}' is missing (you cannot learn from them).")
    if cols[target]["kind"] == "id":
        warnings.append(f"'{target}' looks like an ID — it is probably not a useful target.")

    # -- features to drop / leakage
    for name in features:
        c = cols[name]
        if c["kind"] in ("id", "text"):
            drop.append(f"'{name}' ({c['kind']}) — nearly every value is different.")
        elif c["unique"] <= 1:
            drop.append(f"'{name}' — one value only.")
        elif c["missing_pct"] >= 60:
            drop.append(f"'{name}' — {c['missing_pct']}% missing.")
        if target.lower() in name.lower() or name.lower() in target.lower():
            warnings.append(f"Possible leakage: '{name}' has a name similar to the target '{target}'.")
    if pd.api.types.is_numeric_dtype(y):
        numeric = df[[n for n in features if cols[n]["kind"] == "numeric"]]
        if not numeric.empty:
            corr = numeric.corrwith(y.astype(float)).abs()
            for name, value in corr.items():
                if value >= 0.95:
                    warnings.append(f"Possible leakage: '{name}' is {value:.2f} correlated with the target — check it is available at prediction time.")

    # -- imbalance
    if classification:
        shares = y.value_counts(normalize=True)
        if len(shares) > 1 and shares.min() < 0.2:
            warnings.append(
                f"Imbalanced classes: '{shares.idxmin()}' is only {shares.min() * 100:.1f}% of the rows. "
                "Plain accuracy will look good even for a useless model.")
            preprocessing.append("Use stratified train/test splits and class weights (class_weight='balanced').")
        if len(shares) > 20:
            warnings.append(f"{len(shares)} different classes — consider grouping rare ones.")

    # -- preprocessing
    n_missing_cols = sum(1 for n in features if 0 < cols[n]["missing_pct"] < 60)
    if n_missing_cols:
        preprocessing.append(f"Fill missing values in {n_missing_cols} column(s): median for numbers, most frequent for categories.")
    n_cat = sum(1 for n in features if cols[n]["kind"] == "categorical")
    n_num = sum(1 for n in features if cols[n]["kind"] == "numeric")
    if n_cat:
        preprocessing.append(f"One-hot encode the {n_cat} categorical column(s) (ignore unseen categories).")
    if n_num:
        preprocessing.append("Scale numeric columns (StandardScaler) for linear models, SVM or KNN; trees do not need it.")
    if any(cols[n]["kind"] == "datetime" for n in features):
        preprocessing.append("Split date columns into year/month/day-of-week. If the data is a time series, split by TIME, not randomly.")
    if any(cols[n]["kind"] == "text" for n in features):
        preprocessing.append("Free-text columns need TF-IDF features or a text model; the simple baseline below ignores them.")

    # -- models (cheap and strong first)
    if classification:
        models += ["Logistic Regression — fast, explainable baseline.",
                   "Random Forest — strong default for mixed tables, little tuning.",
                   "HistGradientBoosting — often the best accuracy on tables, handles missing values."]
        metrics += (["F1-score (macro) and PR-AUC — better than accuracy for imbalanced classes."]
                    if any("Imbalanced" in w for w in warnings) else ["Accuracy and F1-score (macro)."])
        metrics.append("Confusion matrix to see WHICH classes get confused.")
    else:
        models += ["Ridge / Linear Regression — fast, explainable baseline.",
                   "Random Forest Regressor — handles non-linear patterns.",
                   "HistGradientBoosting Regressor — often the best accuracy on tables."]
        metrics += ["MAE (average error in the target's units) and RMSE (punishes big misses).", "R² to compare against 'predict the mean'."]
    if rows < 500:
        warnings.append(f"Small dataset ({rows} rows): prefer simple models and repeated 5-fold cross-validation; avoid deep learning.")
    elif rows > 100_000:
        models.append("Large dataset: start with HistGradientBoosting; Random Forest gets slow on a CPU.")
    if len(features) > rows / 5:
        warnings.append("Many more columns than rows would justify — use feature selection or strong regularisation.")
    metrics.append("Always compare with a dummy baseline (predict majority class / mean).")

    return {"task": task, "models": models, "preprocessing": preprocessing,
            "metrics": metrics, "warnings": warnings, "drop": drop, "n_features": len(features)}


def no_target_advice(prof: dict) -> list:
    """Tips when no target column is chosen (exploration only)."""
    tips = ["Pick a target column above to get model advice."]
    n_num = sum(1 for c in prof["columns"] if c["kind"] == "numeric")
    if n_num >= 3:
        tips.append("Without a target: try PCA to see structure and KMeans to look for groups (scale the numbers first).")
    return tips


def image_advice(groups: dict, sizes: dict) -> dict:
    """
    groups: {class folder: image count}; sizes: {"min": (w,h), "max": (w,h), "modes": set}.
    Returns {"notes": [...], "warnings": [...]}.
    """
    notes, warnings = [], []
    total = sum(groups.values())
    labelled = {k: v for k, v in groups.items() if k not in (".", "images")}
    if len(labelled) >= 2:
        notes.append(f"{len(labelled)} class folders found — this looks like an image-classification dataset (folder name = label).")
        lo, hi = min(labelled.values()), max(labelled.values())
        if lo * 3 < hi:
            warnings.append(f"Imbalanced: the smallest class has {lo} images, the largest {hi}. Use augmentation or class weights.")
        if lo < 30:
            warnings.append(f"A class has only {lo} images — too few to train from scratch.")
    if total < 1000:
        notes.append("Under ~1000 images: use transfer learning (a pretrained model such as ResNet18 / MobileNet / EfficientNet-B0) and train only the last layer.")
    else:
        notes.append("Fine-tune a small pretrained CNN (MobileNet / EfficientNet-B0). Training on a CPU is slow — a free GPU notebook helps.")
    notes.append("Hold out 15–20% of images for testing and keep similar images (same patient/scene) on the same side of the split.")
    if sizes.get("min") and sizes.get("max") and sizes["min"] != sizes["max"]:
        notes.append(f"Image sizes differ ({sizes['min'][0]}x{sizes['min'][1]} to {sizes['max'][0]}x{sizes['max'][1]}): resize to one size (for example 224x224).")
    if len(sizes.get("modes", [])) > 1:
        warnings.append(f"Mixed colour modes {sorted(sizes['modes'])}: convert all to RGB.")
    return {"notes": notes, "warnings": warnings}
