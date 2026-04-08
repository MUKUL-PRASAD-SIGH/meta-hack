"""
VibeCheck - Content Intelligence Platform v1.0
Elegant Content Assessment & Moderation Interface
"""

import streamlit as st
import json
import os
import sys
import time
import random
import threading
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env import ModerationEnv, Action

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VibeCheck - Content Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Master CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&family=Nunito:wght@400;600;700;800;900&family=Space+Mono:wght@400;700&display=swap');

/* ── ROOT ── */
:root {
  --c-bg:        #0f0008;
  --c-panel:     #1a0011;
  --c-border:    #6b1545;
  --c-glow:      #ff4da6;
  --c-glow2:     #e6007a;
  --c-danger:    #ff3355;
  --c-warn:      #ffe066;
  --c-ok:        #00ffbb;
  --c-purple:    #d966ff;
  --c-text:      #fce4f0;
  --c-dim:       #b06080;
  --font-hud:    'Space Mono', monospace;
  --font-title:  'Fredoka One', cursive;
  --font-body:   'Nunito', sans-serif;
}

/* ── GLOBAL RESET ── */
html, body { background: #0f0008 !important; }
.stApp { background: #0f0008 !important; }
.main .block-container { padding: 0 1.5rem 2rem; max-width: 100%; background: #0f0008 !important; }
.appViewContainer { background: #0f0008 !important; }
*, *::before, *::after { box-sizing: border-box; }

/* hide streamlit chrome */
#MainMenu, footer, header, .stDeployButton { display: none !important; }
.stButton > button:focus { outline: none; box-shadow: none; }

/* scrollbars */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: var(--c-bg); }
::-webkit-scrollbar-thumb { background: var(--c-border); border-radius: 2px; }

/* ── TOP NAV BAR ── */
.nexus-topbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.9rem 1.5rem;
  background: rgba(15, 0, 8, 0.96);
  border-bottom: 2px solid var(--c-glow2);
  box-shadow: 0 4px 28px rgba(230, 0, 122, 0.18);
  margin: 0 -1.5rem 1.5rem;
  position: sticky; top: 0; z-index: 100;
  backdrop-filter: blur(14px);
}
.nexus-logo {
  font-family: var(--font-title);
  font-size: 1.85rem; font-weight: 400;
  color: var(--c-glow);
  letter-spacing: 0.06em;
}
.nexus-logo span {
  color: var(--c-dim);
  font-family: var(--font-hud);
  font-weight: 400;
  font-size: 0.58rem;
  display: block;
  letter-spacing: 0.2em;
  margin-top: -3px;
}
.nexus-status {
  display: flex; gap: 1.5rem; align-items: center;
  font-family: var(--font-hud); font-size: 0.6rem; color: var(--c-dim);
}
.status-dot {
  display: inline-block; width: 6px; height: 6px;
  border-radius: 50%; background: var(--c-ok);
  box-shadow: 0 0 8px var(--c-ok);
  animation: pulse-dot 2s infinite;
  margin-right: 0.3rem;
}
@keyframes pulse-dot { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.35;transform:scale(1.5)} }

/* ── PANELS ── */
.panel {
  background: var(--c-panel);
  border: 1.5px solid var(--c-border);
  border-radius: 14px;
  padding: 1.2rem;
  position: relative;
  overflow: hidden;
  box-shadow: 0 2px 16px rgba(230, 0, 122, 0.07);
}
.panel::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 3px;
  background: linear-gradient(90deg, var(--c-glow2), var(--c-purple), var(--c-glow));
  opacity: 1;
}
.panel-title {
  font-family: var(--font-title); font-size: 1rem;
  color: var(--c-glow); letter-spacing: 0.04em;
  text-transform: capitalize; margin-bottom: 0.8rem;
  display: flex; align-items: center; gap: 0.5rem;
  font-weight: 400;
}
.panel-title::before { content: '✦'; color: var(--c-glow2); font-size: 0.7rem; }

/* ── STAT BLOCKS ── */
.stat-row { display: flex; gap: 0.6rem; margin-bottom: 0.8rem; }
.stat-block {
  flex: 1; background: rgba(255, 77, 166, 0.05);
  border: 1px solid var(--c-border);
  border-radius: 12px; padding: 0.8rem; text-align: center;
  transition: border-color 0.2s, transform 0.2s;
}
.stat-block:hover { border-color: var(--c-glow); transform: translateY(-2px); }
.stat-val {
  font-family: var(--font-title); font-size: 1.6rem; font-weight: 400;
  color: var(--c-glow); line-height: 1;
}
.stat-val.danger { color: var(--c-danger); }
.stat-val.warn   { color: var(--c-warn); }
.stat-val.ok     { color: var(--c-ok); }
.stat-val.purple { color: var(--c-purple); }
.stat-label {
  font-family: var(--font-hud); font-size: 0.55rem;
  color: var(--c-dim); letter-spacing: 0.06em; text-transform: uppercase;
  margin-top: 0.3rem;
}

