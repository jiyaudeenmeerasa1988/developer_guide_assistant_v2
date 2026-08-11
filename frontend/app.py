from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Makes `streamlit run frontend/app.py` work reliably from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.api_client import ask, clear_session, health  # noqa: E402
from frontend.config import (  # noqa: E402
    APP_NAME,
    HISTORY_TITLE_LENGTH,
    MAX_CONVERSATIONS,
    SHOW_CONVERSATION_HISTORY,
    SHOW_REFERENCES,
    TAGLINE,
    WELCOME_TEXT,
    WELCOME_TITLE,
)
from frontend.history import (  # noqa: E402
    add_message,
    clear_all_conversations,
    get_active_conversation,
    initialize_history,
    recent_conversations,
    remove_empty_inactive_conversations,
    start_new_conversation,
    switch_conversation,
)
from frontend.ui_helpers import (  # noqa: E402
    STARTER_PROMPTS,
    inject_production_css,
    render_active_history_item,
    render_header,
    render_sidebar_brand,
    render_sources,
    render_welcome,
)

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded" if SHOW_CONVERSATION_HISTORY else "collapsed",
)
inject_production_css()
initialize_history(st.session_state)
remove_empty_inactive_conversations(st.session_state)

try:
    service_ready = health().get("status") in {"ok", "degraded"}
except Exception:
    service_ready = False

if SHOW_CONVERSATION_HISTORY:
    with st.sidebar:
        render_sidebar_brand(APP_NAME)

        if st.button("＋ New chat", use_container_width=True, type="primary"):
            start_new_conversation(st.session_state)
            remove_empty_inactive_conversations(st.session_state)
            st.rerun()

        st.markdown('<div class="sidebar-section">Conversations</div>', unsafe_allow_html=True)
        active_id = st.session_state.active_conversation_id
        conversations = recent_conversations(st.session_state, MAX_CONVERSATIONS)

        for conversation in conversations:
            session_id = conversation["session_id"]
            title = conversation["title"]
            if session_id == active_id:
                render_active_history_item(title)
            else:
                if st.button(
                    f"💬 {title}",
                    key=f"history_{session_id}",
                    use_container_width=True,
                ):
                    switch_conversation(st.session_state, session_id)
                    st.rerun()

        if len(conversations) > 1 or conversations[0].get("messages"):
            st.markdown('<div class="sidebar-section">History</div>', unsafe_allow_html=True)
            if st.button("Clear conversation history", use_container_width=True):
                session_ids = clear_all_conversations(st.session_state)
                for session_id in session_ids:
                    try:
                        clear_session(session_id)
                    except Exception:
                        pass
                st.rerun()

        st.markdown(
            '<div class="sidebar-note">Your recent chats appear here while this browser session is active.</div>',
            unsafe_allow_html=True,
        )

active = get_active_conversation(st.session_state)
messages = active["messages"]
session_id = active["session_id"]

# Center the main conversation area even in wide mode.
left_space, main_col, right_space = st.columns([0.12, 0.76, 0.12])
with main_col:
    render_header(APP_NAME, TAGLINE, service_ready)

    if not service_ready:
        st.markdown(
            '<div class="service-error">The documentation assistant is temporarily unavailable. Please try again shortly.</div>',
            unsafe_allow_html=True,
        )

    selected_prompt = None
    if not messages:
        render_welcome(WELCOME_TITLE, WELCOME_TEXT)
        cols = st.columns(2)
        for index, prompt in enumerate(STARTER_PROMPTS):
            with cols[index % 2]:
                if st.button(prompt, key=f"starter_{session_id}_{index}", use_container_width=True):
                    selected_prompt = prompt

    for message in messages:
        avatar = "👤" if message["role"] == "user" else "📘"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if SHOW_REFERENCES and message.get("sources"):
                render_sources(message["sources"])

    question = st.chat_input(
        "Ask a question about the developer documentation...",
        disabled=not service_ready,
    )
    question = selected_prompt or question

    if question:
        add_message(
            st.session_state,
            "user",
            question,
            title_length=HISTORY_TITLE_LENGTH,
        )
        with st.chat_message("user", avatar="👤"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="📘"):
            try:
                with st.spinner("Finding the best answer..."):
                    result = ask(question, session_id)
                answer = result["answer"]
                sources = result.get("sources", [])
                st.markdown(answer)
                if SHOW_REFERENCES and sources:
                    render_sources(sources)
                add_message(
                    st.session_state,
                    "assistant",
                    answer,
                    sources=sources,
                    title_length=HISTORY_TITLE_LENGTH,
                )
            except Exception:
                friendly = "I couldn't complete that request right now. Please try again."
                st.error(friendly)
                add_message(
                    st.session_state,
                    "assistant",
                    friendly,
                    title_length=HISTORY_TITLE_LENGTH,
                )

        st.rerun()
