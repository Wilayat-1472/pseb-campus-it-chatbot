"""Cedar Campus IT Desk: bounded public demo with an owner-managed API key."""
from collections import deque
import os
import re
from threading import Lock
from time import monotonic
import streamlit as st
from chatbot import Desk, call_gemini

class RateLimited:
    def __init__(self):
        self._calls = deque()
        self._lock = Lock()
    def __call__(self, body):
        now = monotonic()
        with self._lock:
            while self._calls and now - self._calls[0] >= 86400:
                self._calls.popleft()
            if len(self._calls) >= 30 or sum(now - t < 60 for t in self._calls) >= 4:
                raise RuntimeError("Demo request limit reached.")
            self._calls.append(now)
        return call_gemini(body)

@st.cache_resource
def transport():
    return RateLimited()

st.set_page_config(page_title="Cedar Campus IT Desk", page_icon="💬")
st.title("Cedar Campus IT Desk")
st.caption("Practice chatbot for a fictional campus. Ask about Wi-Fi, portal sign-in or printing.")
st.info("Questions and recent replies are sent to Google Gemini. Use fictional questions only. Do not type a password, code, email address or other personal information.")
# Explicitly initialize Streamlit's secret manager before using os.environ.
try:
    key = st.secrets.get("GEMINI_API_KEY")
    model = st.secrets.get("GEMINI_MODEL")
except (FileNotFoundError, KeyError):
    key = model = None
if isinstance(key, str) and key.strip():
    os.environ["GEMINI_API_KEY"] = key.strip()
if isinstance(model, str) and model.strip():
    os.environ["GEMINI_MODEL"] = model.strip()
os.environ.setdefault("GEMINI_MODEL", "gemini-3.5-flash-lite")
if not os.environ.get("GEMINI_API_KEY"):
    st.warning("Live Gemini access has not been configured by the app owner yet.")
if not st.checkbox("Use the demo with fictional questions"):
    st.stop()
if st.button("Clear conversation"):
    st.session_state.pop("desk", None)
    st.session_state.pop("display", None)
if "desk" not in st.session_state:
    st.session_state.desk = Desk(transport=transport())
    st.session_state.display = []
for role, message in st.session_state.display:
    with st.chat_message(role):
        st.text(message)
if question := st.chat_input("Try: How do I join campus Wi-Fi?", max_chars=400):
    if re.search(r"\b[^\s@]+@[^\s@]+\.[^\s@]+|\b(?:\+?\d[ .()\-]*){8,}\b", question):
        st.warning("Remove email addresses and phone numbers before asking.")
    else:
        answer = st.session_state.desk.ask(question)
        st.session_state.display = [*st.session_state.display, ("user", question), ("assistant", answer)][-12:]
        st.rerun()
