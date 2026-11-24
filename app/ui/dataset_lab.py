"""
dataset_lab.py
--------------
Phase 7 UI.

  render_datasets_section()  - left sidebar: upload + file list + remove
  render_dataset_workspace() - main area: "Data explorer" with tabs
                               Overview / Quality / Charts / Machine learning / Images
  dataset_context(chat_id)   - short text description of the data that is
                               given to the language model with each question
"""

import os

import pandas as pd
import time

import streamlit as st

from app import activity

from app.datasets import advice as adv
from app.datasets.baseline import run_baseline
from app.datasets.loader import (
    IMAGE_EXT, TABLE_EXT, abs_path, excel_sheets, list_items,
    load_table, remove_item, save_upload,
)
from app.datasets.profile import LEVELS, profile_table, profile_text
from app.datasets.report import build_report
from app.ui.components import badge, esc, section_title

UPLOAD_TYPES = sorted(e.lstrip(".") for e in TABLE_EXT | IMAGE_EXT) + ["zip"]
CHART_TYPES = ["Distribution (numbers)", "Category counts", "Correlation heatmap", "Scatter plot", "Missing values"]
PLOT_COLORS = ["#8E7CC3", "#6F8A5E", "#E08E7C", "#4C5A7D", "#C9A227", "#5F9EA0"]

import plotly.express as _px
_px.defaults.color_discrete_sequence = PLOT_COLORS   # charts use the app palette


# ------------------------------------------------------------------ sidebar
def render_datasets_section():
    chat_id = st.session_state["current_chat_id"]
    head_title, head_manage = st.columns([2, 3], vertical_alignment="center")
    with head_title:
        section_title("Datasets")

    uploads = st.file_uploader(
        "Add datasets", type=UPLOAD_TYPES, accept_multiple_files=True,
        key=f"ds_uploader_{chat_id}", label_visibility="collapsed",
    )
    st.markdown('<div class="psr-hint">CSV · Excel · images · ZIP · private to this chat</div>',
                unsafe_allow_html=True)
    notes = st.session_state.setdefault("ds_notes", {}).setdefault(chat_id, [])
    for f in uploads or []:
        done_key = f"ds_done_{chat_id}_{f.name}_{f.size}"
        if st.session_state.get(done_key):
            continue
        with st.spinner(f"Saving {f.name}…"):
            result = save_upload(chat_id, f.name, f.getvalue())
        st.session_state[done_key] = True
        notes[:] = (notes + result["skipped"])[-5:]

    items = list_items(chat_id)
    n_images = sum(len(v) for v in items["image_groups"].values())
    st.session_state["current_chat_has_sources"] = bool(items["tables"] or n_images)
    st.session_state["current_chat_source_count"] = len(items["tables"]) + (1 if n_images else 0)

    with head_manage:
        if items["tables"] or items["image_groups"]:
            with st.popover("Manage", use_container_width=True):
                st.caption("Remove files from this chat")
                for rel in items["tables"]:
                    if st.button(f":material/delete: {os.path.basename(rel)}", key=f"rm_{chat_id}_{rel}",
                                 use_container_width=True):
                        remove_item(chat_id, rel)
                        st.rerun()
                for folder, files in items["image_groups"].items():
                    if st.button(f":material/delete: {folder} ({len(files)} images)",
                                 key=f"rmg_{chat_id}_{folder}", use_container_width=True):
                        remove_item(chat_id, folder)
                        st.rerun()

    if not (items["tables"] or n_images):
        st.markdown('<div class="psr-hint">No data yet. Add a CSV, Excel file, images or a ZIP.</div>',
                    unsafe_allow_html=True)
    for rel in items["tables"]:
        problem = ""
        try:  # cached, so this is cheap after the first time
            load_table(abs_path(chat_id, rel))
        except ValueError as exc:
            problem = str(exc)
        status = badge("failed") if problem else badge("ready")
        detail = f'<div class="psr-meta" style="margin-top:3px">{esc(problem[:90])}</div>' if problem else ""
        st.markdown(f'<div class="psr-source"><div style="min-width:0"><div class="psr-source-name">{esc(os.path.basename(rel))}</div>'
                    f'<div class="psr-source-meta">{status}</div>{detail}</div></div>', unsafe_allow_html=True)
    if n_images:
        st.markdown(f'<div class="psr-source"><div style="min-width:0"><div class="psr-source-name">{n_images} images in '
                    f'{len(items["image_groups"])} folder(s)</div><div class="psr-source-meta">{badge("ready")}</div></div></div>',
                    unsafe_allow_html=True)
    for note in notes:
        st.caption(f"⚠ Skipped — {note}")


# ----------------------------------------------------------------- workspace
def _dark(fig):
    fig.update_layout(
        template="plotly_white", font=dict(color="#2A3350", size=14), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=40, b=10), colorway=PLOT_COLORS, height=360,
    )
    return fig


