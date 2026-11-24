"""
auth.py
-------
An OPTIONAL password screen. It is off by default (running on your own computer needs none).

Turn it on before you share the app on a network or the internet:

    export PSR_PASSWORD="choose-a-long-password"
    ./run.sh

Without that variable the app opens directly. This is basic protection: it keeps casual
visitors out, but it is not a replacement for HTTPS or a proper login system. If you put
the app on the internet, run it behind HTTPS (for example a Cloudflare Tunnel).
"""

import hmac
import os
import time

import streamlit as st

MAX_TRIES = 5
LOCK_SECONDS = 60


def password_required() -> bool:
    return bool(os.environ.get("PSR_PASSWORD"))


def check_password(attempt: str, expected: str) -> bool:
    """Compares in constant time, so the timing does not leak how many letters were right."""
    return hmac.compare_digest(attempt.encode("utf-8"), expected.encode("utf-8"))


def require_password() -> None:
    """Stops the page (st.stop) until the right password was typed. Does nothing if no password is set."""
    expected = os.environ.get("PSR_PASSWORD", "")
    if not expected or st.session_state.get("psr_authed"):
        return

    locked_until = st.session_state.get("psr_locked_until", 0)
    st.markdown('<h2 style="margin-top:12vh">🔒 Personal Study Room</h2>', unsafe_allow_html=True)
    if time.time() < locked_until:
        st.error(f"✕ Too many wrong tries. Wait {int(locked_until - time.time()) + 1} seconds and refresh.")
        st.stop()

    with st.form("psr_login"):
        attempt = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Open", type="primary")
    if submitted:
        if check_password(attempt, expected):
            st.session_state["psr_authed"] = True
            st.session_state["psr_tries"] = 0
            st.rerun()
        tries = st.session_state.get("psr_tries", 0) + 1
        st.session_state["psr_tries"] = tries
        if tries >= MAX_TRIES:
            st.session_state["psr_locked_until"] = time.time() + LOCK_SECONDS
            st.session_state["psr_tries"] = 0
        st.error("✕ Wrong password.")
    st.stop()