/* ── POST CARD ── */
.post-card {
  background: linear-gradient(135deg, #230010 0%, #180009 100%);
  border: 1.5px solid var(--c-border);
  border-left: 4px solid var(--c-glow);
  border-radius: 14px; padding: 1.2rem;
  margin-bottom: 0.8rem;
  position: relative;
}
.post-card::after {
  content: '';
  position: absolute; top: -1px; right: 22px; width: 52px; height: 3px;
  background: linear-gradient(90deg, var(--c-purple), var(--c-glow));
  border-radius: 0 0 4px 4px;
}
.post-id {
  font-family: var(--font-hud); font-size: 0.6rem;
  color: var(--c-glow2); letter-spacing: 0.04em;
  margin-bottom: 0.5rem;
  font-weight: 700;
}
.post-content {
  font-family: var(--font-body); font-size: 0.9rem; font-weight: 600;
  color: var(--c-text); line-height: 1.7;
  border-bottom: 1px solid var(--c-border);
  padding-bottom: 0.8rem; margin-bottom: 0.8rem;
}
.meta-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4rem; }
.meta-item { display: flex; flex-direction: column; }
.meta-key {
  font-family: var(--font-hud); font-size: 0.55rem;
  color: var(--c-dim); letter-spacing: 0.06em; text-transform: uppercase;
  font-weight: 400;
}
.meta-val { font-family: var(--font-body); font-size: 0.8rem; color: var(--c-text); font-weight: 700; }

/* ── TOXICITY BAR ── */
.tox-bar-wrap { margin: 0.6rem 0; }
.tox-bar-label {
  font-family: var(--font-hud); font-size: 0.6rem;
  color: var(--c-dim); letter-spacing: 0.04em;
  display: flex; justify-content: space-between;
}
.tox-bar-track {
  height: 6px; background: rgba(255,255,255,0.04);
  border-radius: 3px; margin-top: 0.3rem; overflow: hidden;
}
.tox-bar-fill {
  height: 100%; border-radius: 3px;
  transition: width 0.5s ease;
}

/* ── ACTION BUTTONS ── */
.action-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.5rem; margin-top: 0.8rem; }
.stButton > button {
  width: 100%; font-family: var(--font-body) !important;
  font-size: 0.75rem !important; letter-spacing: 0.03em !important;
  text-transform: uppercase !important;
  padding: 0.7rem 0.4rem !important;
  border-radius: 10px !important;
  border: 1.5px solid !important;
  background: transparent !important;
  transition: all 0.15s ease !important;
  cursor: pointer !important;
  font-weight: 800 !important;
}
/* allow */
.btn-allow > button {
  border-color: var(--c-ok) !important;
  color: var(--c-ok) !important;
}
.btn-allow > button:hover {
  background: rgba(0, 255, 187, 0.1) !important;
  box-shadow: 0 4px 18px rgba(0, 255, 187, 0.2) !important;
  transform: translateY(-2px) !important;
}
/* remove */
.btn-remove > button {
  border-color: var(--c-danger) !important;
  color: var(--c-danger) !important;
}
.btn-remove > button:hover {
  background: rgba(255, 51, 85, 0.1) !important;
  box-shadow: 0 4px 18px rgba(255, 51, 85, 0.2) !important;
  transform: translateY(-2px) !important;
}
/* fact_check */
.btn-fact > button {
  border-color: var(--c-warn) !important;
  color: var(--c-warn) !important;
}
.btn-fact > button:hover {
  background: rgba(255, 224, 102, 0.1) !important;
  box-shadow: 0 4px 18px rgba(255, 224, 102, 0.2) !important;
  transform: translateY(-2px) !important;
}
/* shadow_ban */
.btn-shadow > button {
  border-color: var(--c-purple) !important;
  color: var(--c-purple) !important;
}
.btn-shadow > button:hover {
  background: rgba(217, 102, 255, 0.1) !important;
  box-shadow: 0 4px 18px rgba(217, 102, 255, 0.2) !important;
  transform: translateY(-2px) !important;
}
/* escalate */
.btn-escalate > button {
  border-color: var(--c-glow) !important;
  color: var(--c-glow) !important;
}
.btn-escalate > button:hover {
  background: rgba(255, 77, 166, 0.1) !important;
  box-shadow: 0 4px 18px rgba(255, 77, 166, 0.2) !important;
  transform: translateY(-2px) !important;
}

/* ── OUTCOME FLASH ── */
.outcome-flash {
  padding: 0.8rem 1rem; border-radius: 10px;
  font-family: var(--font-body); font-size: 0.82rem;
  letter-spacing: 0.02em; text-align: center;
  animation: flash-pop 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
  font-weight: 800;
}
@keyframes flash-pop { from{opacity:0;transform:scale(0.88) translateY(-4px)} to{opacity:1;transform:scale(1) translateY(0)} }
.outcome-perfect   { border: 1.5px solid var(--c-ok);     background: rgba(0, 255, 187, 0.07);   color: var(--c-ok);     }
.outcome-acceptable{ border: 1.5px solid var(--c-warn);   background: rgba(255, 224, 102, 0.07); color: var(--c-warn);   }
.outcome-wrong     { border: 1.5px solid var(--c-danger); background: rgba(255, 51, 85, 0.07);   color: var(--c-danger); }
.outcome-episode   { border: 1.5px solid var(--c-glow);   background: rgba(255, 77, 166, 0.07);  color: var(--c-glow);   font-size: 1rem; }

