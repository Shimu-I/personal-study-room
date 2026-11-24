"""
activity_dashboard.py
---------------------
The "Activity" screen: when you worked, in which section, and what you did.
All numbers come from activity/events.jsonl (see app/activity.py).
"""

import time
from datetime import datetime

import pandas as pd
import streamlit as st

from app import activity, backup
from app.llm.model_choice import active_model, set_model
from app.llm.ollama_client import get_installed_models
from app.llm.speed import measure_speed, verdict
from app.ui.components import section_title

PLOT_COLORS = ["#8E7CC3", "#6F8A5E", "#E08E7C", "#4C5A7D", "#C9A227", "#5F9EA0"]

import plotly.express as _px
_px.defaults.color_discrete_sequence = PLOT_COLORS   # charts use the app palette
RANGES = {"Today": 1, "Last 7 days": 7, "Last 30 days": 30, "All time": None}


def _dark(fig, height=300):
    fig.update_layout(template="plotly_white", font=dict(color="#2A3350", size=14), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=40, b=10), colorway=PLOT_COLORS, height=height)
    return fig


@st.dialog("Clear the activity log?")
def _confirm_clear():
    st.write("This deletes every recorded action and all time totals. Your chats and files are not touched.")
    c1, c2 = st.columns(2)
    if c1.button("Clear log", type="primary", use_container_width=True, key="act_clear_yes"):
        activity.clear_log()
        st.rerun()
    if c2.button("Cancel", use_container_width=True, key="act_clear_no"):
        st.rerun()


def _cards(stats: dict, df: pd.DataFrame):
    cols = st.columns(5)
    cols[0].metric("Active time", activity.format_duration(stats["active"]))
    cols[1].metric("Study days", stats["days"])
    cols[2].metric("Questions asked", stats["questions"])
    cols[3].metric("Files added", stats["files"])
    cols[4].metric("Files converted", stats["converted"])
    focus = activity.focus_seconds(df)
    if focus:
        st.caption(f"Focus timer in this period: {activity.format_duration(focus)}")


def _charts(df: pd.DataFrame):
    import plotly.express as px
    names = activity.SECTION_NAMES

    per_section = (df[df["section"] != "activity"].groupby("section")["active"].sum() / 60).rename("minutes").reset_index()
    per_section["Section"] = per_section["section"].map(names).fillna(per_section["section"])
    per_section = per_section.sort_values("minutes", ascending=False)

    per_day = (df.assign(day=df["t"].dt.date).groupby("day")["active"].sum() / 60).rename("minutes").reset_index()

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(per_section, x="Section", y="minutes", title="Estimated minutes per section",
                     text=per_section["minutes"].round(1))
        fig.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(_dark(fig), use_container_width=True)
    with c2:
        fig = px.bar(per_day, x="day", y="minutes", title="Estimated minutes per day")
        fig.update_xaxes(type="category")
        st.plotly_chart(_dark(fig), use_container_width=True)

    by_hour = (df.assign(hour=df["t"].dt.hour).groupby("hour")["active"].sum() / 60).rename("minutes")
    by_hour = by_hour.reindex(range(24), fill_value=0).reset_index()
    fig = px.bar(by_hour, x="hour", y="minutes", title="When in the day you work (minutes by hour)")
    fig.update_xaxes(dtick=1)
    st.plotly_chart(_dark(fig, 260), use_container_width=True)


def _sessions_table(df: pd.DataFrame):
    sessions = (df.groupby("session")
                .agg(start=("t", "min"), end=("t", "max"), active=("active", "sum"), actions=("kind", "size"),
                     main=("section", lambda s: activity.SECTION_NAMES.get(s.value_counts().idxmax(), "")))
                .sort_values("start", ascending=False).reset_index(drop=True))
    show = pd.DataFrame({
        "Date": sessions["start"].dt.strftime("%a %d %b"),
        "From": sessions["start"].dt.strftime("%H:%M"),
        "To": sessions["end"].dt.strftime("%H:%M"),
        "Active time": sessions["active"].map(activity.format_duration),
        "Main section": sessions["main"],
        "Actions": sessions["actions"],
    })
    st.dataframe(show, use_container_width=True, hide_index=True)


