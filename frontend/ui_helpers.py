from __future__ import annotations

from pathlib import Path

import streamlit as st


STARTER_PROMPTS = [
    "How do I authenticate with the API?",
    "What are the API rate limits?",
    "Explain the common API errors.",
    "How should retries be handled?",
]


def inject_production_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --ink: #172033;
            --muted: #667085;
            --line: #E7EAF0;
            --surface: #FFFFFF;
            --surface-soft: #F7F9FC;
            --accent: #3458EB;
        }
        .stApp { background: #F7F9FC; }
        #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
        header[data-testid="stHeader"] { background: transparent; }
        .block-container { max-width: 920px; padding-top: 1.6rem; padding-bottom: 7rem; }

        [data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid var(--line);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1rem; }
        [data-testid="stSidebar"] .stButton > button {
            min-height: 42px;
            border-radius: 11px;
            text-align: left;
            justify-content: flex-start;
            font-size: 13px;
        }
        .sidebar-brand { padding: 4px 2px 14px; }
        .sidebar-brand-title { color: var(--ink); font-size: 15px; font-weight: 760; }
        .sidebar-section { color:#98A2B3; font-size:11px; font-weight:750; text-transform:uppercase; letter-spacing:.08em; margin:19px 2px 8px; }
        .history-active {
            background:#EEF2FF;
            border:1px solid #D9E0FF;
            border-radius:11px;
            padding:10px 12px;
            margin:4px 0 7px;
            color:#243B8F;
            font-size:13px;
            font-weight:650;
            line-height:1.35;
        }
        .sidebar-note { color:#98A2B3; font-size:11px; line-height:1.45; margin:10px 2px 0; }

        .app-shell {
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 20px;
            padding: 20px 22px;
            box-shadow: 0 8px 30px rgba(16, 24, 40, .05);
            margin-bottom: 22px;
        }
        .brand-row { display:flex; align-items:center; gap:14px; }
        .brand-mark {
            width:44px; height:44px; border-radius:13px; display:flex; align-items:center; justify-content:center;
            background:#EEF2FF; color:var(--accent); font-size:22px; font-weight:800;
        }
        .brand-title { color:var(--ink); font-size:22px; font-weight:750; line-height:1.15; }
        .brand-subtitle { color:var(--muted); font-size:14px; margin-top:4px; }
        .status-pill {
            display:inline-flex; align-items:center; gap:7px; margin-top:13px; padding:6px 10px;
            background:#ECFDF3; color:#027A48; border:1px solid #ABEFC6; border-radius:999px;
            font-size:12px; font-weight:650;
        }
        .status-dot { width:7px; height:7px; border-radius:50%; background:#12B76A; display:inline-block; }
        .welcome-card {
            background:linear-gradient(135deg,#FFFFFF 0%,#F7F9FF 100%);
            border:1px solid var(--line); border-radius:20px; padding:34px 28px; text-align:center; margin:26px 0 18px;
        }
        .welcome-title { font-size:28px; font-weight:760; color:var(--ink); margin-bottom:7px; }
        .welcome-text { color:var(--muted); max-width:620px; margin:0 auto; line-height:1.6; font-size:15px; }
        [data-testid="stChatMessage"] {
            background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:8px 12px;
            box-shadow:0 2px 10px rgba(16,24,40,.025); margin-bottom:10px;
        }
        [data-testid="stChatInput"] { background:rgba(247,249,252,.95); }
        [data-testid="stChatInput"] textarea { border-radius:16px !important; }
        .reference-item { padding:10px 0; border-bottom:1px solid #EEF0F4; }
        .reference-item:last-child { border-bottom:0; }
        .reference-name { color:var(--ink); font-weight:650; font-size:13px; }
        .reference-preview { color:var(--muted); font-size:12px; margin-top:3px; line-height:1.45; }
        .service-error {
            padding:12px 14px; border-radius:12px; background:#FFF4ED; border:1px solid #FFD6AE; color:#B54708; font-size:13px;
        }
        .stButton > button { border-radius:12px; border-color:#DDE2EA; min-height:42px; }
        .stButton > button:hover { border-color:#AAB4C5; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(app_name: str, tagline: str, service_ready: bool) -> None:
    status = (
        '<span class="status-pill"><span class="status-dot"></span>Documentation ready</span>'
        if service_ready
        else '<span class="status-pill" style="background:#FFF4ED;color:#B54708;border-color:#FFD6AE">Service unavailable</span>'
    )
    st.markdown(
        f"""
        <div class="app-shell">
          <div class="brand-row">
            <div class="brand-mark">D</div>
            <div>
              <div class="brand-title">{app_name}</div>
              <div class="brand-subtitle">{tagline}</div>
            </div>
          </div>
          {status}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand(app_name: str) -> None:
    st.markdown(
        f'<div class="sidebar-brand"><div class="sidebar-brand-title">📘 {app_name}</div></div>',
        unsafe_allow_html=True,
    )


def render_active_history_item(title: str) -> None:
    st.markdown(
        f'<div class="history-active">{title}</div>',
        unsafe_allow_html=True,
    )


def render_welcome(title: str, text: str) -> None:
    st.markdown(
        f"""
        <div class="welcome-card">
          <div class="welcome-title">{title}</div>
          <div class="welcome-text">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sources(sources: list[dict]) -> None:
    if not sources:
        return
    with st.expander(f"References ({len(sources)})", expanded=False):
        for source in sources:
            name = Path(source.get("source", "Documentation")).name
            page = source.get("page")
            location = f"{name} · Page {page}" if page else name
            preview = source.get("preview", "").strip()
            st.markdown(
                f'<div class="reference-item"><div class="reference-name">{location}</div>'
                + (f'<div class="reference-preview">{preview}</div>' if preview else "")
                + "</div>",
                unsafe_allow_html=True,
            )