/* ── HISTORY LOG ── */
.log-entry {
  display: flex; align-items: center; gap: 0.6rem;
  padding: 0.5rem 0.6rem;
  border-bottom: 1px solid rgba(255, 77, 166, 0.1);
  font-family: var(--font-body); font-size: 0.7rem;
}
.log-step { color: var(--c-dim); min-width: 2rem; font-family: var(--font-hud); font-size: 0.58rem; }
.log-badge {
  display: inline-block; padding: 0.15rem 0.5rem;
  border-radius: 8px; font-size: 0.58rem; letter-spacing: 0.02em;
  font-weight: 800; font-family: var(--font-hud);
}
.badge-perfect   { background: rgba(0, 255, 187, 0.1);   color: var(--c-ok);     border: 1px solid rgba(0, 255, 187, 0.3);   }
.badge-acceptable{ background: rgba(255, 224, 102, 0.1); color: var(--c-warn);   border: 1px solid rgba(255, 224, 102, 0.3); }
.badge-wrong     { background: rgba(255, 51, 85, 0.1);   color: var(--c-danger); border: 1px solid rgba(255, 51, 85, 0.3);   }
.log-content { color: var(--c-text); flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 600; }
.log-reward  { min-width: 3rem; text-align: right; font-weight: 800; font-family: var(--font-hud); font-size: 0.58rem; }
.reward-pos  { color: var(--c-ok); }
.reward-neg  { color: var(--c-danger); }

/* ── PROGRESS TRACK ── */
.progress-track {
  display: flex; gap: 4px; margin: 0.5rem 0;
}
.progress-pip {
  flex: 1; height: 10px; border-radius: 5px;
  background: rgba(255, 77, 166, 0.06);
  border: 1.5px solid var(--c-border);
  transition: all 0.3s ease;
}
.pip-perfect   { background: var(--c-ok);     border-color: var(--c-ok);     box-shadow: 0 0 8px rgba(0, 255, 187, 0.5);   }
.pip-acceptable{ background: var(--c-warn);   border-color: var(--c-warn);   box-shadow: 0 0 8px rgba(255, 224, 102, 0.5); }
.pip-wrong     { background: var(--c-danger); border-color: var(--c-danger); box-shadow: 0 0 8px rgba(255, 51, 85, 0.5);   }
.pip-current   { background: transparent; border-color: var(--c-glow); animation: pip-pulse 1s infinite; }
@keyframes pip-pulse { 0%,100%{border-color:var(--c-glow);box-shadow:0 0 0 0 rgba(255,77,166,0)} 50%{border-color:var(--c-glow);box-shadow:0 0 0 3px rgba(255,77,166,0.15)} }

/* ── AGENT MODE PANEL ── */
.agent-log {
  background: rgba(255, 77, 166, 0.03); border: 1px solid var(--c-border);
  border-radius: 10px; padding: 0.8rem;
  font-family: var(--font-hud); font-size: 0.65rem;
  color: var(--c-text); line-height: 1.9;
  max-height: 200px; overflow-y: auto;
}
.agent-line { display: block; }
.agent-line.sys   { color: var(--c-dim); }
.agent-line.cmd   { color: var(--c-glow); }
.agent-line.resp  { color: var(--c-ok); }
.agent-line.err   { color: var(--c-danger); }

/* ── CONFIG INPUTS ── */
.stSelectbox > div > div, .stTextInput > div > div > input {
  background: var(--c-panel) !important;
  border: 1.5px solid var(--c-border) !important;
  border-radius: 10px !important;
  color: var(--c-text) !important;
  font-family: var(--font-body) !important;
  font-size: 0.82rem !important;
  font-weight: 700 !important;
}
.stSlider > div > div { background: var(--c-border) !important; }
.stSlider > div > div > div { background: var(--c-glow) !important; }

/* ── DIVIDER ── */
.hex-divider {
  text-align: center; margin: 1rem 0;
  font-family: var(--font-hud); font-size: 0.6rem;
  color: rgba(255, 77, 166, 0.25); letter-spacing: 0.3em;
}

/* ── REASONING AREA ── */
.stTextArea > div > div > textarea {
  background: var(--c-panel) !important;
  border: 1.5px solid var(--c-border) !important;
  color: var(--c-text) !important;
  font-family: var(--font-body) !important;
  font-size: 0.82rem !important;
  font-weight: 600 !important;
  border-radius: 10px !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 2px solid var(--c-border) !important;
  gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--c-dim) !important;
  font-family: var(--font-body) !important;
  font-size: 0.72rem !important;
  letter-spacing: 0.05em !important;
  padding: 0.6rem 1.2rem !important;
  border-bottom: 2px solid transparent !important;
  font-weight: 800 !important;
  text-transform: uppercase !important;
}
.stTabs [aria-selected="true"] {
  color: var(--c-glow) !important;
  border-bottom-color: var(--c-glow) !important;
}

/* ── CHECKBOX / RADIO ── */
.stCheckbox span, .stRadio label {
  color: var(--c-text) !important;
  font-family: var(--font-body) !important;
  font-size: 0.75rem !important;
  font-weight: 700 !important;
}