def _log_table(df: pd.DataFrame):
    actions = df[~df["kind"].isin(["view"]) & (df["section"] != "activity")].sort_values("t", ascending=False)
    kinds = ["All"] + [activity.KIND_LABELS.get(k, k) for k in sorted(actions["kind"].unique())]
    pick = st.selectbox("Show", kinds, key="act_kind_filter")
    if pick != "All":
        actions = actions[actions["kind"].map(lambda k: activity.KIND_LABELS.get(k, k)) == pick]
    show = pd.DataFrame({
        "Time": actions["t"].dt.strftime("%Y-%m-%d %H:%M:%S"),
        "Section": actions["section"].map(activity.SECTION_NAMES).fillna(""),
        "Action": actions["kind"].map(lambda k: activity.KIND_LABELS.get(k, k)),
        "Detail": actions["detail"],
        "Took": actions["seconds"].map(lambda v: "" if pd.isna(v) else activity.format_duration(v)),
    })
    st.dataframe(show.head(500), use_container_width=True, hide_index=True)
    if len(show) > 500:
        st.caption(f"Showing the newest 500 of {len(show):,} actions. Download the CSV for everything.")
    st.download_button("Download log (CSV)", data=show.to_csv(index=False).encode("utf-8"),
                       file_name="activity-log.csv", mime="text/csv", key="act_csv")



# ---------------------------------------------------------------- today: goal, streak, focus timer
def _today_panel(all_events: pd.DataFrame, settings: dict):
    goal = max(1, int(settings.get("goal_minutes", 30)))
    today = activity.filter_range(all_events, 1)
    minutes = float(today["active"].sum()) / 60 if not today.empty else 0.0
    streak = activity.streaks(all_events)

    section_title("Today")
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        st.progress(min(1.0, minutes / goal), text=f"{minutes:.0f} of {goal} minutes today"
                    + ("  ·  ✓ Goal reached" if minutes >= goal else ""))
    c2.metric("Current streak", f"{streak['current']} day(s)")
    c3.metric("Best streak", f"{streak['best']} day(s)")
    st.caption(f"A day counts for the streak when you are active at least {activity.STREAK_MIN_MINUTES} minutes.")
    _focus_timer()


