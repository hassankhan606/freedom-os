"""
AI-OS GUI Dashboard (Streamlit)
================================
A desktop-like web dashboard for AI-OS -- free, runs locally.

Run:
    streamlit run interfaces/gui/dashboard.py

Provides:
  - Chat interface
  - Live system monitor (CPU/RAM/disk)
  - Notes panel
  - Reminders panel
  - Skills explorer
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import streamlit as st
from core.kernel import Kernel

st.set_page_config(page_title="AI-OS v20.0", page_icon="🤖", layout="wide")


@st.cache_resource
def get_kernel():
    return Kernel()


kernel = get_kernel()

st.title("🤖 AI-OS v20.0 — Free AI Operating Layer")

tab_chat, tab_system, tab_notes, tab_reminders, tab_skills = st.tabs(
    ["💬 Chat", "📊 System", "📝 Notes", "⏰ Reminders", "🧩 Skills"]
)

# ---------------------------------------------------------------- Chat
with tab_chat:
    if "history" not in st.session_state:
        st.session_state.history = []

    for role, msg in st.session_state.history:
        with st.chat_message(role):
            st.markdown(msg)

    user_input = st.chat_input("Ask AI-OS anything...")
    if user_input:
        st.session_state.history.append(("user", user_input))
        with st.chat_message("user"):
            st.markdown(user_input)

        response = kernel.process(user_input, session_id="gui-session")
        st.session_state.history.append(("assistant", response))
        with st.chat_message("assistant"):
            st.markdown(response)

# ---------------------------------------------------------------- System
with tab_system:
    st.subheader("System Status")
    if st.button("Refresh"):
        st.rerun()
    status = kernel.plugins.handle("system status", kernel=kernel)
    st.code(status)

# ---------------------------------------------------------------- Notes
with tab_notes:
    st.subheader("Notes")
    new_note = st.text_input("New note")
    if st.button("Add Note") and new_note:
        kernel.memory.add_note(new_note)
        st.rerun()

    notes = kernel.memory.list_notes()
    for note_id, title, content, created_at in notes:
        col1, col2 = st.columns([5, 1])
        col1.write(f"**[{note_id}]** {content}")
        if col2.button("Delete", key=f"del_note_{note_id}"):
            kernel.memory.delete_note(note_id)
            st.rerun()

# ---------------------------------------------------------------- Reminders
with tab_reminders:
    st.subheader("Reminders")
    reminders = kernel.memory.list_reminders()
    if not reminders:
        st.info("No reminders set.")
    for rid, message, due_at, done in reminders:
        import datetime
        due_str = datetime.datetime.fromtimestamp(due_at).strftime("%Y-%m-%d %H:%M:%S")
        status = "✅" if done else "⏳"
        st.write(f"{status} **[{rid}]** {message} — due {due_str}")

# ---------------------------------------------------------------- Skills
with tab_skills:
    st.subheader("Loaded Skills")
    for skill in kernel.plugins.list_skills():
        with st.expander(skill["name"]):
            st.write(skill["description"])
            st.write("Triggers:", ", ".join(skill["triggers"]))