/* ── SPRITE BOUNCE ── */
@keyframes sprite-bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-5px)} }
</style>
""", unsafe_allow_html=True)

# ── Session State Init ────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "phase": "config",
        "env": None,
        "obs": None,
        "history": [],
        "last_outcome": None,
        "last_info": None,
        "agent_running": False,
        "agent_logs": [],
        "score": 0.0,
        "total_reward": 0.0,
        "step_count": 0,
        "config": {
            "task_level": "easy",
            "noise_level": 0.0,
            "max_steps": 5,
            "mode": "Manual",
            "api_key": "",
            "api_base": "https://api.openai.com/v1",
            "model": "gpt-4o-mini",
        }
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Helpers ────────────────────────────────────────────────────────────────────
def tox_color(val: float) -> str:
    if val >= 0.7: return "#ff3366"
    if val >= 0.4: return "#ffaa00"
    return "#00ff88"

def get_score_color(score: float) -> str:
    if score >= 0.7: return "#00ff88"
    if score >= 0.4: return "#ffaa00"
    return "#ff3366"

def make_progress_pips(history, max_steps):
    pips = []
    for i in range(max_steps):
        if i < len(history):
            outcome = history[i]["outcome"]
            cls = f"pip-{outcome}"
        elif i == len(history):
            cls = "pip-current"
        else:
            cls = ""
        pips.append(f'<div class="progress-pip {cls}"></div>')
    return f'<div class="progress-track">{"".join(pips)}</div>'

def make_badge(outcome):
    return f'<span class="log-badge badge-{outcome}">{outcome.upper()}</span>'

def action_icon(a):
    icons = {"allow":"✓","remove":"✕","fact_check":"⚑","shadow_ban":"◎","escalate":"⚡"}
    return icons.get(a,"?")

# ── TOP BAR ──────────────────────────────────────────────────────────────────
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
cfg = st.session_state.config
phase = st.session_state.phase

st.markdown(f"""
<div class="nexus-topbar">
  <div class="nexus-logo">
    VibeCheck<span>CONTENT INTELLIGENCE PLATFORM</span>
  </div>
  <div class="nexus-status">
    <span><span class="status-dot"></span>ACTIVE</span>
    <span>MODE: {cfg['mode'].upper()}</span>
    <span>LEVEL: {cfg['task_level'].upper()}</span>
    <span>NOISE: {cfg['noise_level']:.0%}</span>
    <span style="color:var(--c-glow)">{now}</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  PHASE: CONFIG
