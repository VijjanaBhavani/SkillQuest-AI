"""SkillQuest AI — Gamified AI Career Readiness Web App for College Students."""

from __future__ import annotations

import html
import importlib
import os
import re
import sys
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

import plotly.graph_objects as go
import streamlit as st


def _sync_hot_reloaded_modules() -> None:
    """Reload local modules if Streamlit hot-reloaded app.py in an older process."""
    mtimes: Dict[str, float] = getattr(sys, "_skillquest_mtimes", {})
    stale_legacy = (
        ("ai_engine" in sys.modules and not hasattr(sys.modules["ai_engine"], "generate_resume_pdf"))
        or ("database" in sys.modules and not hasattr(sys.modules["database"], "sync_quest_skill_to_resume"))
    )
    for mod_name in ("jd_data", "database", "ai_engine"):
        mod = sys.modules.get(mod_name)
        mod_file = getattr(mod, "__file__", None) if mod is not None else None
        if mod is not None and mod_file and os.path.exists(mod_file):
            cur_mtime = os.path.getmtime(mod_file)
            prev_mtime = mtimes.get(mod_name)
            if stale_legacy or (prev_mtime is not None and cur_mtime > prev_mtime):
                importlib.reload(mod)
            mtimes[mod_name] = cur_mtime
    setattr(sys, "_skillquest_mtimes", mtimes)


_sync_hot_reloaded_modules()

from ai_engine import (
    extract_pdf_text,
    evaluate_boss_answer,
    generate_boss_question,
    generate_quest_roadmap,
    generate_resume_pdf,
    get_interview_probability_badge,
    is_gemini_configured,
    parse_resume_with_ai,
    rank_best_fit_roles,
    score_role_readiness,
)
from database import (
    add_deadline,
    add_xp,
    complete_quest,
    create_or_get_user,
    delete_deadline,
    fetch_table_snapshot,
    get_completed_quest_skills,
    get_deadlines,
    get_interview_logs,
    get_latest_resume,
    get_quests,
    get_user,
    init_db,
    log_interview_turn,
    replace_quests_for_user,
    save_resume,
    update_user,
)
from jd_data import (
    ALL_CANONICAL_SKILLS,
    BEYOND_SKILLS_VAULT,
    COMPANY_METADATA,
    DAILY_LOOT_QUESTIONS,
    GENERAL_COMPANY_MODE,
    ROLES,
    SAMPLE_RESUME_TEXT,
    SKILL_CATALOG,
    SPECIFIC_COMPANIES,
    compute_level_info,
)

# ---------------------------------------------------------------------------
# Page Config & Custom Obsidian Dark-Mode Gaming CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="SkillQuest AI — Career Readiness RPG",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

OBSIDIAN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --bg-obsidian: #0B0F19;
    --bg-card: #131A2A;
    --bg-card-hover: #182136;
    --border-subtle: rgba(255, 255, 255, 0.08);
    --indigo: #6366F1;
    --indigo-glow: rgba(99, 102, 241, 0.28);
    --emerald: #10B981;
    --amber: #F59E0B;
    --crimson: #EF4444;
    --text-main: #F8FAFC;
    --text-muted: #94A3B8;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text-main);
}

.stApp, [data-testid="stAppViewContainer"] {
    background-color: #0B0F19 !important;
    color: #F8FAFC !important;
}

[data-testid="stHeader"] {
    background-color: rgba(11, 15, 25, 0.88) !important;
    backdrop-filter: blur(8px);
}

[data-testid="stSidebar"] {
    background-color: #080C15 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #F8FAFC;
}

[data-testid="stSidebar"] .sq-muted {
    color: #94A3B8 !important;
}

/* Sidebar Alerts (fixes light-mode white box under logo) */
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlertContainer"],
[data-testid="stSidebar"] [role="alert"] {
    background-color: #131A2A !important;
    border: 1px solid rgba(99, 102, 241, 0.45) !important;
    border-radius: 12px !important;
    color: #E5E7EB !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlertContainer"] p,
[data-testid="stSidebar"] [role="alert"] p {
    color: #E5E7EB !important;
}

/* Clean Sidebar Navigation Pills */
div[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background-color: #131A2A;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 6px;
    transition: all 0.18s ease;
    width: 100%;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label p,
div[data-testid="stSidebar"] div[role="radiogroup"] > label span {
    color: #F8FAFC !important;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    border-color: #6366F1;
    background-color: #182136;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background-color: rgba(99, 102, 241, 0.22) !important;
    border-color: #6366F1 !important;
}

/* Primary & Secondary Buttons */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    transition: all 0.2s ease !important;
}

.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35) !important;
}

.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 22px rgba(99, 102, 241, 0.5) !important;
}

.stButton > button[kind="secondary"],
.stButton > button:not([kind="primary"]),
.stDownloadButton > button:not([kind="primary"]),
.stFormSubmitButton > button:not([kind="primary"]) {
    background-color: #131A2A !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important;
}

.stButton > button[kind="secondary"]:hover,
.stButton > button:not([kind="primary"]):hover,
.stDownloadButton > button:not([kind="primary"]):hover {
    border-color: #6366F1 !important;
    background-color: #182136 !important;
    color: #FFFFFF !important;
}

.stButton > button:disabled {
    background-color: #131A2A !important;
    color: #94A3B8 !important;
    opacity: 0.75 !important;
}

/* Forms & All Widget Labels */
[data-testid="stForm"] {
    background-color: rgba(19, 26, 42, 0.55) !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 14px !important;
}

label,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] span,
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stMultiSelect label,
.stDateInput label,
.stRadio label,
.stCheckbox label,
.stCheckbox label p,
[data-testid="stCheckbox"] label span,
[data-testid="stCheckbox"] label p,
.stRadio div[role="radiogroup"] label p,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] label span,
.stFileUploader label,
.stSelectSlider label {
    color: #E5E7EB !important;
}

/* Inputs, Selectboxes, Textareas, Date Inputs */
[data-baseweb="input"],
[data-baseweb="input"] > div,
[data-baseweb="select"] > div,
[data-baseweb="textarea"],
[data-baseweb="textarea"] > div,
.stTextInput input,
.stTextArea textarea,
.stDateInput input {
    background-color: #111827 !important;
    color: #F8FAFC !important;
    border-color: rgba(148, 163, 184, 0.30) !important;
    border-radius: 10px !important;
}