def _chart(df: pd.DataFrame, prof: dict, chat_id: str):
    import plotly.express as px

    sample = df.sample(20000, random_state=0) if len(df) > 20000 else df
    numeric = [c["name"] for c in prof["columns"] if c["kind"] == "numeric"]
    categorical = [c["name"] for c in prof["columns"] if c["kind"] == "categorical"]
    kind = st.selectbox("Chart", CHART_TYPES, key=f"chart_kind_{chat_id}")

    if kind == CHART_TYPES[0]:
        if not numeric:
            return st.info("ℹ This table has no numeric columns.")
        col = st.selectbox("Column", numeric, key=f"chart_num_{chat_id}")
        st.plotly_chart(_dark(px.histogram(sample, x=col, nbins=30, title=f"Distribution of {col}")), use_container_width=True)
    elif kind == CHART_TYPES[1]:
        options = categorical or [c["name"] for c in prof["columns"]]
        col = st.selectbox("Column", options, key=f"chart_cat_{chat_id}")
        counts = df[col].astype(str).value_counts().head(15).reset_index()
        counts.columns = [col, "count"]
        st.plotly_chart(_dark(px.bar(counts, x=col, y="count", title=f"Most common values of {col}")), use_container_width=True)
    elif kind == CHART_TYPES[2]:
        if len(numeric) < 2:
            return st.info("ℹ Need at least two numeric columns.")
        cols = numeric[:25]
        if len(numeric) > 25:
            st.caption("Showing the first 25 numeric columns.")
        fig = px.imshow(df[cols].corr(), text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                        title="Correlation between numeric columns")
        st.plotly_chart(_dark(fig).update_layout(height=480), use_container_width=True)
    elif kind == CHART_TYPES[3]:
        if len(numeric) < 2:
            return st.info("ℹ Need at least two numeric columns.")
        x = st.selectbox("X axis", numeric, key=f"sc_x_{chat_id}")
        y = st.selectbox("Y axis", numeric, index=1, key=f"sc_y_{chat_id}")
        color = st.selectbox("Colour by (optional)", ["(none)"] + [c for c in categorical if df[c].nunique() <= 12],
                             key=f"sc_c_{chat_id}")
        fig = px.scatter(sample, x=x, y=y, color=None if color == "(none)" else color, opacity=0.7,
                         title=f"{y} vs {x}")
        st.plotly_chart(_dark(fig), use_container_width=True)
    else:
        missing = pd.DataFrame([{"column": c["name"], "missing %": c["missing_pct"]} for c in prof["columns"] if c["missing"]])
        if missing.empty:
            st.success("✓ No missing values in this table.")
        else:
            st.plotly_chart(_dark(px.bar(missing, x="column", y="missing %", title="Missing values per column")), use_container_width=True)


def _ml_tab(df, prof, name, chat_id):
    columns = [c["name"] for c in prof["columns"]]
    target = st.selectbox("Column you want to predict (target)", ["(none — just explore)"] + columns,
                          key=f"target_{chat_id}_{name}")
    if target.startswith("("):
        for tip in adv.no_target_advice(prof):
            st.markdown(f"- {tip}")
        return None, None, None
    advice = adv.recommend(df, prof, target)
    st.markdown(f"**Task type:** `{advice['task']}` · {advice['n_features']} candidate feature columns")
    for title, key, icon in (("Warnings", "warnings", "⚠"), ("Columns to drop or check", "drop", "ℹ"),
                             ("Preprocessing steps", "preprocessing", "•"), ("Models to try, in order", "models", "•"),
                             ("How to measure success", "metrics", "•")):
        if advice[key]:
            st.markdown(f"**{title}**")
            st.markdown("\n".join(f"- {icon + ' ' if icon != '•' else ''}{t}" for t in advice[key]))

    st.markdown("**Quick baseline** — does a simple model beat guessing?")
    bkey = f"baseline_{chat_id}_{name}_{target}"
    if st.button("Run quick baseline (about 10–60 s)", key=f"run_{bkey}"):
        with st.spinner("Training small models with 3-fold cross-validation…"):
            started = time.time()
            st.session_state[bkey] = run_baseline(df, prof, target, advice["task"])
            activity.log("baseline", f"{name} → {target}", section="dataset_lab", seconds=time.time() - started)
    baseline = st.session_state.get(bkey)
    if baseline:
        if baseline.get("error"):
            st.error(f"✕ {baseline['error']}")
        else:
            st.caption(f"{baseline['metric']} · {baseline['rows']} rows · {baseline['features']} feature columns")
            st.dataframe(pd.DataFrame([{"Model": r["model"], baseline["metric"]: None if r["score"] is None else round(r["score"], 3),
                                        "± spread": None if r["spread"] is None else round(r["spread"], 3)}
                                       for r in baseline["results"]]), hide_index=True, use_container_width=True)
            st.caption("A model is only useful if it clearly beats the Dummy row.")
    return target, advice, baseline


