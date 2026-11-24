"""report.py — Markdown report of a dataset analysis (downloadable)."""

from datetime import datetime

from app.datasets.profile import LEVELS


def build_report(name: str, prof: dict, target: str = None, advice: dict = None, baseline: dict = None) -> str:
    lines = [f"# Dataset report: {name}", "",
             f"_Created {datetime.now().strftime('%Y-%m-%d %H:%M')} by Personal Study Room. "
             "Numbers come from pandas; model tips are rule-based._", "",
             "## Overview", "",
             f"- Rows: {prof['rows']}", f"- Columns: {prof['cols']}",
             f"- Missing cells: {prof['missing_cells']} ({prof['missing_pct']}%)",
             f"- Duplicate rows: {prof['duplicates']}", "",
             "## Columns", "", "| Column | Type | Missing % | Unique | Notes |", "|---|---|---|---|---|"]
    for c in prof["columns"]:
        note = (f"min {c['min']:.4g}, max {c['max']:.4g}, mean {c['mean']:.4g}" if "min" in c else c.get("top", ""))
        lines.append(f"| {c['name']} | {c['kind']} | {c['missing_pct']} | {c['unique']} | {str(note).replace('|', '/')} |")
    lines += ["", "## Data quality", ""]
    lines += [f"- **{LEVELS[level]}** — {text}" for level, text in prof["issues"]]
    if target and advice:
        lines += ["", f"## Machine-learning advice (target: `{target}`)", "", f"**Task type:** {advice['task']}", ""]
        for title, key in (("Warnings", "warnings"), ("Columns to drop or check", "drop"),
                           ("Preprocessing", "preprocessing"), ("Models to try", "models"), ("Metrics", "metrics")):
            if advice[key]:
                lines += [f"### {title}", ""] + [f"- {t}" for t in advice[key]] + [""]
    if baseline and baseline.get("results"):
        lines += ["## Quick baseline", "", f"Metric: {baseline['metric']} · {baseline['rows']} rows · {baseline['features']} features · 3-fold CV", ""]
        for r in baseline["results"]:
            lines.append(f"- {r['model']}: " + (f"{r['score']:.3f} ± {r['spread']:.3f}" if r["score"] is not None else "failed"))
    return "\n".join(lines) + "\n"