[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"] input,
[data-baseweb="select"] span,
[data-baseweb="select"] div[value] {
    color: #F8FAFC !important;
    -webkit-text-fill-color: #F8FAFC !important;
    caret-color: #F8FAFC !important;
}

[data-baseweb="input"] > div:focus-within,
[data-baseweb="select"] > div:focus-within,
[data-baseweb="textarea"] > div:focus-within {
    border-color: #6366F1 !important;
    box-shadow: 0 0 0 1px rgba(99, 102, 241, 0.45) !important;
}

input::placeholder,
textarea::placeholder,
.stTextInput input::placeholder,
.stTextArea textarea::placeholder,
[data-baseweb="select"] input::placeholder {
    color: #9CA3AF !important;
    -webkit-text-fill-color: #9CA3AF !important;
    opacity: 1 !important;
}

[data-baseweb="select"] svg,
[data-baseweb="input"] svg {
    color: #CBD5E1 !important;
    fill: #CBD5E1 !important;
}

/* Dropdown Popover Menus & Date Calendar */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"],
[data-baseweb="calendar"],
[data-baseweb="calendar"] div {
    background-color: #111827 !important;
    color: #F8FAFC !important;
    border-color: rgba(255, 255, 255, 0.14) !important;
}

[role="option"],
[data-baseweb="menu"] li {
    background-color: #111827 !important;
    color: #E5E7EB !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"],
[data-baseweb="menu"] li:hover {
    background-color: #1E293B !important;
    color: #FFFFFF !important;
}

[data-baseweb="tag"] {
    background-color: rgba(99, 102, 241, 0.25) !important;
    border: 1px solid rgba(99, 102, 241, 0.45) !important;
    color: #E0E7FF !important;
}

/* File Uploader Dropzone */
[data-testid="stFileUploaderDropzone"] {
    background-color: #111827 !important;
    border: 1px dashed rgba(99, 102, 241, 0.48) !important;
    border-radius: 12px !important;
    color: #E5E7EB !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #E5E7EB !important;
}

[data-testid="stFileUploaderDropzone"] small {
    color: #9CA3AF !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background-color: #131A2A !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.35) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: transparent;
}
.stTabs [data-baseweb="tab"] {
    background-color: #131A2A;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    color: #CBD5E1 !important;
    padding: 8px 16px;
}
.stTabs [data-baseweb="tab"]:hover {
    background-color: #182136;
    color: #FFFFFF !important;
}
.stTabs [aria-selected="true"] {
    background-color: rgba(99, 102, 241, 0.22) !important;
    border-color: #6366F1 !important;
    color: #FFFFFF !important;
}

/* Expanders, Alerts, Captions, Markdown & Metrics */
[data-testid="stExpander"] {
    background-color: #131A2A !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg,
[data-testid="stExpanderDetails"] p,
[data-testid="stExpanderDetails"] li {
    color: #E5E7EB !important;
    fill: #E5E7EB !important;
}

[data-testid="stAlert"],
[data-testid="stAlertContainer"],
[role="alert"] {
    background-color: #131A2A !important;
    color: #F1F5F9 !important;
    border-radius: 12px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlertContainer"] p,
[role="alert"] p {
    color: #F1F5F9 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
.stCaption,
.stSelectSlider [data-testid="stTickBar"] div {
    color: #9CA3AF !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
h1, h2, h3, h4, h5, h6 {
    color: #F8FAFC;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #9CA3AF !important;
}

[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
}

/* Custom Gaming Cards */
.sq-card {
    background-color: #131A2A;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 14px;
}

.sq-hero-card {
    background: linear-gradient(145deg, #131A2A 0%, #171F36 100%);
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
}

.sq-hud {
    background: linear-gradient(90deg, #131A2A 0%, #161E33 60%, #131A2A 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 14px;
    padding: 14px 20px;
    margin-bottom: 18px;
}

.sq-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.sq-mono {
    font-family: 'JetBrains Mono', monospace;
}

.sq-bar-track {
    width: 100%;
    height: 10px;
    background-color: rgba(255, 255, 255, 0.07);
    border-radius: 999px;
    overflow: hidden;
    margin-top: 6px;
}

.sq-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.4s ease;
}

.sq-fog-locked {
    background: repeating-linear-gradient(
        -45deg,
        rgba(19, 26, 42, 0.95),
        rgba(19, 26, 42, 0.95) 12px,
        rgba(30, 41, 59, 0.65) 12px,
        rgba(30, 41, 59, 0.65) 24px
    );
    border: 1px dashed rgba(245, 158, 11, 0.45);
    border-radius: 12px;
    padding: 16px 18px;
}

.sq-fog-unlocked {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.14) 0%, rgba(19, 26, 42, 0.95) 100%);
    border: 1px solid rgba(16, 185, 129, 0.45);
    border-radius: 12px;
    padding: 16px 18px;
}

.sq-boss-card {
    background: linear-gradient(145deg, #1A1320 0%, #131A2A 100%);
    border: 1px solid rgba(239, 68, 68, 0.32);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 16px;
}

.sq-muted {
    color: #94A3B8;
    font-size: 13px;
}

/* Professional Celebration Animations (No Balloons) */
@keyframes sqSlideIn {
    0% { opacity: 0; transform: translateY(-8px) scale(0.98); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes sqBossShift {
    0% { background-position: 0% 50%; }
    100% { background-position: 100% 50%; }
}

.sq-celebrate-quest {
    animation: sqSlideIn 0.35s ease-out forwards;
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.16) 0%, rgba(19, 26, 42, 0.96) 100%);
    border: 1px solid rgba(16, 185, 129, 0.55);
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 12px;
}

.sq-celebrate-100 {
    animation: sqSlideIn 0.4s ease-out forwards;
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.20) 0%, rgba(16, 185, 129, 0.14) 55%, rgba(19, 26, 42, 0.98) 100%);
    border: 1px solid rgba(245, 158, 11, 0.72);
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 6px 24px rgba(245, 158, 11, 0.16);
}

.sq-celebrate-boss {
    animation: sqSlideIn 0.35s ease-out forwards, sqBossShift 1.6s ease forwards;
    background: linear-gradient(90deg, #7F1D1D 0%, #B45309 55%, #D97706 100%);
    background-size: 180% 180%;
    border: 1px solid rgba(251, 191, 36, 0.75);
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 6px 24px rgba(239, 68, 68, 0.25);
}

.sq-quest-card {
    background-color: #131A2A;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 10px;
    min-height: 110px;
    word-wrap: break-word;
    overflow-wrap: anywhere;
    white-space: normal;
}

div[data-testid="stMetric"] {
    background-color: #131A2A;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 12px 16px;
}
</style>
"""

st.markdown(OBSIDIAN_CSS, unsafe_allow_html=True)

NAV_PAGES = [
    "Command Center",
    "Resume & Role Match",
    "Quest Map",
    "Boss Arena",
    "Deadlines & Vault",
]

NAV_LABELS = {
    "Command Center": "🎯  Command Center",
    "Resume & Role Match": "📄  Resume & Role Match",
    "Quest Map": "🗺️  Quest Map",
    "Boss Arena": "⚔️  Boss Arena",
    "Deadlines & Vault": "⏳  Deadlines & Vault",
}

COLLEGE_YEARS = [
    "1st Year",
    "2nd Year",
    "3rd Year",
    "4th Year",
    "Final Year / Graduating",
]

PREP_TIMES = ["3 Months", "6 Months", "1 Year", "2 Years"]


# ---------------------------------------------------------------------------
# State Synchronization & Business Helpers
# ---------------------------------------------------------------------------


def _trigger_celebration(
    title: str,
    subtitle: str = "",
    kind: str = "quest",
    confetti: bool = True,
) -> None:
    """Queue a professional celebration banner + subtle gold confetti across st.rerun()."""
    st.session_state["pending_celebration"] = {
        "title": title,
        "subtitle": subtitle,
        "kind": kind,
        "confetti": confetti,
    }


def _render_gold_confetti_canvas() -> None:
    """Render a subtle 2-second gold canvas-confetti burst with zero external CDNs."""
    st.iframe(
        """
        <html><body style="margin:0; padding:0; background:transparent; overflow:hidden;">
        <canvas id="sq-confetti" style="width:100%; height:44px; display:block; background:transparent;"></canvas>
        <script>
        (function() {
            const canvas = document.getElementById("sq-confetti");
            if (!canvas) return;
            const ctx = canvas.getContext("2d");
            const dpr = window.devicePixelRatio || 1;
            canvas.width = canvas.offsetWidth * dpr;
            canvas.height = 44 * dpr;
            ctx.scale(dpr, dpr);

            const colors = ["#F59E0B", "#FDE68A", "#FBBF24", "#10B981", "#818CF8"];
            const W = canvas.offsetWidth;
            const particles = Array.from({ length: 42 }, () => ({
                x: Math.random() * W,
                y: Math.random() * 14,
                vx: (Math.random() - 0.5) * 2.4,
                vy: 0.7 + Math.random() * 1.4,
                size: 2.5 + Math.random() * 3.5,
                color: colors[Math.floor(Math.random() * colors.length)],
                rot: Math.random() * Math.PI,
                vrot: (Math.random() - 0.5) * 0.15,
            }));

            const start = performance.now();
            function frame(now) {
                const elapsed = now - start;
                const alpha = Math.max(0, 1 - elapsed / 2000);
                ctx.clearRect(0, 0, W, 44);
                if (alpha <= 0) return;
                ctx.globalAlpha = alpha;
                for (const p of particles) {
                    p.x += p.vx;
                    p.y += p.vy;
                    p.rot += p.vrot;
                    ctx.save();
                    ctx.translate(p.x, p.y);
                    ctx.rotate(p.rot);
                    ctx.fillStyle = p.color;
                    ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
                    ctx.restore();
                }
                requestAnimationFrame(frame);
            }
            requestAnimationFrame(frame);
        })();
        </script>
        </body></html>
        """,
        height=48,
    )


def _flush_notifications() -> None:
    """Display queued professional celebration banners, subtle gold confetti, and toasts."""
    cel = st.session_state.pop("pending_celebration", None)
    if cel:
        kind = cel.get("kind", "quest")
        title = html.escape(cel.get("title", ""))
        subtitle = html.escape(cel.get("subtitle", ""))

        if kind == "boss_defeat":
            st.markdown(
                f"""
                <div class="sq-celebrate-boss">
                    <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                        <div>
                            <div style="font-size:18px; font-weight:800; color:#FFFFFF;">⚔️ {title}</div>
                            <div style="font-size:13.5px; color:#FEF3C7; margin-top:3px;">{subtitle}</div>
                        </div>
                        <span class="sq-badge" style="background:rgba(0,0,0,0.28); color:#FDE68A; border:1px solid rgba(253,230,138,0.5);">
                            VICTORY UNLOCKED
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif kind == "100_percent":
            st.markdown(
                f"""
                <div class="sq-celebrate-100">
                    <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                        <div>
                            <div style="font-size:18px; font-weight:800; color:#FDE68A;">🏆 {title}</div>
                            <div style="font-size:13.5px; color:#E2E8F0; margin-top:3px;">{subtitle}</div>
                        </div>
                        <span class="sq-badge" style="background:rgba(245,158,11,0.28); color:#FDE68A; border:1px solid #F59E0B;">
                            🛡️ INTERVIEW-READY BADGE UNLOCKED
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="sq-celebrate-quest">
                    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                        <span style="display:inline-flex; align-items:center; justify-content:center; width:24px; height:24px; border-radius:999px; background:#10B981; color:#0B0F19; font-weight:800;">✓</span>
                        <div>
                            <div style="font-size:15.5px; font-weight:800; color:#34D399;">{title}</div>
                            {f'<div style="font-size:13px; color:#CBD5E1; margin-top:2px;">{subtitle}</div>' if subtitle else ''}
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if cel.get("confetti", True):
            _render_gold_confetti_canvas()

    toast_msg = st.session_state.pop("pending_toast", None)
    if toast_msg:
        st.toast(toast_msg, icon="✅")


def _on_quest_checkbox_change(quest_id: int, user_id: int, xp_reward: int) -> None:
    """Complete a quest cleanly via checkbox callback, auto-sync resume, and queue celebration."""
    if st.session_state.get(f"cc_quest_{quest_id}"):
        prev_user = get_user(user_id)
        prev_lvl = compute_level_info(int(prev_user["xp"]))["level_name"] if prev_user else "Noob"
        quest = complete_quest(quest_id, user_id)
        bundle = recalculate_and_sync_user(user_id)
        new_lvl = compute_level_info(int(bundle["user"]["xp"]))["level_name"]
        readiness_now = float(bundle["user"]["readiness_score"])
        skill_name = quest["skill_name"] if quest else "Skill"

        if readiness_now >= 100.0:
            _trigger_celebration(
                "100% COMPLETE! You're Interview Ready!",
                f"{skill_name} added to your Resume (+{xp_reward} XP). Final Resume ready for PDF export!",
                kind="100_percent",
                confetti=True,
            )
        else:
            lvl_note = f" — Level Up to {new_lvl}!" if new_lvl != prev_lvl else ""
            _trigger_celebration(
                f"Quest Completed! +{xp_reward} XP{lvl_note}",
                f"'{skill_name}' automatically synced to your Resume in SQLite (Readiness: {readiness_now:.0f}%).",
                kind="quest",
                confetti=True,
            )


def recalculate_and_sync_user(user_id: int) -> Dict[str, Any]:
    """Recompute readiness score from latest resume + completed quests + boss defeats."""
    user = get_user(user_id)
    if not user:
        raise ValueError("User not found")

    prev_readiness = float(user["readiness_score"])
    resume = get_latest_resume(user_id)
    skill_levels = resume["skill_levels"] if resume else {}
    completed_skills = get_completed_quest_skills(user_id)

    analysis = score_role_readiness(
        skill_levels=skill_levels,
        role=user["target_role"],
        company=user["target_company"],
        completed_quest_skills=completed_skills,
        boss_defeats=int(user["boss_defeats"]),
    )
    new_score = float(analysis["readiness_score"])
    updated = update_user(user_id, readiness_score=new_score) or user

    if prev_readiness < 100.0 <= new_score and not st.session_state.get("pending_celebration"):
        _trigger_celebration(
            "100% COMPLETE! You're Interview Ready!",
            "All role readiness milestones achieved. Badge unlocked & Final Resume ready!",
            kind="100_percent",
            confetti=True,
        )
    elif prev_readiness < 80.0 <= new_score and not st.session_state.get("pending_celebration"):
        _trigger_celebration(
            "Apply Gate Unlocked! Readiness reached 80%+",
            "Direct job application portals are now unlocked in Command Center.",
            kind="quest",
            confetti=True,
        )

    return {"user": updated, "analysis": analysis, "resume": resume}


def ensure_quests_synced(user: Dict[str, Any], analysis: Dict[str, Any], resume: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Ensure active role/company/prep_time quests exist in SQLite."""
    existing = get_quests(
        user["id"],
        role=user["target_role"],
        company=user["target_company"],
    )
    expected_mode = "Survival Sprint Mode" if user["prep_time"] in {"3 Months", "6 Months"} else "Legend Mastery Mode"
    if existing and existing[0]["prep_mode"] == expected_mode:
        return existing

    skill_levels = resume["skill_levels"] if resume else {}
    completed_skills = get_completed_quest_skills(user["id"])
    prep_mode, items = generate_quest_roadmap(
        skill_levels=skill_levels,
        role=user["target_role"],
        company=user["target_company"],
        prep_time=user["prep_time"],
        completed_quest_skills=completed_skills,
    )
    return replace_quests_for_user(
        user_id=user["id"],
        role=user["target_role"],
        company=user["target_company"],
        prep_mode=prep_mode,
        quest_items=items,
        preserve_completed=True,
    )


def apply_demo_login() -> None:
    """Log in 1-click Demo Student with pre-filled sample resume & active quests."""
    user = create_or_get_user(
        name="Aarav Sharma",
        college_year="3rd Year",
        prep_time="6 Months",
        target_role=ROLES[0],
        target_company=GENERAL_COMPANY_MODE,
        is_demo=True,
    )
    if not get_latest_resume(user["id"]):
        parsed = parse_resume_with_ai(SAMPLE_RESUME_TEXT)
        save_resume(
            user_id=user["id"],
            source_type="sample",
            skills=parsed["skills"],
            skill_levels=parsed["skill_levels"],
            full_name=parsed["full_name"] or "Aarav Sharma",
            email=parsed["email"] or "aarav.sharma@college.edu",
            phone=parsed["phone"] or "9876543210",
            github_url=parsed["github_url"] or "https://github.com/aarav-sharma-dev",
            linkedin_url=parsed["linkedin_url"] or "https://www.linkedin.com/in/aarav-sharma-dev",
            education_summary=parsed["education_summary"],
            projects_summary=parsed["projects_summary"],
            raw_text=SAMPLE_RESUME_TEXT,
            ai_mode=parsed["ai_mode"],
        )

    bundle = recalculate_and_sync_user(user["id"])
    ensure_quests_synced(bundle["user"], bundle["analysis"], bundle["resume"])
    st.session_state["user_id"] = user["id"]
    st.session_state["nav_page"] = "Command Center"
    st.query_params["uid"] = str(user["id"])


def validate_resume_form(
    full_name: str,
    phone: str,
    email: str,
    github_url: str,
    linkedin_url: str,
    skills: List[str],
    projects_summary: str,
    education_summary: str,
) -> List[str]:
    """Strict field-by-field validation for Guided Resume Builder Form."""
    errors: List[str] = []
    clean_name = full_name.strip()
    if not clean_name:
        errors.append("Full Name is required.")
    elif any(ch.isdigit() for ch in clean_name):
        errors.append("Full Name must not contain numbers.")
    elif not re.fullmatch(r"[A-Za-z .'-]{2,80}", clean_name):
        errors.append("Full Name must contain valid alphabetic characters only.")

    clean_phone = phone.strip()
    if not re.fullmatch(r"\d{10}", clean_phone):
        errors.append("Phone must be an exact 10-digit number (digits only, e.g., 9876543210).")

    clean_email = email.strip()
    if not re.fullmatch(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", clean_email):
        errors.append("Email must be a valid email address (e.g., student@college.edu).")

    clean_gh = github_url.strip()
    if not clean_gh.startswith("https://github.com/") or len(clean_gh) <= len("https://github.com/"):
        errors.append("GitHub URL must start with https://github.com/ followed by your handle.")

    clean_li = linkedin_url.strip()
    if not (
        (clean_li.startswith("https://www.linkedin.com/") and len(clean_li) > len("https://www.linkedin.com/"))
        or (clean_li.startswith("https://linkedin.com/") and len(clean_li) > len("https://linkedin.com/"))
    ):
        errors.append("LinkedIn URL must start with https://www.linkedin.com/ or https://linkedin.com/.")

    if not skills or len(skills) < 1:
        errors.append("Select or add at least 1 technical skill.")

    if not education_summary.strip():
        errors.append("Education summary is required (e.g., B.Tech CSE, 3rd Year).")

    if not projects_summary.strip():
        errors.append("Projects summary is required (describe at least 1 project).")

    return errors


# ---------------------------------------------------------------------------
# UI Rendering Components
# ---------------------------------------------------------------------------


def render_login_screen() -> None:
    """Step 0: Quick Demo Login & Custom Student Onboarding."""
    st.markdown(
        """
        <div style="text-align:center; padding: 20px 0 10px 0;">
            <span class="sq-badge" style="background:rgba(99,102,241,0.2); color:#A5B4FC; border:1px solid rgba(99,102,241,0.45);">
                ⚔️ GAMIFIED AI CAREER READINESS ENGINE
            </span>
            <h1 style="font-size: 44px; font-weight: 800; margin: 12px 0 6px 0; letter-spacing: -0.02em;">
                SkillQuest <span style="color:#6366F1;">AI</span>
            </h1>
            <p style="color:#94A3B8; font-size: 16px; max-width: 680px; margin: 0 auto 20px auto;">
                Turn placement prep into an RPG questline. Measure real JD-weighted readiness across 50+ industry JDs,
                unlock Fog-of-War apply gates, clear time-aware quests, and defeat AI Company Bosses.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns([1.05, 1.15], gap="large")

    with c_left:
        st.markdown(
            """
            <div class="sq-hero-card">
                <div style="font-size:13px; color:#A5B4FC; font-weight:700; letter-spacing:0.06em;">INSTANT HACKATHON DEMO</div>
                <h3 style="margin:6px 0 10px 0;">1-Click Demo Student Login</h3>
                <p style="color:#94A3B8; font-size:14px; line-height:1.55;">
                    Jump straight in as <b>Aarav Sharma (3rd Year CSE • 6 Months Prep)</b> with a pre-loaded
                    technical resume, active SQLite quests, deadlines, and live JD scoring.
                </p>
                <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:12px;">
                    <span class="sq-badge" style="background:rgba(16,185,129,0.16); color:#34D399;">Pre-Loaded Resume</span>
                    <span class="sq-badge" style="background:rgba(245,158,11,0.16); color:#FBBF24;">4-Day Streak 🔥</span>
                    <span class="sq-badge" style="background:rgba(99,102,241,0.18); color:#A5B4FC;">SQLite Persisted</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Demo Student Login (Instant Start)", type="primary", width="stretch"):
            apply_demo_login()
            st.toast("Welcome back, Aarav! Questline loaded.", icon="⚔️")
            st.rerun()

        ai_status = "Gemini 2.5 Flash Live 🟢" if is_gemini_configured() else "Smart Deterministic Fallback Mode 🟡"
        st.caption(f"AI Engine Status: {ai_status} — zero-crash offline & online execution.")

    with c_right:
        st.markdown(
            """
            <div class="sq-card" style="margin-bottom:8px;">
                <div style="font-size:13px; color:#34D399; font-weight:700; letter-spacing:0.06em;">CUSTOM HERO PROFILE</div>
                <h3 style="margin:4px 0 0 0;">Create Your Student Profile</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("custom_login_form", clear_on_submit=False):
            name = st.text_input("Student Name", placeholder="e.g., Priya Nair")
            col_a, col_b = st.columns(2)
            with col_a:
                college_year = st.selectbox("College Year", COLLEGE_YEARS, index=2)
            with col_b:
                prep_time = st.selectbox("Available Preparation Time", PREP_TIMES, index=1)
            col_c, col_d = st.columns(2)
            with col_c:
                target_role = st.selectbox("Initial Target Role", ROLES, index=0)
            with col_d:
                target_company = st.selectbox(
                    "Target Company Mode",
                    [GENERAL_COMPANY_MODE, *SPECIFIC_COMPANIES],
                    index=0,
                )
            submitted = st.form_submit_button("Begin My Questline ⚔️", type="primary", width="stretch")
            if submitted:
                clean_name = name.strip()
                if not clean_name or any(ch.isdigit() for ch in clean_name):
                    st.error("Please enter a valid student name without numbers.")
                else:
                    user = create_or_get_user(
                        name=clean_name,
                        college_year=college_year,
                        prep_time=prep_time,
                        target_role=target_role,
                        target_company=target_company,
                        is_demo=False,
                    )
                    bundle = recalculate_and_sync_user(user["id"])
                    ensure_quests_synced(bundle["user"], bundle["analysis"], bundle["resume"])
                    st.session_state["user_id"] = user["id"]
                    st.session_state["nav_page"] = "Command Center"
                    st.query_params["uid"] = str(user["id"])
                    st.toast(f"Profile ready for {clean_name}!", icon="🛡️")
                    st.rerun()


def render_top_header(user: Dict[str, Any]) -> None:
    """Persistent Top Header Bar across all 5 pages after login."""
    lvl = compute_level_info(int(user["xp"]))
    readiness = float(user["readiness_score"])
    prob_text, prob_color = get_interview_probability_badge(readiness)
    readiness_color = "#10B981" if readiness >= 80 else ("#F59E0B" if readiness >= 50 else "#6366F1")

    safe_name = html.escape(user["name"])
    safe_role = html.escape(user["target_role"])
    safe_comp = html.escape(user["target_company"])

    st.markdown(
        f"""
        <div class="sq-hud">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px;">
                <div>
                    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                        <span style="font-size:20px; font-weight:800; color:#F8FAFC;">{safe_name}</span>
                        <span class="sq-badge" style="background:rgba(245,158,11,0.18); color:#FBBF24; border:1px solid rgba(245,158,11,0.4);">
                            🏆 Lv.{lvl['level_index']} {lvl['level_name']}
                        </span>
                        <span class="sq-badge" style="background:rgba(99,102,241,0.18); color:#A5B4FC;">
                            {safe_role} • {safe_comp}
                        </span>
                    </div>
                    <div class="sq-muted" style="margin-top:4px;">
                        Next Rank: <b>{lvl['next_level']}</b> ({lvl['xp_to_next']} XP needed) • Prep Horizon: <b>{html.escape(user['prep_time'])}</b>
                    </div>
                </div>
                <div style="display:flex; align-items:center; gap:20px; flex-wrap:wrap;">
                    <div style="text-align:center;">
                        <div class="sq-muted">TOTAL XP</div>
                        <div class="sq-mono" style="font-size:20px; font-weight:800; color:#10B981;">{int(user['xp']):,} XP</div>
                    </div>
                    <div style="text-align:center;">
                        <div class="sq-muted">STREAK</div>
                        <div class="sq-mono" style="font-size:20px; font-weight:800; color:#F59E0B;">{int(user['streak'])} 🔥</div>
                    </div>
                    <div style="min-width:255px;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span class="sq-muted">COMPANY READINESS</span>
                            <span class="sq-mono" style="font-weight:800; color:{readiness_color};">{readiness:.1f}%</span>
                        </div>
                        <div class="sq-bar-track">
                            <div class="sq-bar-fill" style="width:{min(100, max(0, readiness))}%; background:{readiness_color};"></div>
                        </div>
                        <div style="margin-top:5px; font-size:11.5px; font-weight:700; color:{prob_color};">
                            📈 {html.escape(prob_text)}
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page 1: Command Center
# ---------------------------------------------------------------------------


def render_command_center(
    user: Dict[str, Any],
    analysis: Dict[str, Any],
    quests: List[Dict[str, Any]],
) -> None:
    readiness = float(user["readiness_score"])
    company_meta = COMPANY_METADATA.get(user["target_company"], COMPANY_METADATA[GENERAL_COMPANY_MODE])

    col_hero, col_loot = st.columns([1.35, 1.0], gap="large")

    with col_hero:
        status_label = "UNLOCKED ✅" if readiness >= 80.0 else "FOG OF WAR LOCKED 🔒"
        status_color = "#10B981" if readiness >= 80.0 else "#F59E0B"
        st.markdown(
            f"""
            <div class="sq-hero-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
                    <div>
                        <div style="font-size:12px; font-weight:700; color:#A5B4FC; letter-spacing:0.06em;">READINESS HERO COMMAND</div>
                        <h2 style="margin:4px 0 4px 0;">{html.escape(user['target_role'])}</h2>
                        <div class="sq-muted">Target: <b style="color:#E2E8F0;">{html.escape(user['target_company'])}</b></div>
                    </div>
                    <div style="text-align:right;">
                        <div class="sq-mono" style="font-size:38px; font-weight:800; color:{status_color}; line-height:1;">
                            {readiness:.0f}%
                        </div>
                        <div class="sq-badge" style="margin-top:6px; background:rgba(255,255,255,0.06); color:{status_color};">
                            {status_label}
                        </div>
                    </div>
                </div>
                <div class="sq-bar-track" style="height:12px; margin:14px 0;">
                    <div class="sq-bar-fill" style="width:{min(100, max(0, readiness))}%; background:linear-gradient(90deg, #6366F1, #10B981);"></div>
                </div>
                <p style="color:#94A3B8; font-size:13px; margin-bottom:0;">
                    {html.escape(company_meta['focus'])}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Fog of War Apply Gate
        if readiness >= 80.0:
            links_html = " &nbsp;•&nbsp; ".join(
                f'<a href="{html.escape(url)}" target="_blank" style="color:#34D399; font-weight:700; text-decoration:none;">🔗 {html.escape(label)} ↗</a>'
                for label, url in company_meta["portal_links"]
            )
            st.markdown(
                f"""
                <div class="sq-fog-unlocked">
                    <div style="font-weight:800; color:#10B981; font-size:15px;">
                        🔓 Apply Gate Unlocked! You hit {readiness:.1f}% Readiness (Target ≥ 80%)
                    </div>
                    <div style="color:#CBD5E1; font-size:13px; margin:6px 0 10px 0;">
                        Your skill profile clears the high-confidence threshold for <b>{html.escape(user['target_company'])}</b>. Apply directly:
                    </div>
                    <div>{links_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("✨ Confirm Ready Status", width="stretch"):
                _trigger_celebration(
                    "Interview Ready Status Verified!",
                    f"You've cleared the 80% threshold ({readiness:.1f}%) for {user['target_company']}. Use direct portal links above.",
                    kind="quest",
                    confetti=True,
                )
                st.rerun()
        else:
            needed = round(80.0 - readiness, 1)
            st.markdown(
                f"""
                <div class="sq-fog-locked">
                    <div style="font-weight:800; color:#FBBF24; font-size:15px;">
                        🌫️ Fog of War: Apply Gate Locked ({needed:.1f}% needed to unlock at 80%)
                    </div>
                    <div style="color:#CBD5E1; font-size:13px; margin-top:6px;">
                        Direct company application portals unlock at <b>80% Readiness</b> so you don't burn cooldowns early.
                        Complete high-weightage missions in <b>Quest Map</b> or defeat the <b>Boss Arena</b> (+5% readiness per victory)!
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_loot:
        # Daily Mystery Loot Box
        today_str = date.today().isoformat()
        already_claimed = user.get("last_loot_date") == today_str
        role_matches = [q for q in DAILY_LOOT_QUESTIONS if q["role"] == user["target_role"] or q["company"] == user["target_company"]]
        loot_q = role_matches[0] if role_matches else DAILY_LOOT_QUESTIONS[0]

        st.markdown(
            f"""
            <div class="sq-card" style="border-color:rgba(245,158,11,0.35);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:12px; font-weight:700; color:#FBBF24; letter-spacing:0.06em;">🎁 DAILY MYSTERY LOOT BOX</span>
                    <span class="sq-badge" style="background:rgba(16,185,129,0.18); color:#34D399;">+{loot_q['xp']} Bonus XP</span>
                </div>
                <h4 style="margin:6px 0 4px 0;">{html.escape(loot_q['title'])}</h4>
                <div class="sq-muted">{html.escape(loot_q['company'])} • Real OA / Interview Debugging Challenge</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if already_claimed:
            st.success("Today's Mystery Loot Box claimed! (+50 XP earned). Come back tomorrow to extend your streak 🔥.")
            with st.expander("Review Today's Challenge & Explanation"):
                st.write(loot_q["prompt"])
                st.info(f"**Answer:** {loot_q['options'][loot_q['correct_index']]}\n\n{loot_q['explanation']}")
        else:
            if not st.session_state.get("loot_opened", False):
                if st.button("🎁 Open Daily Mystery Loot Box (+50 XP)", type="primary", width="stretch"):
                    st.session_state["loot_opened"] = True
                    st.rerun()
            else:
                st.write(loot_q["prompt"])
                choice = st.radio(
                    "Pick the right engineering answer:",
                    loot_q["options"],
                    key="loot_choice",
                    label_visibility="collapsed",
                )
                if st.button("Claim Loot Reward ⚡", type="primary", width="stretch"):
                    chosen_idx = loot_q["options"].index(choice)
                    if chosen_idx == loot_q["correct_index"]:
                        add_xp(user["id"], int(loot_q["xp"]))
                        update_user(user["id"], last_loot_date=today_str, streak=int(user["streak"]) + 1)
                        _trigger_celebration(
                            f"Loot Claimed! +{loot_q['xp']} Bonus XP",
                            "Daily challenge solved — streak extended!",
                            kind="quest",
                            confetti=True,
                        )
                        st.session_state["loot_opened"] = False
                        st.rerun()
                    else:
                        st.warning(f"Not quite! Hint: {loot_q['explanation']}")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    col_quests, col_pomo = st.columns([1.35, 1.0], gap="large")

    with col_quests:
        st.subheader("⚡ Today's Top 3 Active Quests")
        pending_quests = [q for q in quests if q["status"] == "pending"][:3]
        if not pending_quests:
            st.success("All active quests for this role & company are completed! Head to Boss Arena or switch target company.")
        else:
            for q in pending_quests:
                st.markdown(
                    f"""
                    <div class="sq-quest-card">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
                            <div style="font-weight:700; font-size:15px; color:#F8FAFC; line-height:1.4; flex:1 1 220px;">
                                {html.escape(q['quest_title'])}
                            </div>
                            <div style="display:flex; gap:6px; flex-wrap:wrap;">
                                <span class="sq-badge" style="background:rgba(245,158,11,0.18); color:#FBBF24;">
                                    JD Weight: {q['jd_weight']}%
                                </span>
                                <span class="sq-badge" style="background:rgba(16,185,129,0.18); color:#34D399;">
                                    +{q['xp_reward']} XP
                                </span>
                            </div>
                        </div>
                        <div style="color:#CBD5E1; font-size:13.5px; line-height:1.55; margin-top:8px; word-break:break-word;">
                            {html.escape(q['quest_description'])}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.checkbox(
                    f"Mark Complete & Auto-Sync '{q['skill_name']}' (+{q['xp_reward']} XP)",
                    key=f"cc_quest_{q['id']}",
                    on_change=_on_quest_checkbox_change,
                    args=(q["id"], user["id"], int(q["xp_reward"])),
                )

    with col_pomo:
        st.subheader("⏱️ Built-in 25-Min Focus Timer")
        pomo_status = st.session_state.get("pomo_status", "idle")
        pomo_count = int(user.get("pomodoro_count", 0))
        total_secs = 25 * 60

        st.markdown(
            f"""
            <div class="sq-card" style="margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <span class="sq-muted">DEEP WORK POMODORO</span>
                    <span class="sq-badge" style="background:rgba(99,102,241,0.2); color:#A5B4FC;">Sprints Completed: {pomo_count}</span>
                </div>
                <div style="font-size:13px; color:#CBD5E1; margin-top:8px; line-height:1.5;">
                    Lock in 25 minutes of distraction-free DSA, coding, or mock prep to earn <b>+30 XP</b>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if pomo_status == "running":
            base_rem = int(st.session_state.get("pomo_base_remaining", total_secs - 1))
            started_ts = float(st.session_state.get("pomo_started_at", datetime.now().timestamp()))
            elapsed = int(max(0, datetime.now().timestamp() - started_ts))
            remaining = max(0, min(base_rem, base_rem - elapsed))
            if remaining == total_secs:
                remaining = total_secs - 1
            mins, secs = divmod(remaining, 60)
            elapsed_pct = min(100, max(1, int(((total_secs - remaining) / total_secs) * 100)))

            st.iframe(
                f"""
                <html><body style="margin:0; padding:0; background:transparent;">
                <div style="background:#131A2A; border:1px solid rgba(99,102,241,0.55); border-radius:12px;
                            padding:16px; font-family:'Inter',sans-serif; color:#F8FAFC;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span id="pomo-status-lbl" style="font-size:13px; color:#34D399; font-weight:700;">
                            ▶ Timer Running: {mins:02d}:{secs:02d} left
                        </span>
                        <span id="pomo-pct" style="font-size:12px; color:#94A3B8; font-family:'JetBrains Mono',monospace;">
                            {elapsed_pct}%
                        </span>
                    </div>
                    <div style="width:100%; height:10px; background:rgba(255,255,255,0.08); border-radius:999px; overflow:hidden;">
                        <div id="pomo-bar" style="width:{elapsed_pct}%; height:100%; background:linear-gradient(90deg, #6366F1, #10B981); border-radius:999px; transition:width 0.4s ease;"></div>
                    </div>
                </div>
                <script>
                    let left = {remaining};
                    const total = {total_secs};
                    const lbl = document.getElementById("pomo-status-lbl");
                    const pctEl = document.getElementById("pomo-pct");
                    const bar = document.getElementById("pomo-bar");
                    const iv = setInterval(() => {{
                        if (left > 0) left--;
                        const m = String(Math.floor(left / 60)).padStart(2, '0');
                        const s = String(left % 60).padStart(2, '0');
                        const pct = Math.min(100, Math.max(1, Math.round(((total - left) / total) * 100)));
                        lbl.textContent = left > 0 ? ("▶ Timer Running: " + m + ":" + s + " left") : "✅ Focus Time Reached! Click Complete (+30 XP)";
                        pctEl.textContent = pct + "%";
                        bar.style.width = pct + "%";
                        if (left <= 0) clearInterval(iv);
                    }}, 1000);
                </script>
                </body></html>
                """,
                height=86,
            )
            c_pause, c_done = st.columns(2)
            with c_pause:
                if st.button("⏸️ Pause Timer", width="stretch"):
                    st.session_state["pomo_remaining"] = remaining
                    st.session_state["pomo_status"] = "paused"
                    st.rerun()
            with c_done:
                if st.button("✅ Complete Focus (+30 XP)", type="primary", width="stretch"):
                    add_xp(user["id"], 30)
                    update_user(user["id"], pomodoro_count=pomo_count + 1)
                    st.session_state["pomo_status"] = "completed"
                    _trigger_celebration("Focus Sprint Completed! +30 XP", "25-minute deep work session logged.", kind="quest", confetti=True)
                    st.rerun()

        elif pomo_status == "paused":
            remaining = int(st.session_state.get("pomo_remaining", total_secs))
            mins, secs = divmod(remaining, 60)
            elapsed_pct = min(100, max(0, int(((total_secs - remaining) / total_secs) * 100)))
            st.markdown(
                f"""
                <div class="sq-card" style="border-color:rgba(245,158,11,0.55); padding:14px 16px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:700; color:#FBBF24;">⏸️ Timer Paused</span>
                        <span class="sq-mono" style="color:#CBD5E1; font-size:13px;">{mins:02d}:{secs:02d} left ({elapsed_pct}%)</span>
                    </div>
                    <div class="sq-bar-track" style="height:10px; margin-top:8px;">
                        <div class="sq-bar-fill" style="width:{elapsed_pct}%; background:#F59E0B;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c_res, c_done, c_rst = st.columns(3)
            with c_res:
                if st.button("▶️ Resume Timer", type="primary", width="stretch"):
                    st.session_state["pomo_base_remaining"] = remaining
                    st.session_state["pomo_started_at"] = datetime.now().timestamp()
                    st.session_state["pomo_status"] = "running"
                    st.rerun()
            with c_done:
                if st.button("✅ Complete (+30 XP)", width="stretch"):
                    add_xp(user["id"], 30)
                    update_user(user["id"], pomodoro_count=pomo_count + 1)
                    st.session_state["pomo_status"] = "completed"
                    _trigger_celebration("Focus Sprint Completed! +30 XP", "Deep work session logged.", kind="quest", confetti=True)
                    st.rerun()
            with c_rst:
                if st.button("🔄 Reset", width="stretch"):
                    st.session_state["pomo_status"] = "idle"
                    st.session_state.pop("pomo_remaining", None)
                    st.rerun()

        elif pomo_status == "completed":
            st.markdown(
                """
                <div class="sq-card" style="border-color:rgba(16,185,129,0.55); padding:14px 16px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#10B981;">✅ Completed! +30 XP</span>
                        <span class="sq-mono" style="color:#34D399; font-size:13px;">100%</span>
                    </div>
                    <div class="sq-bar-track" style="height:10px; margin-top:8px;">
                        <div class="sq-bar-fill" style="width:100%; background:#10B981;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("🔄 Start Another 25-Min Focus Timer", type="primary", width="stretch"):
                st.session_state["pomo_base_remaining"] = total_secs - 1
                st.session_state["pomo_started_at"] = datetime.now().timestamp()
                st.session_state["pomo_status"] = "running"
                st.rerun()

        else:
            st.markdown(
                """
                <div class="sq-card" style="padding:14px 16px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:700; color:#94A3B8;">⏱️ Timer Idle — 25:00 Ready</span>
                        <span class="sq-mono" style="color:#94A3B8; font-size:13px;">0%</span>
                    </div>
                    <div class="sq-bar-track" style="height:10px; margin-top:8px;">
                        <div class="sq-bar-fill" style="width:0%; background:#6366F1;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c_start, c_instant = st.columns(2)
            with c_start:
                if st.button("▶️ Start 25-Min Focus Timer", type="primary", width="stretch"):
                    st.session_state["pomo_base_remaining"] = total_secs - 1
                    st.session_state["pomo_started_at"] = datetime.now().timestamp()
                    st.session_state["pomo_status"] = "running"
                    st.rerun()
            with c_instant:
                if st.button("⚡ Log Completed Sprint (+30 XP)", width="stretch"):
                    add_xp(user["id"], 30)
                    update_user(user["id"], pomodoro_count=pomo_count + 1)
                    st.session_state["pomo_status"] = "completed"
                    _trigger_celebration("Completed! +30 XP", "Focus sprint recorded.", kind="quest", confetti=True)
                    st.rerun()


# ---------------------------------------------------------------------------
# Page 2: Resume & Role Match
# ---------------------------------------------------------------------------


def _build_skill_gap_chart(breakdown: List[Dict[str, Any]], role: str, company: str) -> go.Figure:
    """Plotly horizontal comparison bar chart: Current Earned vs Required JD Weightage."""
    ordered = list(reversed(breakdown))
    skills = [item["skill"] for item in ordered]
    required = [item["jd_weight"] for item in ordered]
    earned = [item["earned_weight"] for item in ordered]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=skills,
            x=required,
            name="Required JD Weight (%)",
            orientation="h",
            marker=dict(color="rgba(99, 102, 241, 0.24)", line=dict(color="#6366F1", width=1.2)),
            hovertemplate="%{y}<br>Required JD Weight: %{x}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=skills,
            x=earned,
            name="Your Current Score (%)",
            orientation="h",
            marker=dict(color="#10B981"),
            hovertemplate="%{y}<br>Your Score: %{x}%<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text=f"Skill Gap Breakdown — {role} ({company})", font=dict(color="#F8FAFC", size=15)),
        barmode="overlay",
        paper_bgcolor="#131A2A",
        plot_bgcolor="#131A2A",
        font=dict(color="#CBD5E1", family="Inter, sans-serif"),
        height=max(320, len(skills) * 44 + 80),
        margin=dict(l=12, r=20, t=48, b=24),
        xaxis=dict(title="Weightage (%)", gridcolor="rgba(255,255,255,0.06)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.03)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def render_resume_role_match(user: Dict[str, Any], resume: Optional[Dict[str, Any]]) -> None:
    st.subheader("📄 Resume Parser, Guided Builder & Dynamic Role Matcher")

    tab_pdf, tab_form = st.tabs(["📤 Upload PDF Resume (AI Parser)", "📝 Guided Resume Builder Form"])

    with tab_pdf:
        c_up, c_sample = st.columns([2.2, 1.0])
        with c_up:
            uploaded = st.file_uploader(
                "Upload your College Resume (PDF)",
                type=["pdf"],
                help="Extracts text via pypdf and analyzes skills with Gemini AI (or deterministic engine if offline).",
            )
        with c_sample:
            st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
            load_sample = st.button("⚡ Load Sample Resume", type="primary", width="stretch")

        if uploaded is not None:
            if st.button("🔍 Parse Uploaded PDF & Save Profile", type="primary"):
                with st.spinner("Extracting PDF text & analyzing skills..."):
                    raw_text, err = extract_pdf_text(uploaded.getvalue())
                    if err:
                        st.error(err)
                    else:
                        parsed = parse_resume_with_ai(raw_text)
                        is_first = resume is None
                        save_resume(
                            user_id=user["id"],
                            source_type="pdf",
                            skills=parsed["skills"],
                            skill_levels=parsed["skill_levels"],
                            full_name=parsed["full_name"] or user["name"],
                            email=parsed["email"],
                            phone=parsed["phone"],
                            github_url=parsed["github_url"],
                            linkedin_url=parsed["linkedin_url"],
                            education_summary=parsed["education_summary"],
                            projects_summary=parsed["projects_summary"],
                            raw_text=raw_text,
                            ai_mode=parsed["ai_mode"],
                        )
                        if is_first:
                            add_xp(user["id"], 40)
                        bundle = recalculate_and_sync_user(user["id"])
                        replace_quests_for_user(
                            user["id"],
                            bundle["user"]["target_role"],
                            bundle["user"]["target_company"],
                            *generate_quest_roadmap(
                                bundle["resume"]["skill_levels"],
                                bundle["user"]["target_role"],
                                bundle["user"]["target_company"],
                                bundle["user"]["prep_time"],
                                get_completed_quest_skills(user["id"]),
                            ),
                        )
                        _trigger_celebration(
                            f"PDF Resume Parsed via {parsed['ai_mode']}!",
                            f"Detected {len(parsed['skills'])} technical skills and synced your roadmap.",
                            kind="quest",
                            confetti=True,
                        )
                        st.rerun()

        if load_sample:
            parsed = parse_resume_with_ai(SAMPLE_RESUME_TEXT)
            is_first = resume is None
            save_resume(
                user_id=user["id"],
                source_type="sample",
                skills=parsed["skills"],
                skill_levels=parsed["skill_levels"],
                full_name=parsed["full_name"] or "Aarav Sharma",
                email=parsed["email"] or "aarav.sharma@college.edu",
                phone=parsed["phone"] or "9876543210",
                github_url=parsed["github_url"] or "https://github.com/aarav-sharma-dev",
                linkedin_url=parsed["linkedin_url"] or "https://www.linkedin.com/in/aarav-sharma-dev",
                education_summary=parsed["education_summary"],
                projects_summary=parsed["projects_summary"],
                raw_text=SAMPLE_RESUME_TEXT,
                ai_mode=parsed["ai_mode"],
            )
            if is_first:
                add_xp(user["id"], 40)
            bundle = recalculate_and_sync_user(user["id"])
            prep_mode, items = generate_quest_roadmap(
                bundle["resume"]["skill_levels"],
                bundle["user"]["target_role"],
                bundle["user"]["target_company"],
                bundle["user"]["prep_time"],
                get_completed_quest_skills(user["id"]),
            )
            replace_quests_for_user(
                user["id"],
                bundle["user"]["target_role"],
                bundle["user"]["target_company"],
                prep_mode,
                items,
            )
            _trigger_celebration(
                f"Sample Resume Loaded ({len(parsed['skills'])} Skills Matched)",
                f"Parsed via {parsed['ai_mode']} and saved to SQLite.",
                kind="quest",
                confetti=True,
            )
            st.rerun()

    with tab_form:
        st.caption("Strict validation enabled — ensures recruiter-grade contact details, verified profile URLs, and accurate skill mapping.")
        prefill = resume or {}
        prefill_skills = list(prefill.get("skills") or [])
        existing_canonical = [s for s in prefill_skills if s in ALL_CANONICAL_SKILLS]
        existing_custom = [s for s in prefill_skills if s not in ALL_CANONICAL_SKILLS]
        resume_sig = abs(hash((prefill.get("id") or 0, tuple(prefill_skills), prefill.get("projects_summary") or "")))

        with st.form("guided_resume_form", clear_on_submit=False):
            c1, c2 = st.columns(2)
            with c1:
                f_name = st.text_input("Full Name *", value=prefill.get("full_name") or user["name"], key=f"rf_name_{resume_sig}")
                f_phone = st.text_input("Phone (Exact 10 Digits) *", value=prefill.get("phone") or "", placeholder="9876543210", key=f"rf_phone_{resume_sig}")
                f_github = st.text_input("GitHub URL *", value=prefill.get("github_url") or "", placeholder="https://github.com/username", key=f"rf_gh_{resume_sig}")
            with c2:
                f_email = st.text_input("Email Address *", value=prefill.get("email") or "", placeholder="student@college.edu", key=f"rf_email_{resume_sig}")
                f_linkedin = st.text_input(
                    "LinkedIn URL *",
                    value=prefill.get("linkedin_url") or "",
                    placeholder="https://www.linkedin.com/in/username",
                    key=f"rf_li_{resume_sig}",
                )
                f_edu = st.text_input(
                    "Education Summary *",
                    value=prefill.get("education_summary") or f"B.Tech CSE ({user['college_year']})",
                    placeholder="B.Tech CSE, 3rd Year, CGPA 8.5",
                    key=f"rf_edu_{resume_sig}",
                )

            f_skills = st.multiselect(
                "Core Technical Skills (Select at least 1) *",
                options=ALL_CANONICAL_SKILLS,
                default=existing_canonical,
                key=f"rf_skills_{resume_sig}",
            )
            f_custom_tags = st.text_input(
                "Additional Custom Skill Tags (comma-separated, optional)",
                value=", ".join(existing_custom),
                placeholder="e.g., Docker, GraphQL, Redis, Tailwind CSS",
                key=f"rf_custom_{resume_sig}",
            )
            f_projects = st.text_area(
                "Projects & Experience Summary *",
                value=prefill.get("projects_summary") or "",
                height=100,
                placeholder="1. Built a FastAPI + PostgreSQL campus app...\n2. Trained an ML classifier with Scikit-Learn...",
                key=f"rf_proj_{resume_sig}",
            )
            submit_form = st.form_submit_button("Validate & Save Resume Profile ✅", type="primary", width="stretch")

            if submit_form:
                custom_list = [t.strip() for t in f_custom_tags.split(",") if t.strip()]
                combined_raw = f"{f_name}\n{f_projects}\n{', '.join(f_skills + custom_list)}"
                inferred = parse_resume_with_ai(combined_raw) if custom_list else {"skill_levels": {}}
                selected_all = list(dict.fromkeys(f_skills + custom_list))

                errors = validate_resume_form(
                    full_name=f_name,
                    phone=f_phone,
                    email=f_email,
                    github_url=f_github,
                    linkedin_url=f_linkedin,
                    skills=selected_all,
                    projects_summary=f_projects,
                    education_summary=f_edu,
                )
                if errors:
                    for err in errors:
                        st.error(err)
                else:
                    skill_levels: Dict[str, float] = dict(inferred.get("skill_levels", {}))
                    proj_lower = f_projects.lower()
                    for sk in f_skills:
                        aliases = SKILL_CATALOG[sk]["aliases"]
                        backed_by_proj = any(a in proj_lower for a in aliases)
                        skill_levels[sk] = max(skill_levels.get(sk, 0.0), 0.90 if backed_by_proj else 0.85)
                    for tag in custom_list:
                        if tag in SKILL_CATALOG:
                            skill_levels[tag] = max(skill_levels.get(tag, 0.0), 0.85)

                    canonical_final = [s for s in ALL_CANONICAL_SKILLS if s in skill_levels]
                    display_skills = list(dict.fromkeys(canonical_final + custom_list))
                    is_first = resume is None
                    save_resume(
                        user_id=user["id"],
                        source_type="form",
                        skills=display_skills,
                        skill_levels=skill_levels,
                        full_name=f_name.strip(),
                        email=f_email.strip(),
                        phone=f_phone.strip(),
                        github_url=f_github.strip(),
                        linkedin_url=f_linkedin.strip(),
                        education_summary=f_edu.strip(),
                        projects_summary=f_projects.strip(),
                        raw_text=combined_raw,
                        ai_mode="Validated Builder + AI",
                    )
                    if is_first:
                        add_xp(user["id"], 40)
                    bundle = recalculate_and_sync_user(user["id"])
                    prep_mode, items = generate_quest_roadmap(
                        bundle["resume"]["skill_levels"],
                        bundle["user"]["target_role"],
                        bundle["user"]["target_company"],
                        bundle["user"]["prep_time"],
                        get_completed_quest_skills(user["id"]),
                    )
                    replace_quests_for_user(
                        user["id"],
                        bundle["user"]["target_role"],
                        bundle["user"]["target_company"],
                        prep_mode,
                        items,
                    )
                    _trigger_celebration(
                        "Resume Validated & Saved to SQLite!",
                        f"Role Readiness Score updated to {bundle['user']['readiness_score']:.0f}%.",
                        kind="quest",
                        confetti=True,
                    )
                    st.rerun()

    # Display Active Parsed Resume Snapshot + Auto-Sync Progress + Final PDF Export
    resume = get_latest_resume(user["id"])
    completed_quest_skills = get_completed_quest_skills(user["id"])
    quest_synced_skills = list(
        dict.fromkeys((resume.get("quest_skills", []) if resume else []) + completed_quest_skills)
    )
    live_eval = score_role_readiness(
        skill_levels=resume["skill_levels"] if resume else {},
        role=user["target_role"],
        company=user["target_company"],
        completed_quest_skills=completed_quest_skills,
        boss_defeats=int(user["boss_defeats"]),
    )
    total_role_skills = len(live_eval["skill_breakdown"])
    completed_role_skills = sum(
        1
        for item in live_eval["skill_breakdown"]
        if item["status"] == "Mastered" or item["quest_completed"] or item["proficiency_pct"] >= 80
    )

    if resume:
        quest_set = set(quest_synced_skills)
        skill_badges = "".join(
            f'<span class="sq-badge" style="background:{"rgba(16,185,129,0.22)" if s in quest_set else "rgba(99,102,241,0.18)"}; color:{"#34D399" if s in quest_set else "#C7D2FE"}; border:1px solid {"rgba(16,185,129,0.45)" if s in quest_set else "rgba(99,102,241,0.25)"}; margin:3px 4px 3px 0;">{"✓ " if s in quest_set else ""}{html.escape(s)}</span>'
            for s in resume["skills"]
        )
        quest_list_html = (
            "".join(
                f'<div style="color:#34D399; font-size:13.5px; font-weight:600; margin:4px 0;">✅ {html.escape(qs)} <span style="color:#94A3B8; font-weight:400;">(Auto-synced to Resume)</span></div>'
                for qs in quest_synced_skills
            )
            if quest_synced_skills
            else '<div class="sq-muted">Complete any Quest in <b>Quest Map</b> or <b>Command Center</b> — mastered skills automatically appear here with a green tick.</div>'
        )
        st.markdown(
            f"""
            <div class="sq-card" style="margin-top:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <div>
                        <span style="font-size:12px; color:#10B981; font-weight:700;">ACTIVE PROFILE SNAPSHOT ({html.escape(resume['source_type'].upper())})</span>
                        <h4 style="margin:2px 0;">{html.escape(resume.get('full_name') or user['name'])}</h4>
                        <div class="sq-muted">{html.escape(resume.get('education_summary') or user['college_year'])} • Engine: {html.escape(resume.get('ai_mode') or 'Deterministic')}</div>
                    </div>
                    <span class="sq-badge" style="background:rgba(16,185,129,0.18); color:#34D399; border:1px solid rgba(16,185,129,0.4);">
                        Progress: Skills Added Automatically - {completed_role_skills}/{total_role_skills} Skills Completed
                    </span>
                </div>
                <div style="margin-top:10px;">{skill_badges or '<span class="sq-muted">No canonical skills extracted yet.</span>'}</div>
                <div style="margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.08);">
                    <div style="font-size:13px; font-weight:700; color:#F8FAFC; margin-bottom:6px;">
                        Skills Completed via Quests ({len(quest_synced_skills)})
                    </div>
                    {quest_list_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # FIX 2: Generate Final Resume (PDF)
        readiness_now = float(live_eval["readiness_score"])
        all_user_quests = get_quests(user["id"], role=user["target_role"], company=user["target_company"])
        done_quest_rows = [q for q in all_user_quests if q["status"] == "completed"]
        safe_slug = re.sub(r"[^A-Za-z0-9]+", "_", (resume.get("full_name") or user["name"]).strip()).strip("_") or "Student"

        st.markdown("#### 📄 Final Resume Builder & PDF Export")
        if readiness_now >= 100.0:
            st.success(f"🎉 Congratulations! Your Final Resume is Ready! — Updated Resume Score: 100%")
            if st.button("Generate Final Resume", key="btn_gen_final_100", type="primary", width="stretch"):
                st.session_state["resume_gen_mode"] = "final"
            final_pdf_bytes = generate_resume_pdf(
                full_name=resume.get("full_name") or user["name"],
                phone=resume.get("phone") or "",
                email=resume.get("email") or "",
                github_url=resume.get("github_url") or "",
                linkedin_url=resume.get("linkedin_url") or "",
                education_summary=resume.get("education_summary") or f"B.Tech ({user['college_year']})",
                skills=resume.get("skills") or [],
                quest_skills=quest_synced_skills,
                projects_summary=resume.get("projects_summary") or "",
                role=user["target_role"],
                company=user["target_company"],
                readiness_score=100.0,
                completed_quests=done_quest_rows,
                is_draft=False,
            )
            st.download_button(
                label="⬇️ Download Final Resume (PDF)",
                data=final_pdf_bytes,
                file_name=f"{safe_slug}_Final_Resume.pdf",
                mime="application/pdf",
                type="primary",
                width="stretch",
            )
        else:
            if st.button("Generate Final Resume", key="btn_gen_final_draft", type="primary", width="stretch"):
                st.session_state["resume_gen_mode"] = "prompt"

            gen_mode = st.session_state.get("resume_gen_mode")
            if gen_mode in {"prompt", "draft_ready"}:
                st.warning(
                    f"Your Resume is {readiness_now:.0f}% Ready. Complete remaining quests to reach 100%, or Generate Draft Resume now?"
                )
                if st.button("Generate Draft Resume", key="btn_gen_draft_confirm", width="stretch"):
                    st.session_state["resume_gen_mode"] = "draft_ready"
                    gen_mode = "draft_ready"

                if gen_mode == "draft_ready":
                    draft_pdf_bytes = generate_resume_pdf(
                        full_name=resume.get("full_name") or user["name"],
                        phone=resume.get("phone") or "",
                        email=resume.get("email") or "",
                        github_url=resume.get("github_url") or "",
                        linkedin_url=resume.get("linkedin_url") or "",
                        education_summary=resume.get("education_summary") or f"B.Tech ({user['college_year']})",
                        skills=resume.get("skills") or [],
                        quest_skills=quest_synced_skills,
                        projects_summary=resume.get("projects_summary") or "",
                        role=user["target_role"],
                        company=user["target_company"],
                        readiness_score=readiness_now,
                        completed_quests=done_quest_rows,
                        is_draft=True,
                    )
                    st.success(f"Draft Resume PDF generated ({readiness_now:.0f}% Ready — includes {len(quest_synced_skills)} quest-verified skills)!")
                    st.download_button(
                        label="⬇️ Download Draft Resume (PDF)",
                        data=draft_pdf_bytes,
                        file_name=f"{safe_slug}_Draft_Resume.pdf",
                        mime="application/pdf",
                        type="primary",
                        width="stretch",
                    )
    else:
        st.info("Upload a PDF resume, click **Load Sample Resume**, or submit the Guided Builder Form above to unlock personalized role scoring and PDF generation.")

    st.divider()

    # Interactive Role & Company Switcher
    st.subheader("🎯 Interactive Role & Target Company Switcher")
    sw_col1, sw_col2, sw_col3 = st.columns([1.2, 1.0, 1.1])

    with sw_col1:
        selected_role = st.selectbox(
            "Target Role",
            ROLES,
            index=ROLES.index(user["target_role"]) if user["target_role"] in ROLES else 0,
        )
    with sw_col2:
        is_specific = user["target_company"] != GENERAL_COMPANY_MODE
        company_mode = st.radio(
            "Company Targeting Mode",
            ["All Companies (General)", "Specific Company"],
            index=1 if is_specific else 0,
            horizontal=True,
        )
    with sw_col3:
        if company_mode == "Specific Company":
            default_idx = SPECIFIC_COMPANIES.index(user["target_company"]) if user["target_company"] in SPECIFIC_COMPANIES else 0
            selected_company = st.selectbox("Target Company", SPECIFIC_COMPANIES, index=default_idx)
        else:
            selected_company = GENERAL_COMPANY_MODE
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            st.caption("Universal 50+ JD Core Weightages Active")

    if selected_role != user["target_role"] or selected_company != user["target_company"]:
        update_user(user["id"], target_role=selected_role, target_company=selected_company)
        bundle = recalculate_and_sync_user(user["id"])
        prep_mode, items = generate_quest_roadmap(
            bundle["resume"]["skill_levels"] if bundle["resume"] else {},
            selected_role,
            selected_company,
            bundle["user"]["prep_time"],
            get_completed_quest_skills(user["id"]),
        )
        replace_quests_for_user(user["id"], selected_role, selected_company, prep_mode, items, preserve_completed=True)
        st.rerun()

    skill_levels_active = resume["skill_levels"] if resume else {}
    completed_skills = get_completed_quest_skills(user["id"])

    # Top 3 Best-Fit Roles Matcher
    st.markdown("### 🏆 Top 3 Best-Fit Roles for Your Skill Profile")
    ranked_roles = rank_best_fit_roles(
        skill_levels=skill_levels_active,
        company=selected_company,
        completed_quest_skills=completed_skills,
        boss_defeats=int(user["boss_defeats"]),
    )[:3]

    r_cols = st.columns(3, gap="medium")
    medals = ["🥇 #1 Best Fit", "🥈 #2 Strong Fit", "🥉 #3 Runner-Up"]
    for idx, role_info in enumerate(ranked_roles):
        with r_cols[idx]:
            is_active = role_info["role"] == selected_role
            border_css = "border-color:#6366F1;" if is_active else ""
            gaps_str = ", ".join(role_info["top_gaps"]) if role_info["top_gaps"] else "All core skills mastered!"
            st.markdown(
                f"""
                <div class="sq-card" style="{border_css}">
                    <div style="font-size:12px; font-weight:700; color:#FBBF24;">{medals[idx]}</div>
                    <h4 style="margin:6px 0 4px 0;">{html.escape(role_info['role'])}</h4>
                    <div class="sq-mono" style="font-size:28px; font-weight:800; color:#10B981;">{role_info['fit_score']:.1f}%</div>
                    <div class="sq-muted">Skills Matched: {role_info['matched_count']} / {role_info['total_required']}</div>
                    <div class="sq-muted" style="margin-top:6px;">Top Gaps: <b style="color:#E2E8F0;">{html.escape(gaps_str)}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if not is_active:
                if st.button(f"Switch to Role #{idx+1}", key=f"switch_fit_{idx}", width="stretch"):
                    update_user(user["id"], target_role=role_info["role"])
                    bundle = recalculate_and_sync_user(user["id"])
                    prep_mode, items = generate_quest_roadmap(
                        skill_levels_active,
                        role_info["role"],
                        selected_company,
                        bundle["user"]["prep_time"],
                        completed_skills,
                    )
                    replace_quests_for_user(user["id"], role_info["role"], selected_company, prep_mode, items)
                    st.rerun()

    # Role-Specific Resume Score & Horizontal Skill Gap Progress Bars
    current_eval = score_role_readiness(
        skill_levels=skill_levels_active,
        role=selected_role,
        company=selected_company,
        completed_quest_skills=completed_skills,
        boss_defeats=int(user["boss_defeats"]),
    )

    st.markdown("### 📊 Role-Specific Score & Horizontal Skill Gap Progress Bars")
    chart_col, bars_col = st.columns([1.15, 1.0], gap="large")

    with chart_col:
        fig = _build_skill_gap_chart(current_eval["skill_breakdown"], selected_role, selected_company)
        st.plotly_chart(fig, width="stretch")

    with bars_col:
        st.markdown(
            f"""
            <div class="sq-card" style="padding:14px 16px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="sq-muted">ROLE-SPECIFIC SCORE ({html.escape(selected_company)})</span>
                    <span class="sq-mono" style="font-size:24px; font-weight:800; color:#10B981;">{current_eval['readiness_score']:.1f}%</span>
                </div>
                <div class="sq-muted">Base Resume/Quest Score: {current_eval['base_readiness']:.1f}% • Boss Bonus: +{current_eval['boss_bonus']:.0f}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for item in current_eval["skill_breakdown"]:
            status_color = "#10B981" if item["status"] == "Mastered" else ("#F59E0B" if item["status"] == "Developing" else "#EF4444")
            fill_pct = min(100, item["proficiency_pct"])
            st.markdown(
                f"""
                <div style="background:#131A2A; border:1px solid rgba(255,255,255,0.08); border-radius:10px; padding:10px 14px; margin-bottom:8px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; font-size:13px;">
                        <span style="font-weight:700; color:#F8FAFC;">{html.escape(item['skill'])}</span>
                        <span class="sq-mono" style="color:{status_color}; font-weight:700;">
                            {item['earned_weight']:.1f}% / {item['jd_weight']}% JD Weight ({item['status']})
                        </span>
                    </div>
                    <div class="sq-bar-track" style="height:8px;">
                        <div class="sq-bar-fill" style="width:{fill_pct}%; background:{status_color};"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Page 3: Quest Map (Time-Aware Roadmap)
# ---------------------------------------------------------------------------


def render_quest_map(
    user: Dict[str, Any],
    analysis: Dict[str, Any],
    resume: Optional[Dict[str, Any]],
    quests: List[Dict[str, Any]],
) -> None:
    st.subheader("🗺️ Time-Aware Quest Map & Learning Roadmap")

    c_mode, c_regen = st.columns([2.2, 1.0])
    with c_mode:
        new_prep = st.select_slider(
            "Available Preparation Horizon (Live Mode Switcher)",
            options=PREP_TIMES,
            value=user["prep_time"] if user["prep_time"] in PREP_TIMES else "6 Months",
        )
    with c_regen:
        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
        regen_clicked = st.button("🔄 Rebuild Roadmap from Latest Gaps", width="stretch")

    if new_prep != user["prep_time"] or regen_clicked:
        update_user(user["id"], prep_time=new_prep)
        skill_levels = resume["skill_levels"] if resume else {}
        completed_skills = get_completed_quest_skills(user["id"])
        prep_mode, items = generate_quest_roadmap(
            skill_levels=skill_levels,
            role=user["target_role"],
            company=user["target_company"],
            prep_time=new_prep,
            completed_quest_skills=completed_skills,
        )
        replace_quests_for_user(
            user["id"],
            user["target_role"],
            user["target_company"],
            prep_mode,
            items,
            preserve_completed=True,
        )
        st.toast(f"Roadmap calibrated to {prep_mode} ({new_prep})!", icon="🗺️")
        st.rerun()

    is_sprint = new_prep in {"3 Months", "6 Months"}
    mode_title = "⚡ Survival Sprint Mode (3–6 Months)" if is_sprint else "🐉 Legend Mastery Mode (1–2 Years)"
    mode_desc = (
        "Strictly filtered to High-Weightage Core Skills + Quick-Win Projects so you ship interview-ready proof fast."
        if is_sprint
        else "Full-depth mastery track: every JD skill + System Design + Open Source PRs + Competitive Hackathons."
    )
    mode_color = "#F59E0B" if is_sprint else "#6366F1"

    done_cnt = sum(1 for q in quests if q["status"] == "completed")
    total_cnt = len(quests)
    st.markdown(
        f"""
        <div class="sq-hero-card" style="border-color:{mode_color}; padding:16px 20px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                <div>
                    <div style="font-size:13px; font-weight:800; color:{mode_color};">{mode_title}</div>
                    <div style="color:#CBD5E1; font-size:13px; margin-top:4px;">{mode_desc}</div>
                </div>
                <div style="text-align:right;">
                    <div class="sq-mono" style="font-size:22px; font-weight:800; color:#10B981;">{done_cnt} / {total_cnt} Quests Cleared</div>
                    <div class="sq-muted">Sorted by highest JD weightage first</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for q in quests:
        is_done = q["status"] == "completed"
        border_col = "rgba(16,185,129,0.45)" if is_done else "rgba(255,255,255,0.08)"
        badge_bg = "rgba(16,185,129,0.18)" if is_done else "rgba(99,102,241,0.20)"
        badge_txt = "COMPLETED ✅" if is_done else f"+{q['xp_reward']} XP"
        badge_col = "#34D399" if is_done else "#A5B4FC"

        qc1, qc2 = st.columns([3.4, 1.1], gap="medium")
        with qc1:
            st.markdown(
                f"""
                <div class="sq-card" style="border-color:{border_col}; margin-bottom:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                        <div style="font-size:16px; font-weight:700; color:#F8FAFC;">
                            {html.escape(q['quest_title'])}
                        </div>
                        <div style="display:flex; gap:8px;">
                            <span class="sq-badge" style="background:rgba(245,158,11,0.18); color:#FBBF24;">
                                JD Weight: {q['jd_weight']}%
                            </span>
                            <span class="sq-badge" style="background:{badge_bg}; color:{badge_col};">
                                {badge_txt}
                            </span>
                        </div>
                    </div>
                    <p style="color:#CBD5E1; font-size:13.5px; margin:8px 0 8px 0;">
                        {html.escape(q['quest_description'])}
                    </p>
                    <a href="{html.escape(q['resource_url'])}" target="_blank"
                       style="color:#818CF8; font-size:13px; font-weight:600; text-decoration:none;">
                        📚 Free Curated Resource: {html.escape(q['resource_title'])} ↗
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with qc2:
            st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
            if is_done:
                st.button("Mastered ✓", key=f"qm_done_{q['id']}", disabled=True, width="stretch")
            else:
                if st.button("Complete Quest ⚔️", key=f"qm_btn_{q['id']}", type="primary", width="stretch"):
                    prev_lvl = compute_level_info(int(user["xp"]))["level_name"]
                    complete_quest(q["id"], user["id"])
                    bundle = recalculate_and_sync_user(user["id"])
                    new_lvl = compute_level_info(int(bundle["user"]["xp"]))["level_name"]
                    readiness_now = float(bundle["user"]["readiness_score"])
                    remaining_pending = sum(
                        1
                        for item in get_quests(user["id"], user["target_role"], user["target_company"])
                        if item["status"] == "pending"
                    )
                    if readiness_now >= 100.0 or remaining_pending == 0:
                        _trigger_celebration(
                            "100% COMPLETE! You're Interview Ready!",
                            f"'{q['skill_name']}' added to your Resume (+{q['xp_reward']} XP). Final Resume is ready for download!",
                            kind="100_percent",
                            confetti=True,
                        )
                    else:
                        lvl_note = f" — Level Up to {new_lvl}!" if new_lvl != prev_lvl else ""
                        _trigger_celebration(
                            f"Quest Completed! +{q['xp_reward']} XP{lvl_note}",
                            f"'{q['skill_name']}' automatically added to your Resume (Readiness: {readiness_now:.0f}%).",
                            kind="quest",
                            confetti=True,
                        )
                    st.rerun()


# ---------------------------------------------------------------------------
# Page 4: Boss Arena (AI Mock Interview Battle)
# ---------------------------------------------------------------------------


def render_boss_arena(user: Dict[str, Any], analysis: Dict[str, Any]) -> None:
    st.subheader("⚔️ Boss Arena — AI Mock Interview Battle")

    company_meta = COMPANY_METADATA.get(user["target_company"], COMPANY_METADATA[GENERAL_COMPANY_MODE])
    boss_name = company_meta["boss_name"]
    boss_hp = int(user["boss_hp"])
    boss_defeats = int(user["boss_defeats"])

    hp_pct = max(0, min(100, boss_hp))
    st.markdown(
        f"""
        <div class="sq-boss-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div>
                    <span class="sq-badge" style="background:rgba(239,68,68,0.2); color:#FCA5A5; border:1px solid rgba(239,68,68,0.45);">
                        FINAL INTERVIEW BOSS • {html.escape(user['target_company'].upper())}
                    </span>
                    <h2 style="margin:6px 0 2px 0;">👹 {html.escape(boss_name)}</h2>
                    <div class="sq-muted">Role Challenge: {html.escape(user['target_role'])} • Bosses Defeated: <b>{boss_defeats}</b></div>
                </div>
                <div style="min-width:260px; text-align:right;">
                    <div class="sq-mono" style="font-size:28px; font-weight:800; color:#EF4444;">
                        {boss_hp} / 100 HP
                    </div>
                    <div class="sq-bar-track" style="height:14px;">
                        <div class="sq-bar-fill" style="width:{hp_pct}%; background:linear-gradient(90deg, #DC2626, #F87171);"></div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if boss_hp <= 0:
        st.success(
            f"🏆 VICTORY! You defeated {boss_name}! You earned +250 XP and boosted your Readiness Score."
        )
        if st.button("👹 Summon Next Challenger (Reset Boss to 100 HP)", type="primary"):
            update_user(user["id"], boss_hp=100)
            st.session_state.pop("active_boss_question", None)
            st.session_state.pop("last_boss_eval", None)
            st.rerun()
        st.divider()

    weak_pool = analysis["missing_skills"] + analysis["weak_skills"]
    if not weak_pool:
        weak_pool = [item["skill"] for item in analysis["skill_breakdown"][:3]]

    # Manage active question per user/role/company
    q_state_key = "active_boss_question"
    active_q = st.session_state.get(q_state_key)
    logs = get_interview_logs(user["id"])
    asked_qs = [lg["question"] for lg in logs]

    if (
        not active_q
        or active_q.get("role") != user["target_role"]
        or active_q.get("company") != user["target_company"]
    ):
        active_q = generate_boss_question(
            role=user["target_role"],
            company=user["target_company"],
            weak_or_missing_skills=weak_pool,
            asked_questions=asked_qs,
        )
        active_q["role"] = user["target_role"]
        active_q["company"] = user["target_company"]
        st.session_state[q_state_key] = active_q

    col_top1, col_top2 = st.columns([3.0, 1.0])
    with col_top1:
        st.markdown(
            f"""
            <div class="sq-card" style="border-color:rgba(99,102,241,0.35);">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <span class="sq-badge" style="background:rgba(245,158,11,0.18); color:#FBBF24;">
                        🎯 Targeting Skill: {html.escape(active_q['focus_skill'])}
                    </span>
                    <span class="sq-muted">Evaluator: {html.escape(active_q['ai_mode'])}</span>
                </div>
                <h4 style="margin:10px 0 4px 0; line-height:1.45; color:#F8FAFC;">
                    "{html.escape(active_q['question'])}"
                </h4>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_top2:
        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        if st.button("🎲 New Question", width="stretch"):
            fresh_q = generate_boss_question(
                role=user["target_role"],
                company=user["target_company"],
                weak_or_missing_skills=weak_pool,
                asked_questions=asked_qs + [active_q["question"]],
            )
            fresh_q["role"] = user["target_role"]
            fresh_q["company"] = user["target_company"]
            st.session_state[q_state_key] = fresh_q
            st.session_state.pop("last_boss_eval", None)
            st.rerun()

    with st.expander("💡 Need a Tactical Hint?"):
        st.write(active_q["hint"])

    with st.form("boss_answer_form", clear_on_submit=False):
        student_ans = st.text_area(
            "Your Interview Answer",
            height=140,
            placeholder="Explain your approach clearly: core mechanism, time/space or tradeoffs, and edge cases...",
        )
        strike = st.form_submit_button("⚔️ Strike Boss! (Submit Answer for AI Evaluation)", type="primary", width="stretch")

        if strike:
            with st.spinner("Boss is evaluating your technical answer..."):
                ev = evaluate_boss_answer(
                    role=user["target_role"],
                    company=user["target_company"],
                    focus_skill=active_q["focus_skill"],
                    question=active_q["question"],
                    student_answer=student_ans,
                    model_answer=active_q["model_answer"],
                    key_concepts=active_q.get("key_concepts"),
                    hint=active_q["hint"],
                )
                new_hp = max(0, boss_hp - int(ev["damage_dealt"]))
                log_interview_turn(
                    user_id=user["id"],
                    role=user["target_role"],
                    company=user["target_company"],
                    focus_skill=active_q["focus_skill"],
                    question=active_q["question"],
                    student_answer=student_ans.strip() or "(empty)",
                    score=int(ev["score"]),
                    damage_dealt=int(ev["damage_dealt"]),
                    boss_hp_after=new_hp,
                    feedback=ev["feedback"],
                    model_answer=ev["model_answer"],
                    ai_mode=ev["ai_mode"],
                )

                # Update HP, XP & Victory Bonus
                if new_hp == 0 and boss_hp > 0:
                    add_xp(user["id"], 250)
                    update_user(user["id"], boss_hp=0, boss_defeats=boss_defeats + 1)
                    bundle_after = recalculate_and_sync_user(user["id"])
                    _trigger_celebration(
                        "BOSS DEFEATED! +250 XP",
                        f"Victory over {boss_name}! Readiness Score boosted to {bundle_after['user']['readiness_score']:.0f}%.",
                        kind="boss_defeat",
                        confetti=True,
                    )
                else:
                    small_xp = max(10, int(ev["score"]) * 3)
                    add_xp(user["id"], small_xp)
                    update_user(user["id"], boss_hp=new_hp)
                    st.session_state["pending_toast"] = f"Dealt {ev['damage_dealt']} HP damage! +{small_xp} Combat XP"

                st.session_state["last_boss_eval"] = ev
                # Advance to next question automatically for smooth rounds
                next_q = generate_boss_question(
                    role=user["target_role"],
                    company=user["target_company"],
                    weak_or_missing_skills=weak_pool,
                    asked_questions=asked_qs + [active_q["question"]],
                )
                next_q["role"] = user["target_role"]
                next_q["company"] = user["target_company"]
                st.session_state[q_state_key] = next_q
                st.rerun()

    last_ev = st.session_state.get("last_boss_eval")
    if last_ev:
        score = int(last_ev["score"])
        dmg = int(last_ev["damage_dealt"])
        sc_color = "#10B981" if score >= 7 else ("#F59E0B" if score >= 5 else "#EF4444")
        st.markdown(
            f"""
            <div class="sq-card" style="border-color:{sc_color}; margin-top:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:16px; font-weight:800; color:{sc_color};">
                        ⚔️ Strike Result: {score}/10 — Dealt {dmg} HP Damage!
                    </span>
                    <span class="sq-muted">Evaluated by {html.escape(last_ev['ai_mode'])}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c_fb, c_mod = st.columns(2, gap="medium")
        with c_fb:
            st.markdown("##### 📝 Honest Feedback")
            st.markdown(last_ev["feedback"])
        with c_mod:
            st.markdown("##### ✨ Ideal Model Answer")
            st.info(last_ev["model_answer"])

    if logs:
        with st.expander(f"📜 Interview Battle Log ({len(logs)} rounds recorded in SQLite)"):
            for lg in logs[:10]:
                st.markdown(
                    f"**[{lg['created_at']}] {lg['focus_skill']} ({lg['company']})** — "
                    f"Score: `{lg['score']}/10` | Damage: `-{lg['damage_dealt']} HP` | Boss HP After: `{lg['boss_hp_after']}`"
                )
                st.caption(f"Q: {lg['question']}")


# ---------------------------------------------------------------------------
# Page 5: Deadlines & Vault
# ---------------------------------------------------------------------------


def render_deadlines_and_vault(user: Dict[str, Any]) -> None:
    st.subheader("⏳ Deadlines, Beyond-Skills Vault & Live SQLite Proof")

    tab_deadlines, tab_vault, tab_db = st.tabs(
        [
            "📅 Application Deadline Tracker",
            "🏅 Beyond-Skills Vault (Hackathons & Certs)",
            "🗄️ Live SQLite Database Proof",
        ]
    )

    with tab_deadlines:
        c_list, c_add = st.columns([1.45, 1.0], gap="large")
        with c_list:
            st.markdown("#### Upcoming Placement & Hackathon Deadlines")
            deadlines = get_deadlines(user["id"])
            today = date.today()
            if not deadlines:
                st.info("No deadlines tracked yet. Add one on the right!")
            for d in deadlines:
                try:
                    d_date = date.fromisoformat(d["deadline_date"])
                    days_left = (d_date - today).days
                except ValueError:
                    days_left = 0

                if days_left < 0:
                    badge_text = f"Expired ({abs(days_left)}d ago)"
                    badge_color = "#94A3B8"
                    badge_bg = "rgba(148,163,184,0.16)"
                elif days_left <= 7:
                    badge_text = f"🔥 {days_left} Days Left"
                    badge_color = "#FCA5A5"
                    badge_bg = "rgba(239,68,68,0.22)"
                elif days_left <= 21:
                    badge_text = f"⚡ {days_left} Days Left"
                    badge_color = "#FBBF24"
                    badge_bg = "rgba(245,158,11,0.18)"
                else:
                    badge_text = f"🟢 {days_left} Days Left"
                    badge_color = "#34D399"
                    badge_bg = "rgba(16,185,129,0.16)"

                dl_col1, dl_col2 = st.columns([4.0, 0.8])
                with dl_col1:
                    link_part = (
                        f' &nbsp;•&nbsp; <a href="{html.escape(d["link"])}" target="_blank" style="color:#818CF8; text-decoration:none;">Apply Portal ↗</a>'
                        if d.get("link")
                        else ""
                    )
                    st.markdown(
                        f"""
                        <div class="sq-card" style="padding:14px 16px; margin-bottom:8px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                                <span style="font-weight:700; font-size:15px; color:#F8FAFC;">{html.escape(d['title'])}</span>
                                <span class="sq-badge" style="background:{badge_bg}; color:{badge_color};">{badge_text}</span>
                            </div>
                            <div class="sq-muted" style="margin-top:4px;">
                                <b>{html.escape(d['company'])}</b> • {html.escape(d['role'])} • Due: <span class="sq-mono">{html.escape(d['deadline_date'])}</span>
                                {link_part}
                            </div>
                            <div style="color:#CBD5E1; font-size:12.5px; margin-top:4px;">{html.escape(d.get('notes') or '')}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with dl_col2:
                    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
                    if st.button("🗑️", key=f"del_dl_{d['id']}", help="Remove deadline"):
                        delete_deadline(d["id"], user["id"])
                        st.rerun()

        with c_add:
            st.markdown("#### ➕ Add Custom Deadline")
            with st.form("add_deadline_form", clear_on_submit=True):
                dl_title = st.text_input("Opportunity Title *", placeholder="e.g., Flipkart GRiD 7.0 Software Track")
                dl_company = st.selectbox("Company / Organization", [GENERAL_COMPANY_MODE, *SPECIFIC_COMPANIES])
                dl_role = st.selectbox("Target Role", ROLES, index=ROLES.index(user["target_role"]) if user["target_role"] in ROLES else 0)
                dl_category = st.selectbox("Category", ["Internship", "Placement Drive", "Hackathon", "Full-Time", "Fellowship"])
                dl_date = st.date_input("Deadline Date", value=max(date(2027, 1, 20), date.today() + timedelta(days=30)))
                dl_link = st.text_input("Application URL (optional)", placeholder="https://...")
                dl_notes = st.text_input("Prep Note (optional)", placeholder="DSA + System Design round")
                if st.form_submit_button("Save Deadline 📅", type="primary", width="stretch"):
                    if not dl_title.strip():
                        st.error("Please enter an opportunity title.")
                    else:
                        add_deadline(
                            user_id=user["id"],
                            title=dl_title,
                            company=dl_company,
                            role=dl_role,
                            deadline_date=dl_date,
                            category=dl_category,
                            link=dl_link,
                            notes=dl_notes,
                        )
                        st.toast("Custom deadline saved to SQLite!", icon="📅")
                        st.rerun()

    with tab_vault:
        st.markdown(f"#### Curated High-Impact Hackathons, Certifications & Extracurriculars")
        vault_role = st.selectbox(
            "Explore Vault for Role",
            ROLES,
            index=ROLES.index(user["target_role"]) if user["target_role"] in ROLES else 0,
        )
        items = BEYOND_SKILLS_VAULT.get(vault_role, BEYOND_SKILLS_VAULT[ROLES[0]])
        v_cols = st.columns(2, gap="medium")
        for idx, item in enumerate(items):
            with v_cols[idx % 2]:
                st.markdown(
                    f"""
                    <div class="sq-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span class="sq-badge" style="background:rgba(99,102,241,0.2); color:#A5B4FC;">{html.escape(item['type'])}</span>
                            <span class="sq-badge" style="background:rgba(245,158,11,0.18); color:#FBBF24;">{html.escape(item['badge'])}</span>
                        </div>
                        <h4 style="margin:8px 0 6px 0;">{html.escape(item['title'])}</h4>
                        <p style="color:#CBD5E1; font-size:13.5px; margin-bottom:10px;">{html.escape(item['why'])}</p>
                        <a href="{html.escape(item['url'])}" target="_blank" style="color:#10B981; font-weight:700; text-decoration:none;">
                            Explore Official Program ↗
                        </a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with tab_db:
        st.markdown("#### 🗄️ Live SQLite Persistence Inspector (Hackathon Demo Proof)")
        st.caption("Real-time view directly querying `skillquest.db` across all 5 normalized SQLite tables.")

        table_names = ["users", "resumes", "quests", "deadlines", "interview_logs"]
        counts = {tbl: len(fetch_table_snapshot(tbl, user_id=user["id"])) for tbl in table_names}
        m_cols = st.columns(5)
        for idx, tbl in enumerate(table_names):
            m_cols[idx].metric(tbl, f"{counts[tbl]} rows")

        sub_tabs = st.tabs(table_names)
        for idx, tbl in enumerate(table_names):
            with sub_tabs[idx]:
                rows = fetch_table_snapshot(tbl, user_id=user["id"], limit=50)
                if rows:
                    st.dataframe(rows, width="stretch", hide_index=True)
                else:
                    st.info(f"No rows yet in `{tbl}` for this student.")


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------


def main() -> None:
    init_db()
    _flush_notifications()

    user_id: Optional[int] = st.session_state.get("user_id")
    if not user_id:
        qp_uid = st.query_params.get("uid")
        if qp_uid and str(qp_uid).isdigit():
            user_id = int(qp_uid)
            st.session_state["user_id"] = user_id
    user = get_user(user_id) if user_id else None

    if not user:
        with st.sidebar:
            st.markdown(
                """
                <div style="padding:10px 4px;">
                    <div style="font-size:22px; font-weight:800;">⚔️ SkillQuest <span style="color:#6366F1;">AI</span></div>
                    <div class="sq-muted" style="margin-top:4px;">Career Readiness RPG</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.info("Log in with 1-Click Demo Student or create a custom profile to unlock all 5 arenas.")
        render_login_screen()
        return

    # Synchronize state & quests
    bundle = recalculate_and_sync_user(user["id"])
    user = bundle["user"]
    analysis = bundle["analysis"]
    resume = bundle["resume"]
    quests = ensure_quests_synced(user, analysis, resume)

    # Strict Clean Left Sidebar — ONLY the 5 navigation pages
    with st.sidebar:
        st.markdown(
            """
            <div style="padding:8px 2px 12px 2px;">
                <div style="font-size:22px; font-weight:800;">⚔️ SkillQuest <span style="color:#6366F1;">AI</span></div>
                <div class="sq-muted">Obsidian Career RPG</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.get("nav_page") not in NAV_PAGES:
            st.session_state["nav_page"] = NAV_PAGES[0]

        selected_page = st.radio(
            "Navigation",
            options=NAV_PAGES,
            key="nav_page",
            format_func=lambda p: NAV_LABELS[p],
            label_visibility="collapsed",
        )

        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        if st.button("🚪 Switch Student / Logout", width="stretch"):
            for k in [
                "user_id",
                "nav_page",
                "active_boss_question",
                "last_boss_eval",
                "loot_opened",
                "pomo_status",
                "pomo_remaining",
                "pomo_base_remaining",
                "pomo_started_at",
                "resume_gen_mode",
                "pending_celebration",
            ]:
                st.session_state.pop(k, None)
            st.query_params.pop("uid", None)
            st.rerun()

    # Persistent Top Header Bar on all 5 pages
    render_top_header(user)

    if selected_page == "Command Center":
        render_command_center(user, analysis, quests)
    elif selected_page == "Resume & Role Match":
        render_resume_role_match(user, resume)
    elif selected_page == "Quest Map":
        render_quest_map(user, analysis, resume, quests)
    elif selected_page == "Boss Arena":
        render_boss_arena(user, analysis)
    elif selected_page == "Deadlines & Vault":
        render_deadlines_and_vault(user)


if __name__ == "__main__":
    main()
