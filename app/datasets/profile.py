"""
profile.py
----------
Plain pandas analysis of one table: column types, missing values,
duplicates, outliers and a list of data-quality findings. No AI involved,
so these numbers are exact.
"""

import pandas as pd

# Status labels: always a symbol AND a word (never colour alone)
LEVELS = {"problem": "✕ Problem", "warning": "⚠ Warning", "info": "ℹ Note"}


def _kind(series: pd.Series, rows: int) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "categorical"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    non_null = series.dropna()
    if non_null.empty:
        return "empty"
    unique_ratio = non_null.nunique() / max(len(non_null), 1)
    avg_len = non_null.astype(str).str.len().mean()
    if avg_len > 40:
        return "text"
    if unique_ratio > 0.9 and rows > 20:
        return "id"
    return "categorical"


def _looks_numeric_text(series: pd.Series) -> bool:
    non_null = series.dropna().astype(str).head(500)
    if non_null.empty:
        return False
    converted = pd.to_numeric(non_null.str.replace(",", "", regex=False), errors="coerce")
    return converted.notna().mean() > 0.9


def profile_table(df: pd.DataFrame) -> dict:
    rows, cols = df.shape
    columns, issues = [], []
    for name in df.columns:
        s = df[name]
        missing = int(s.isna().sum())
        kind = _kind(s, rows)
        info = {
            "name": str(name), "dtype": str(s.dtype), "kind": kind,
            "missing": missing, "missing_pct": round(100 * missing / rows, 1) if rows else 0.0,
            "unique": int(s.nunique(dropna=True)),
        }
        if kind == "numeric" and missing < rows:
            info.update(min=float(s.min()), max=float(s.max()), mean=float(s.mean()), median=float(s.median()))
            q1, q3 = s.quantile(0.25), s.quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                out = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()
                info["outlier_pct"] = round(100 * out / rows, 1)
                if info["outlier_pct"] > 5:
                    issues.append(("info", f"'{name}': {info['outlier_pct']}% of values are outliers (IQR rule)."))
        elif kind in ("categorical", "id", "text") and missing < rows:
            top = s.value_counts(dropna=True).head(3)
            info["top"] = ", ".join(f"{k} ({v})" for k, v in top.items())
        if info["missing_pct"] >= 40:
            issues.append(("problem", f"'{name}': {info['missing_pct']}% missing — consider dropping the column."))
        elif info["missing_pct"] >= 5:
            issues.append(("warning", f"'{name}': {info['missing_pct']}% missing values — needs filling or removing."))
        if info["unique"] <= 1 and rows > 1:
            issues.append(("warning", f"'{name}' has a single value — useless for learning."))
        if kind == "id":
            issues.append(("info", f"'{name}' looks like an ID or free text (almost all values differ) — usually excluded from models."))
        if kind == "categorical" and info["unique"] > 50:
            issues.append(("warning", f"'{name}' has {info['unique']} categories — high cardinality."))
        if s.dtype == object and _looks_numeric_text(s):
            issues.append(("warning", f"'{name}' is stored as text but looks numeric — convert it."))
        columns.append(info)

    duplicates = int(df.duplicated().sum()) if rows else 0
    if duplicates:
        issues.append(("warning", f"{duplicates} duplicate rows ({round(100 * duplicates / rows, 1)}%)."))
    if rows < 100:
        issues.append(("warning", f"Only {rows} rows — results will be unstable."))
    if not issues:
        issues.append(("info", "No data-quality problems found by the automatic checks."))
    order = {"problem": 0, "warning": 1, "info": 2}
    issues.sort(key=lambda i: order[i[0]])

    total_missing = int(df.isna().sum().sum())
    return {
        "rows": rows, "cols": cols, "duplicates": duplicates,
        "missing_cells": total_missing,
        "missing_pct": round(100 * total_missing / (rows * cols), 2) if rows and cols else 0.0,
        "memory_mb": round(df.memory_usage(deep=True).sum() / 1e6, 2),
        "columns": columns, "issues": issues,
    }


def profile_text(name: str, df: pd.DataFrame, prof: dict, max_cols: int = 40) -> str:
    """Compact description of a table for the language model (kept short)."""
    lines = [f"Table: {name} — {prof['rows']} rows x {prof['cols']} columns; "
             f"{prof['missing_pct']}% missing cells; {prof['duplicates']} duplicate rows."]
    for c in prof["columns"][:max_cols]:
        detail = ""
        if c["kind"] == "numeric" and "min" in c:
            detail = f", range {c['min']:.4g} to {c['max']:.4g}, mean {c['mean']:.4g}"
        elif c.get("top"):
            detail = f", top: {c['top']}"
        lines.append(f"- {c['name']} ({c['kind']}, {c['missing_pct']}% missing, {c['unique']} unique{detail})")
    if prof["cols"] > max_cols:
        lines.append(f"... and {prof['cols'] - max_cols} more columns")
    lines.append("First rows:")
    lines.append(df.head(3).iloc[:, :max_cols].to_csv(index=False)[:1200])
    return "\n".join(lines)