def _fmt_clock(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds // 3600:d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


@st.fragment(run_every="1s")
def _focus_clock():
    started = st.session_state.get("focus_started")
    if started:
        st.markdown(f'<div class="psr-focus-clock">{_fmt_clock(time.time() - started)}</div>', unsafe_allow_html=True)


def _focus_timer():
    """Start / stop timer for long reading sessions, where you do not click for a while."""
    started = st.session_state.get("focus_started")
    t1, t2 = st.columns([1, 3], vertical_alignment="center")
    if not started:
        if t1.button(":material/play_arrow: Start focus timer", key="focus_start", use_container_width=True):
            st.session_state["focus_started"] = time.time()
            st.rerun()
        t2.caption("Use it for long reading. The page cannot see you reading, so the timer records the time exactly.")
    else:
        if t1.button(":material/stop: Stop and save", key="focus_stop", type="primary", use_container_width=True):
            seconds = time.time() - started
            st.session_state.pop("focus_started", None)
            activity.log("focus", "focus timer", section=st.session_state.get("active_module", "activity"), seconds=seconds)
            st.rerun()
        with t2:
            _focus_clock()


# ---------------------------------------------------------------- model and speed
def _model_panel():
    section_title("Model and speed")
    installed = get_installed_models()
    current = active_model()
    if not installed:
        st.warning("✕ Ollama is not reachable, so installed models cannot be listed. Start it with `ollama serve`.")
        return
    options = installed if current in installed else [current] + installed
    chosen = st.selectbox("Model used for answers, flashcards and literature review", options,
                          index=options.index(current), key="model_pick")
    if chosen != current:
        set_model(chosen)
        st.rerun()
    st.caption("Smaller models answer faster but make more mistakes. Install more with `ollama pull <name>`.")
    if st.button("Run speed test", key="speed_go"):
        with st.spinner(f"Asking {chosen} to write about 80 words…"):
            result = measure_speed(chosen)
        activity.log("speed_test", chosen, section="activity", seconds=result.get("total_s"))
        st.session_state["speed_result"] = {**result, "model": chosen}
    result = st.session_state.get("speed_result")
    if result:
        label, advice = verdict(result)
        if result["ok"]:
            st.markdown(f"**{label}** · {result['model']}: first word after **{result['first_word_s']:.1f} s**, "
                        f"then **{result['words_per_s']:.1f} words per second** ({result['words']} words in {result['total_s']:.1f} s).")
        else:
            st.markdown(f"**{label}** {advice}")
            return
        st.caption(advice + " Run it twice: the first run can include the time to load the model.")


# ---------------------------------------------------------------- backup
def _backup_panel():
    section_title("Backup")
    size = backup.backup_size()
    st.caption(f"Your data on this computer: about {backup.human_size(size)} (books, datasets, search index, chats, "
               "flashcards, converter results, activity log).")
    if st.button(":material/inventory_2: Prepare backup", key="backup_go"):
        with st.spinner("Packing your files…"):
            st.session_state["backup_bytes"] = backup.build_backup()
            st.session_state["backup_name"] = f"study-room-backup-{datetime.now():%Y-%m-%d}.zip"
    if st.session_state.get("backup_bytes"):
        data = st.session_state["backup_bytes"]
        st.download_button(f"Download backup ({backup.human_size(len(data))})", data=data,
                           file_name=st.session_state["backup_name"], mime="application/zip",
                           key="backup_dl", type="primary",
                           on_click=activity.log, args=("export", "backup zip", "activity"))
        st.caption("To restore: stop the app, then run `unzip -o <backup-file>` inside your project folder.")


def render_activity_dashboard():
    st.markdown('<h1 class="psr-page-title">Activity</h1>'
                '<div class="psr-page-sub">Your own study log: when you worked, where, and what you did.</div>',
                unsafe_allow_html=True)
    settings = activity.get_settings()

    all_events = activity.load_events()
    _today_panel(all_events, settings)
    label = st.radio("Period", list(RANGES), horizontal=True, key="act_range", label_visibility="collapsed")
    df = activity.filter_range(all_events, RANGES[label])

    if df.empty:
        st.markdown('<div class="psr-hint" style="margin-top:12px">'
                    + ("Nothing recorded for this period yet. Use any section and come back here."
                       if settings["enabled"] else
                       "Recording is switched off, so nothing is being saved. Turn it on below.")
                    + "</div>", unsafe_allow_html=True)
    else:
        _cards(activity.summary(df), df)
        st.caption("ℹ Time is estimated from your clicks: a gap of more than 5 minutes counts as a break. "
                   "Reading without clicking is credited for up to 5 minutes.")
        section_title("Time and rhythm")
        _charts(df)
        section_title("Work sessions")
        _sessions_table(df)
        section_title("Everything you did")
        _log_table(df)

    _model_panel()
    _backup_panel()
    section_title("Settings")
    goal = st.number_input("Daily goal (minutes)", min_value=5, max_value=600, step=5,
                           value=int(settings.get("goal_minutes", 30)), key="act_goal")
    if goal != settings.get("goal_minutes", 30):
        activity.set_settings(goal_minutes=int(goal))
        st.rerun()
    s1, s2 = st.columns(2)
    enabled = s1.toggle("Record my activity", value=settings["enabled"], key="act_enabled")
    save_text = s2.toggle("Save question and file names", value=settings["save_text"], key="act_save_text",
                          help="Off = only the time and the type of action are saved, no text.")
    if enabled != settings["enabled"] or save_text != settings["save_text"]:
        activity.set_settings(enabled=enabled, save_text=save_text)
        st.rerun()
    st.caption("The log is one file on your computer (`activity/events.jsonl`). Nothing is uploaded.")
    if st.button(":material/delete: Clear activity log", key="act_clear", disabled=all_events.empty):
        _confirm_clear()