def _images_tab(chat_id, groups):
    from PIL import Image

    counts = {k: len(v) for k, v in groups.items()}
    st.dataframe(pd.DataFrame({"Folder (label)": list(counts), "Images": list(counts.values())}),
                 hide_index=True, use_container_width=True)
    sizes, modes, checked = [], set(), 0
    for files in groups.values():
        for rel in files[:40]:
            if checked >= 200:
                break
            try:
                with Image.open(abs_path(chat_id, rel)) as im:
                    sizes.append(im.size)
                    modes.add(im.mode)
                checked += 1
            except Exception:
                pass
    info = {}
    if sizes:
        info = {"min": min(sizes, key=lambda s: s[0] * s[1]), "max": max(sizes, key=lambda s: s[0] * s[1]), "modes": modes}
        st.caption(f"Checked {checked} images · sizes {info['min'][0]}x{info['min'][1]} to {info['max'][0]}x{info['max'][1]} · modes {', '.join(sorted(modes))}")
    advice = adv.image_advice(counts, info)
    for w in advice["warnings"]:
        st.markdown(f"- ⚠ {w}")
    for n in advice["notes"]:
        st.markdown(f"- ℹ {n}")
    folder = st.selectbox("Preview folder", list(groups), key=f"img_folder_{chat_id}")
    shown = groups[folder][:8]
    cols = st.columns(4)
    for i, rel in enumerate(shown):
        with cols[i % 4]:
            st.image(abs_path(chat_id, rel), caption=os.path.basename(rel)[:24], use_column_width=True)


def render_dataset_workspace():
    chat_id = st.session_state["current_chat_id"]
    items = list_items(chat_id)
    tables, groups = items["tables"], items["image_groups"]
    if not tables and not groups:
        st.markdown('<div class="psr-hint">Add a CSV, Excel file, images or a ZIP under <b>Datasets</b> '
                    "(press <b>Library</b> in the top bar) to open the data explorer.</div>", unsafe_allow_html=True)
        return

    with st.expander("Data explorer", expanded=not st.session_state.get("messages")):
        df = prof = name = None
        if tables:
            readable = []
            for rel in tables:  # open on a table that can actually be read
                try:
                    load_table(abs_path(chat_id, rel))
                    readable.append(rel)
                except ValueError:
                    pass
            default = tables.index(readable[0]) if readable else 0
            name = st.selectbox("Table", tables, index=default, key=f"table_{chat_id}")
            sheet = None
            path = abs_path(chat_id, name)
            if name.lower().endswith(".xlsx"):
                try:
                    sheets = excel_sheets(path)
                    sheet = st.selectbox("Sheet", sheets, key=f"sheet_{chat_id}_{name}") if len(sheets) > 1 else sheets[0]
                except Exception as exc:
                    st.error(f"✕ Could not open the workbook: {str(exc)[:120]}")
            try:
                df, truncated = load_table(path, sheet)
                if truncated:
                    st.warning("⚠ Table has more than 200,000 rows; only the first 200,000 are used.")
                prof = profile_table(df)
            except ValueError as exc:
                st.error(f"✕ Could not read {name}: {exc}")

        tab_names = (["Overview", "Quality", "Charts", "Machine learning"] if prof else []) + (["Images"] if groups else [])
        tabs = st.tabs(tab_names)
        target = advice = baseline = None
        index = 0
        if prof:
            with tabs[0]:
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Rows", f"{prof['rows']:,}")
                c2.metric("Columns", prof["cols"])
                c3.metric("Missing cells", f"{prof['missing_pct']}%")
                c4.metric("Duplicate rows", prof["duplicates"])
                st.markdown("**First rows**")
                st.dataframe(df.head(50), use_container_width=True)
                st.markdown("**Columns**")
                st.dataframe(pd.DataFrame([{"Column": c["name"], "Type": c["kind"], "Missing %": c["missing_pct"],
                                            "Unique": c["unique"], "Example / range": c.get("top") or (f"{c['min']:.4g} to {c['max']:.4g}" if "min" in c else "")}
                                           for c in prof["columns"]]), hide_index=True, use_container_width=True)
            with tabs[1]:
                for level, text in prof["issues"]:
                    st.markdown(f"**{LEVELS[level]}** — {text}")
            with tabs[2]:
                _chart(df, prof, chat_id)
            with tabs[3]:
                target, advice, baseline = _ml_tab(df, prof, name, chat_id)
            index = 4
        if groups:
            with tabs[index]:
                _images_tab(chat_id, groups)
        if prof:
            st.download_button(
                "Download dataset report (Markdown)",
                data=build_report(name, prof, target, advice, baseline).encode("utf-8"),
                file_name=f"{os.path.splitext(os.path.basename(name))[0]}-report.md", mime="text/markdown",
                key=f"report_{chat_id}", on_click=activity.log, args=("export", "dataset report", "dataset_lab"),
            )


# --------------------------------------------------------- context for chat
def dataset_context(chat_id: str) -> str:
    """Short description of this chat's data, sent to the model with each question."""
    items = list_items(chat_id)
    parts = []
    for rel in items["tables"][:3]:
        try:
            df, _ = load_table(abs_path(chat_id, rel))
            parts.append(profile_text(rel, df, profile_table(df)))
        except ValueError:
            parts.append(f"Table: {rel} — could not be read.")
    if items["image_groups"]:
        parts.append("Image folders: " + "; ".join(f"{k}: {len(v)} images" for k, v in items["image_groups"].items()))
    return "\n\n".join(parts)[:6000]