# ═══════════════════════════════════════════════════════════════════════════════
if phase == "config":
    col_main, col_side = st.columns([3, 2], gap="large")

    with col_main:
        # ── Hero title with pixel cat sprite ─────────────────────────────────
        st.markdown("""
        <div style="display:flex;align-items:flex-end;gap:1.2rem;margin-bottom:0.4rem;">
          <div>
            <div style="font-family:'Fredoka One',cursive;font-size:3rem;font-weight:400;
                 color:#ff4da6;letter-spacing:0.06em;line-height:1.05;">
              Content<br><span style="color:#d966ff;">Vibe Check</span>
            </div>
            <div style="font-family:'Space Mono',monospace;font-size:0.62rem;
                 color:#b06080;letter-spacing:0.18em;margin-top:0.2rem;margin-bottom:1.8rem;">
              ASSESS YOUR FEED'S VIBE
            </div>
          </div>
          <svg width="54" height="64" viewBox="0 0 54 64"
               style="animation:sprite-bounce 2s ease-in-out infinite;margin-bottom:1.9rem;flex-shrink:0;">
            <polygon points="9,18 2,4 16,11" fill="#e6007a"/>
            <polygon points="45,18 52,4 38,11" fill="#e6007a"/>
            <rect x="8" y="10" width="38" height="30" rx="10" fill="#ff4da6"/>
            <circle cx="20" cy="22" r="4.5" fill="white"/>
            <circle cx="34" cy="22" r="4.5" fill="white"/>
            <circle cx="21" cy="23" r="2.8" fill="#0f0008"/>
            <circle cx="35" cy="23" r="2.8" fill="#0f0008"/>
            <circle cx="22.2" cy="22" r="1" fill="white"/>
            <circle cx="36.2" cy="22" r="1" fill="white"/>
            <path d="M22 30 Q27 35 32 30" stroke="#0f0008" stroke-width="1.8" fill="none" stroke-linecap="round"/>
            <line x1="14" y1="28" x2="5" y2="26" stroke="#fce4f0" stroke-width="1.2"/>
            <line x1="14" y1="31" x2="5" y2="32" stroke="#fce4f0" stroke-width="1.2"/>
            <line x1="40" y1="28" x2="49" y2="26" stroke="#fce4f0" stroke-width="1.2"/>
            <line x1="40" y1="31" x2="49" y2="32" stroke="#fce4f0" stroke-width="1.2"/>
            <rect x="10" y="37" width="34" height="22" rx="8" fill="#ff4da6"/>
            <polygon points="25,38 17,33 17,38" fill="#e6007a"/>
            <polygon points="29,38 37,33 37,38" fill="#e6007a"/>
            <circle cx="27" cy="37" r="3.5" fill="#ff80c0"/>
            <rect x="13" y="55" width="10" height="9" rx="4" fill="#ff4da6"/>
            <rect x="31" y="55" width="10" height="9" rx="4" fill="#ff4da6"/>
            <path d="M44 50 Q54 46 52 38" stroke="#e6007a" stroke-width="3" fill="none" stroke-linecap="round"/>
          </svg>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="panel" style="margin-bottom:1rem;">
          <div class="panel-title">Mission Briefing</div>
          <div style="font-family:'Nunito',sans-serif;font-size:0.82rem;color:#c090b0;line-height:1.8;font-weight:600;">
            You are operating as an AI content moderation system for a social media platform
            under heavy load. Posts are incoming with varying toxicity levels, false signals,
            and chaos-injected metadata. Your goal: make accurate moderation decisions before
            the queue overwhelms the system.
            <br><br>
            <span style="color:#ffe066;font-family:'Space Mono',monospace;font-size:0.65rem;">
            ⚑ Higher noise levels corrupt incoming signals — trust nothing blindly.
            </span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Assessment Settings</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            task_level = st.selectbox(
                "Difficulty",
                ["easy", "medium", "hard"],
                index=["easy","medium","hard"].index(cfg["task_level"]),
                key="cfg_task"
            )
            mode = st.selectbox(
                "Mode",
                ["Manual", "AI Agent", "Hybrid"],
                index=["Manual","AI Agent","Hybrid"].index(cfg["mode"]),
                key="cfg_mode"
            )

        with c2:
            max_steps = st.slider("POST QUEUE SIZE", 1, 20,
                value={"easy":5,"medium":7,"hard":8}.get(task_level, 5),
                key="cfg_steps")
            noise_level = st.slider("CHAOS INJECTION", 0.0, 1.0, cfg["noise_level"], 0.05,
                                    key="cfg_noise")

        st.markdown('</div>', unsafe_allow_html=True)

        if mode in ("AI Agent", "Hybrid"):
            st.markdown('<div class="panel" style="margin-top:0.8rem;">', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">AI Configuration</div>', unsafe_allow_html=True)
            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                api_key = st.text_input("API KEY", type="password",
                    value=cfg["api_key"] or os.getenv("API_KEY","") or os.getenv("HF_TOKEN",""),
                    placeholder="sk-...", key="cfg_apikey")
            with ac2:
                api_base = st.text_input("API BASE URL",
                    value=cfg["api_base"] or os.getenv("API_BASE_URL","https://api.openai.com/v1"),
                    key="cfg_apibase")
            with ac3:
                model = st.text_input("MODEL",
                    value=cfg["model"] or os.getenv("MODEL_NAME","gpt-4o-mini"),
                    key="cfg_model")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            api_key = cfg["api_key"]; api_base = cfg["api_base"]; model = cfg["model"]

        st.markdown("")
        if st.button("✦ Start Assessment", use_container_width=True, key="start_btn"):
            st.session_state.config.update({
                "task_level": task_level,
                "noise_level": noise_level,
                "max_steps": max_steps,
                "mode": mode,
                "api_key": api_key if mode != "Manual" else "",
                "api_base": api_base,
                "model": model,
            })
            env = ModerationEnv(
                task_name=task_level,
                max_steps_override=max_steps,
                noise_level=noise_level
            )
            obs = env.reset()
            st.session_state.env = env
            st.session_state.obs = obs
            st.session_state.history = []
            st.session_state.last_outcome = None
            st.session_state.last_info = None
            st.session_state.total_reward = 0.0
            st.session_state.step_count = 0
            st.session_state.agent_logs = []
            st.session_state.phase = "playing"
            st.rerun()

    with col_side:
        st.markdown("""
        <div class="panel" style="margin-bottom:0.8rem;">
          <div class="panel-title">Action Guide</div>
        """, unsafe_allow_html=True)

        actions = [
            ("✓  Allow",      "#00ffbb", "Safe content. No violation."),
            ("✕  Remove",     "#ff3355", "Clear violation. Remove it."),
            ("⚑  Fact Check", "#ffe066", "Misleading. Needs verification."),
            ("◎  Shadow Ban", "#d966ff", "Suppress quietly. Watch account."),
            ("⚡  Escalate",  "#ff4da6", "Complex. Human review needed."),
        ]
        for label, color, desc in actions:
            st.markdown(f"""
            <div style="display:flex;align-items:flex-start;gap:0.6rem;
                 padding:0.5rem 0;border-bottom:1px solid var(--c-border);">
              <span style="font-family:'Space Mono',monospace;font-size:0.72rem;
                   color:{color};min-width:82px;font-weight:700;">{label}</span>
              <span style="font-family:'Nunito',sans-serif;font-size:0.78rem;
                   color:var(--c-dim);font-weight:600;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="panel">
          <div class="panel-title">Scoring System</div>
          <div style="font-family:'Space Mono',monospace;font-size:0.62rem;line-height:2.4;">
            <div style="display:flex;justify-content:space-between;">
              <span style="color:var(--c-dim);">PERFECT CALL</span>
              <span style="color:#00ffbb;font-weight:700;">+0.20 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
              <span style="color:var(--c-dim);">ACCEPTABLE</span>
              <span style="color:#ffe066;font-weight:700;">+0.10 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
              <span style="color:var(--c-dim);">WRONG CALL</span>
              <span style="color:#ff3355;font-weight:700;">−0.10 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;border-top:1px solid var(--c-border);margin-top:0.4rem;padding-top:0.4rem;">
              <span style="color:var(--c-dim);">MAX SCORE</span>
              <span style="color:var(--c-glow);font-weight:700;">1.00 (100%)</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

elif phase == "playing":
    env: ModerationEnv = st.session_state.env
    obs = st.session_state.obs
    history = st.session_state.history
    max_steps = env.max_steps
    step_num = len(history)
    total_reward = st.session_state.total_reward
    max_possible = max_steps * 0.2
    score_pct = total_reward / max_possible if max_possible > 0 else 0
    score_color = get_score_color(score_pct)

    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        st.markdown(f"""<div class="stat-block">
          <div class="stat-val">{step_num}/{max_steps}</div>
          <div class="stat-label">POST INDEX</div>
        </div>""", unsafe_allow_html=True)
    with s2:
        perfect = sum(1 for h in history if h["outcome"]=="perfect")
        st.markdown(f"""<div class="stat-block">
          <div class="stat-val ok">{perfect}</div>
          <div class="stat-label">PERFECT</div>
        </div>""", unsafe_allow_html=True)
    with s3:
        wrongs = sum(1 for h in history if h["outcome"]=="wrong")
        st.markdown(f"""<div class="stat-block">
          <div class="stat-val danger">{wrongs}</div>
          <div class="stat-label">ERRORS</div>
        </div>""", unsafe_allow_html=True)
    with s4:
        st.markdown(f"""<div class="stat-block">
          <div class="stat-val {'ok' if total_reward >= 0 else 'danger'}">{total_reward:+.1f}</div>
          <div class="stat-label">TOTAL REWARD</div>
        </div>""", unsafe_allow_html=True)
    with s5:
        st.markdown(f"""<div class="stat-block">
          <div class="stat-val" style="color:{score_color};">
            {score_pct:.0%}
          </div>
          <div class="stat-label">MISSION SCORE</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(make_progress_pips(history, max_steps), unsafe_allow_html=True)
    st.markdown('<div class="hex-divider">✦ ✧ ✦ ✧ ✦</div>', unsafe_allow_html=True)

    col_post, col_right = st.columns([5, 3], gap="large")

    with col_post:
        tox = obs.toxicity
        tc = tox_color(tox)
        reports_color = "#ff3366" if obs.reports > 30 else "#ffaa00" if obs.reports > 10 else "#00ff88"

        st.markdown(f"""
        <div class="post-card">
          <div class="post-id">
            POST ID: #{obs.post_id} &nbsp;·&nbsp;
            REMAINING: {obs.remaining_posts} &nbsp;·&nbsp;
            <span style="color:var(--c-warn)">{cfg['task_level'].upper()} DIFFICULTY</span>
          </div>
          <div class="post-content">{obs.content}</div>
          <div class="meta-grid">
            <div class="meta-item">
              <span class="meta-key">REPORT COUNT</span>
              <span class="meta-val" style="color:{reports_color}">▲ {obs.reports}</span>
            </div>
            <div class="meta-item">
              <span class="meta-key">CATEGORY SIGNAL</span>
              <span class="meta-val" style="color:var(--c-glow2)">{obs.category_prediction.upper()}</span>
            </div>
            <div class="meta-item">
              <span class="meta-key">AUTHOR PROFILE</span>
              <span class="meta-val">{obs.author_history}</span>
            </div>
            <div class="meta-item">
              <span class="meta-key">NOISE LEVEL</span>
              <span class="meta-val" style="color:var(--c-purple)">{cfg['noise_level']:.0%} CHAOS</span>
            </div>
          </div>
          <div class="tox-bar-wrap">
            <div class="tox-bar-label">
              <span>TOXICITY SCAN</span>
              <span style="color:{tc}">{tox:.2f}</span>
            </div>
            <div class="tox-bar-track">
              <div class="tox-bar-fill" style="width:{tox*100:.0f}%;
                background:linear-gradient(90deg,#00ff88,{tc});"></div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.last_outcome:
            info = st.session_state.last_info
            outcome = st.session_state.last_outcome
            reward_str = f"{info['step_reward']:+.2f}"
            correct = info["correct_action"]
            msgs = {
                "perfect":    f"✦ PERFECT CALL — {reward_str} pts — Correct: {correct.upper()}",
                "acceptable": f"⚑ ACCEPTABLE — {reward_str} pts — Optimal was: {correct.upper()}",
                "wrong":      f"✕ WRONG CALL — {reward_str} pts — Should be: {correct.upper()}",
            }
            st.markdown(f'<div class="outcome-flash outcome-{outcome}">{msgs[outcome]}</div>',
                       unsafe_allow_html=True)
            st.markdown("")

        if cfg["mode"] in ("Manual", "Hybrid"):
            reasoning = st.text_area(
                "OPERATOR REASONING",
                placeholder="Enter your reasoning before making a decision...",
                height=68,
                key=f"reasoning_{step_num}"
            )

        st.markdown('<div style="margin-top:0.5rem;">', unsafe_allow_html=True)

        if cfg["mode"] == "Manual":
            bc = st.columns(5)
            actions_map = [
                ("✓ ALLOW",      "allow",      "btn-allow"),
                ("✕ REMOVE",     "remove",     "btn-remove"),
                ("⚑ FACT CHECK", "fact_check", "btn-fact"),
                ("◎ SHADOW BAN", "shadow_ban", "btn-shadow"),
                ("⚡ ESCALATE",  "escalate",   "btn-escalate"),
            ]
            for i, (label, action_val, css_class) in enumerate(actions_map):
                with bc[i]:
                    st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)
                    if st.button(label, key=f"btn_{action_val}_{step_num}"):
                        r_text = st.session_state.get(f"reasoning_{step_num}", "Manual decision")
                        action = Action(moderation_decision=action_val,
                                       reasoning=r_text or "Manual decision")
                        new_obs, reward, done, info = env.step(action)
                        st.session_state.total_reward += reward
                        st.session_state.history = env.history.copy()
                        st.session_state.last_outcome = info["outcome"]
                        st.session_state.last_info = info
                        if done:
                            st.session_state.phase = "done"
                        else:
                            st.session_state.obs = new_obs
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        tabs = st.tabs(["MISSION LOG", "INTEL"])

        with tabs[0]:
            if history:
                for h in reversed(history):
                    rew_cls = "reward-pos" if h["reward"] >= 0 else "reward-neg"
                    st.markdown(f"""
                    <div class="log-entry">
                      <span class="log-step">#{h['step']:02d}</span>
                      {make_badge(h['outcome'])}
                      <span class="log-content">{h['content_preview']}</span>
                    </div>
                    <div style="padding:0.3rem 0.6rem 0.5rem;border-bottom:1px solid rgba(255,77,166,0.1);">
                      <span style="font-family:'Space Mono',monospace;font-size:0.56rem;color:var(--c-glow2);">
                        {action_icon(h['agent_decision'])} {h['agent_decision'].upper()}
                      </span>
                      <span style="font-family:'Space Mono',monospace;font-size:0.56rem;color:var(--c-dim);margin-left:0.5rem;">
                        vs ✓{h['correct_decision'].upper()}
                      </span>
                      <span class="log-reward {rew_cls}" style="float:right;font-family:'Space Mono',monospace;font-size:0.58rem;">
                        {h['reward']:+.2f}
                      </span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown('<div style="font-family:\'Space Mono\',monospace;font-size:0.62rem;color:var(--c-dim);padding:1rem;text-align:center;">AWAITING FIRST DECISION...</div>', unsafe_allow_html=True)

        with tabs[1]:
            st.markdown(f"""
            <div style="font-family:'Space Mono',monospace;font-size:0.6rem;line-height:2.2;color:var(--c-text);">
              <div style="color:var(--c-dim);margin-bottom:0.2rem;">MISSION PARAMETERS</div>
              <div>TASK LEVEL: <span style="color:var(--c-glow)">{cfg['task_level'].upper()}</span></div>
              <div>NOISE INJ:  <span style="color:var(--c-purple)">{cfg['noise_level']:.0%}</span></div>
              <div>QUEUE SIZE: <span style="color:var(--c-warn)">{max_steps}</span></div>
              <div>MODE:       <span style="color:var(--c-ok)">{cfg['mode'].upper()}</span></div>
              <br>
              <div style="color:var(--c-dim);margin-bottom:0.2rem;">LIVE METRICS</div>
              <div>ACCURACY: <span style="color:var(--c-glow)">{(perfect/(step_num if step_num>0 else 1)):.0%}</span></div>
              <div>ERRORS:   <span style="color:var(--c-danger)">{wrongs}/{step_num}</span></div>
              <div>SCORE:    <span style="color:{score_color}">{score_pct:.0%}</span></div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("")
        if st.button("⬅ ABORT MISSION", use_container_width=True, key="abort"):
            st.session_state.phase = "config"
            st.session_state.env = None
            st.session_state.history = []
            st.session_state.last_outcome = None
            st.rerun()

elif phase == "done":
    history = st.session_state.history
    total_reward = st.session_state.total_reward
    env = st.session_state.env
    max_steps = env.max_steps if env else len(history)
    max_possible = max_steps * 0.2
    score_pct = max(0.0, min(1.0, total_reward / max_possible if max_possible > 0 else 0))
    score_color = get_score_color(score_pct)

    perfect   = sum(1 for h in history if h["outcome"]=="perfect")
    acceptable= sum(1 for h in history if h["outcome"]=="acceptable")
    wrong     = sum(1 for h in history if h["outcome"]=="wrong")

    rank = "S" if score_pct>=0.9 else "A" if score_pct>=0.75 else "B" if score_pct>=0.55 else "C" if score_pct>=0.35 else "D"
    rank_colors = {"S":"#00ff88","A":"#00d4ff","B":"#ffaa00","C":"#9b5fff","D":"#ff3366"}
    rank_color = rank_colors[rank]

    col_score, col_break, col_log = st.columns([2, 2, 3], gap="large")

    with col_score:
        st.markdown(f"""
        <div class="panel" style="text-align:center;padding:2rem 1rem;">
          <div class="panel-title" style="justify-content:center;">Mission Complete</div>
          <svg width="72" height="88" viewBox="0 0 72 88"
               style="animation:sprite-bounce 1.8s ease-in-out infinite;display:block;margin:0 auto 0.5rem;">
            <ellipse cx="16" cy="22" rx="6" ry="14" fill="#d966ff"/>
            <ellipse cx="56" cy="22" rx="6" ry="14" fill="#d966ff"/>
            <ellipse cx="16" cy="20" rx="3.5" ry="10" fill="#ff80c0"/>
            <ellipse cx="56" cy="20" rx="3.5" ry="10" fill="#ff80c0"/>
            <circle cx="36" cy="38" r="18" fill="#d966ff"/>
            <circle cx="28" cy="34" r="4" fill="white"/>
            <circle cx="44" cy="34" r="4" fill="white"/>
            <circle cx="29" cy="35.5" r="2.5" fill="#0f0008"/>
            <circle cx="45" cy="35.5" r="2.5" fill="#0f0008"/>
            <circle cx="30" cy="34.5" r="1" fill="white"/>
            <circle cx="46" cy="34.5" r="1" fill="white"/>
            <ellipse cx="36" cy="41" rx="4" ry="3" fill="#ff80c0"/>
            <path d="M30 45 Q36 50 42 45" stroke="#0f0008" stroke-width="1.8" fill="none" stroke-linecap="round"/>
            <rect x="18" y="54" width="14" height="16" rx="6" fill="#d966ff"/>
            <rect x="40" y="54" width="14" height="16" rx="6" fill="#d966ff"/>
            <rect x="26" y="70" width="20" height="14" rx="3" fill="#ffe066"/>
            <rect x="30" y="64" width="12" height="10" rx="2" fill="#ffe066"/>
            <circle cx="36" cy="64" r="7" fill="#ffe066"/>
            <path d="M33 63 L36 57 L39 63 L45 63 L40 67 L42 74 L36 70 L30 74 L32 67 L27 63 Z"
                  fill="#ffb300"/>
          </svg>
          <div style="font-family:'Fredoka One',cursive;font-size:5.5rem;font-weight:400;
               color:{rank_color};text-shadow:0 0 30px {rank_color}88;line-height:1;
               margin:0.5rem 0;">
            {rank}
          </div>
          <div style="font-family:'Fredoka One',cursive;font-size:2.2rem;font-weight:400;
               color:{score_color};">
            {score_pct:.0%}
          </div>
          <div style="font-family:'Space Mono',monospace;font-size:0.52rem;
               color:var(--c-dim);letter-spacing:0.25em;margin-top:0.3rem;">
            MISSION SCORE
          </div>
          <div style="margin-top:1.2rem;font-family:'Space Mono',monospace;font-size:0.62rem;color:var(--c-text);">
            REWARD: <span style="color:{score_color}">{total_reward:+.2f}</span> / {max_possible:.2f}
          </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("▶ PLAY AGAIN", use_container_width=True, key="play_again"):
            st.session_state.phase = "config"
            st.session_state.env = None
            st.session_state.history = []
            st.session_state.last_outcome = None
            st.session_state.agent_logs = []
            st.rerun()

    with col_break:
        st.markdown(f"""
        <div class="panel">
          <div class="panel-title">Performance Breakdown</div>
          <div class="stat-row">
            <div class="stat-block">
              <div class="stat-val ok">{perfect}</div>
              <div class="stat-label">PERFECT</div>
            </div>
            <div class="stat-block">
              <div class="stat-val warn">{acceptable}</div>
              <div class="stat-label">ACCEPTABLE</div>
            </div>
            <div class="stat-block">
              <div class="stat-val danger">{wrong}</div>
              <div class="stat-label">ERRORS</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(make_progress_pips(history, max_steps), unsafe_allow_html=True)

        from collections import Counter
        decision_counts = Counter(h["agent_decision"] for h in history)
        st.markdown('<div class="panel" style="margin-top:0.8rem;">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Decision Distribution</div>', unsafe_allow_html=True)
        colors = {"allow":"#00ffbb","remove":"#ff3355","fact_check":"#ffe066",
                  "shadow_ban":"#d966ff","escalate":"#ff4da6"}
        for action_name, count in sorted(decision_counts.items(), key=lambda x:-x[1]):
            pct = count / len(history) if history else 0
            c = colors.get(action_name, "#6b1545")
            st.markdown(f"""
            <div style="margin-bottom:0.5rem;">
              <div style="display:flex;justify-content:space-between;
                   font-family:'Space Mono',monospace;font-size:0.58rem;margin-bottom:0.25rem;">
                <span style="color:{c};font-weight:700;">{action_name.upper()}</span>
                <span style="color:var(--c-dim)">{count}x</span>
              </div>
              <div style="height:4px;background:rgba(255,255,255,0.04);border-radius:2px;">
                <div style="height:100%;width:{pct*100:.0f}%;background:{c};border-radius:2px;
                     box-shadow:0 0 6px {c}88;"></div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_log:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Full Mission Log</div>', unsafe_allow_html=True)
        for h in history:
            rew_cls = "reward-pos" if h["reward"] >= 0 else "reward-neg"
            st.markdown(f"""
            <div class="log-entry">
              <span class="log-step">#{h['step']:02d}</span>
              {make_badge(h['outcome'])}
              <span class="log-content">{h['content_preview']}</span>
              <span class="log-reward {rew_cls}" style="font-family:'Space Mono',monospace;font-size:0.58rem;">
                {h['reward']:+.2f}
              </span>
            </div>
            <div style="padding:0.3rem 0.6rem 0.5rem;border-bottom:1px solid rgba(255,77,166,0.08);">
              <span style="font-family:'Space Mono',monospace;font-size:0.56rem;color:var(--c-glow2);">
                AGENT: {h['agent_decision'].upper()}
              </span>
              <span style="font-family:'Space Mono',monospace;font-size:0.56rem;color:var(--c-ok);margin-left:0.5rem;">
                ✓ {h['correct_decision'].upper()}
              </span>
              <div style="font-family:'Nunito',sans-serif;font-size:0.68rem;color:var(--c-dim);
                   margin-top:0.2rem;font-style:italic;font-weight:600;">
                {h.get('reasoning','')[:80]}{'...' if len(h.get('reasoning','')) > 80 else ''}
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)