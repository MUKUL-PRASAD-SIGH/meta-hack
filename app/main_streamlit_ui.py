"""
NEXUS // Content Moderation OS v4.2.1  
Complete Streamlit UI for OpenEnv Moderation Benchmark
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
    page_title="NEXUS // Content Moderation OS",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Master CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Exo+2:wght@300;400;600&display=swap');

/* ── ROOT ── */
:root {
  --c-bg:        #020810;
  --c-panel:     #040f1e;
  --c-border:    #0d2a45;
  --c-glow:      #00d4ff;
  --c-glow2:     #0066ff;
  --c-danger:    #ff3366;
  --c-warn:      #ffaa00;
  --c-ok:        #00ff88;
  --c-purple:    #9b5fff;
  --c-text:      #a8cce0;
  --c-dim:       #3a5a72;
  --font-hud:    'Share Tech Mono', monospace;
  --font-title:  'Orbitron', monospace;
  --font-body:   'Exo 2', sans-serif;
}

/* ── GLOBAL RESET ── */
.stApp { background: var(--c-bg) !important; }
.main .block-container { padding: 0 1.5rem 2rem; max-width: 100%; }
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
  padding: 0.6rem 1.5rem;
  background: linear-gradient(90deg, #020810 0%, #040f1e 50%, #020810 100%);
  border-bottom: 1px solid var(--c-glow);
  box-shadow: 0 0 20px rgba(0,212,255,0.15);
  margin: 0 -1.5rem 1.5rem;
  position: sticky; top: 0; z-index: 100;
}
.nexus-logo {
  font-family: var(--font-title);
  font-size: 1.1rem; font-weight: 900;
  color: var(--c-glow);
  letter-spacing: 0.2em;
  text-shadow: 0 0 12px var(--c-glow);
}
.nexus-logo span { color: var(--c-text); font-weight: 400; font-size: 0.7rem; display: block; letter-spacing: 0.3em; }
.nexus-status {
  display: flex; gap: 1.5rem; align-items: center;
  font-family: var(--font-hud); font-size: 0.65rem; color: var(--c-dim);
}
.status-dot {
  display: inline-block; width: 6px; height: 6px;
  border-radius: 50%; background: var(--c-ok);
  box-shadow: 0 0 6px var(--c-ok);
  animation: pulse-dot 2s infinite;
  margin-right: 0.3rem;
}
@keyframes pulse-dot { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* ── PANELS ── */
.panel {
  background: var(--c-panel);
  border: 1px solid var(--c-border);
  border-radius: 4px;
  padding: 1rem 1.1rem;
  position: relative;
  overflow: hidden;
}
.panel::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 1px;
  background: linear-gradient(90deg, transparent, var(--c-glow), transparent);
  opacity: 0.4;
}
.panel-title {
  font-family: var(--font-hud); font-size: 0.6rem;
  color: var(--c-glow); letter-spacing: 0.25em;
  text-transform: uppercase; margin-bottom: 0.8rem;
  display: flex; align-items: center; gap: 0.4rem;
}
.panel-title::before { content: '▸'; color: var(--c-glow2); }

/* ── STAT BLOCKS ── */
.stat-row { display: flex; gap: 0.6rem; margin-bottom: 0.8rem; }
.stat-block {
  flex: 1; background: rgba(0,212,255,0.03);
  border: 1px solid var(--c-border);
  border-radius: 3px; padding: 0.6rem 0.8rem; text-align: center;
}
.stat-val {
  font-family: var(--font-title); font-size: 1.4rem; font-weight: 700;
  color: var(--c-glow); line-height: 1;
  text-shadow: 0 0 10px rgba(0,212,255,0.5);
}
.stat-val.danger { color: var(--c-danger); text-shadow: 0 0 10px rgba(255,51,102,0.5); }
.stat-val.warn   { color: var(--c-warn);   text-shadow: 0 0 10px rgba(255,170,0,0.5); }
.stat-val.ok     { color: var(--c-ok);     text-shadow: 0 0 10px rgba(0,255,136,0.5); }
.stat-val.purple { color: var(--c-purple); text-shadow: 0 0 10px rgba(155,95,255,0.5); }
.stat-label {
  font-family: var(--font-hud); font-size: 0.5rem;
  color: var(--c-dim); letter-spacing: 0.2em; text-transform: uppercase;
  margin-top: 0.2rem;
}

/* ── POST CARD ── */
.post-card {
  background: rgba(0,5,15,0.8);
  border: 1px solid var(--c-border);
  border-left: 3px solid var(--c-glow);
  border-radius: 3px; padding: 1rem;
  margin-bottom: 0.8rem;
  position: relative;
}
.post-id {
  font-family: var(--font-hud); font-size: 0.55rem;
  color: var(--c-glow2); letter-spacing: 0.2em;
  margin-bottom: 0.5rem;
}
.post-content {
  font-family: var(--font-body); font-size: 0.85rem; font-weight: 300;
  color: #c8dce8; line-height: 1.6;
  border-bottom: 1px solid var(--c-border);
  padding-bottom: 0.8rem; margin-bottom: 0.8rem;
}
.meta-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4rem; }
.meta-item { display: flex; flex-direction: column; }
.meta-key {
  font-family: var(--font-hud); font-size: 0.5rem;
  color: var(--c-dim); letter-spacing: 0.15em; text-transform: uppercase;
}
.meta-val { font-family: var(--font-hud); font-size: 0.72rem; color: var(--c-text); }

/* ── TOXICITY BAR ── */
.tox-bar-wrap { margin: 0.6rem 0; }
.tox-bar-label {
  font-family: var(--font-hud); font-size: 0.5rem;
  color: var(--c-dim); letter-spacing: 0.15em;
  display: flex; justify-content: space-between;
}
.tox-bar-track {
  height: 4px; background: rgba(255,255,255,0.05);
  border-radius: 2px; margin-top: 0.25rem; overflow: hidden;
}
.tox-bar-fill {
  height: 100%; border-radius: 2px;
  transition: width 0.5s ease;
}

/* ── ACTION BUTTONS ── */
.action-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.5rem; margin-top: 0.8rem; }
.stButton > button {
  width: 100%; font-family: var(--font-hud) !important;
  font-size: 0.6rem !important; letter-spacing: 0.15em !important;
  text-transform: uppercase !important;
  padding: 0.55rem 0.3rem !important;
  border-radius: 3px !important;
  border: 1px solid !important;
  background: transparent !important;
  transition: all 0.15s ease !important;
  cursor: pointer !important;
}
/* allow */
button[data-action="allow"], .btn-allow > button {
  border-color: var(--c-ok) !important;
  color: var(--c-ok) !important;
}
.btn-allow > button:hover {
  background: rgba(0,255,136,0.1) !important;
  box-shadow: 0 0 10px rgba(0,255,136,0.2) !important;
}
/* remove */
.btn-remove > button {
  border-color: var(--c-danger) !important;
  color: var(--c-danger) !important;
}
.btn-remove > button:hover {
  background: rgba(255,51,102,0.1) !important;
  box-shadow: 0 0 10px rgba(255,51,102,0.2) !important;
}
/* fact_check */
.btn-fact > button {
  border-color: var(--c-warn) !important;
  color: var(--c-warn) !important;
}
.btn-fact > button:hover {
  background: rgba(255,170,0,0.1) !important;
  box-shadow: 0 0 10px rgba(255,170,0,0.2) !important;
}
/* shadow_ban */
.btn-shadow > button {
  border-color: var(--c-purple) !important;
  color: var(--c-purple) !important;
}
.btn-shadow > button:hover {
  background: rgba(155,95,255,0.1) !important;
  box-shadow: 0 0 10px rgba(155,95,255,0.2) !important;
}
/* escalate */
.btn-escalate > button {
  border-color: var(--c-glow) !important;
  color: var(--c-glow) !important;
}
.btn-escalate > button:hover {
  background: rgba(0,212,255,0.1) !important;
  box-shadow: 0 0 10px rgba(0,212,255,0.2) !important;
}

/* ── OUTCOME FLASH ── */
.outcome-flash {
  padding: 0.7rem 1rem; border-radius: 3px;
  font-family: var(--font-hud); font-size: 0.75rem;
  letter-spacing: 0.15em; text-align: center;
  animation: flash-in 0.3s ease;
}
@keyframes flash-in { from{opacity:0;transform:translateY(-4px)} to{opacity:1;transform:none} }
.outcome-perfect { border: 1px solid var(--c-ok); background: rgba(0,255,136,0.08); color: var(--c-ok); }
.outcome-acceptable { border: 1px solid var(--c-warn); background: rgba(255,170,0,0.08); color: var(--c-warn); }
.outcome-wrong { border: 1px solid var(--c-danger); background: rgba(255,51,102,0.08); color: var(--c-danger); }
.outcome-episode { border: 1px solid var(--c-glow); background: rgba(0,212,255,0.08); color: var(--c-glow); font-size: 1rem; }

/* ── HISTORY LOG ── */
.log-entry {
  display: flex; align-items: center; gap: 0.6rem;
  padding: 0.4rem 0.6rem;
  border-bottom: 1px solid rgba(13,42,69,0.5);
  font-family: var(--font-hud); font-size: 0.6rem;
}
.log-step { color: var(--c-dim); min-width: 2rem; }
.log-badge {
  display: inline-block; padding: 0.1rem 0.4rem;
  border-radius: 2px; font-size: 0.55rem; letter-spacing: 0.1em;
}
.badge-perfect  { background: rgba(0,255,136,0.15); color: var(--c-ok);     border: 1px solid rgba(0,255,136,0.3); }
.badge-acceptable{background: rgba(255,170,0,0.15); color: var(--c-warn);   border: 1px solid rgba(255,170,0,0.3); }
.badge-wrong    { background: rgba(255,51,102,0.15); color: var(--c-danger); border: 1px solid rgba(255,51,102,0.3); }
.log-content { color: var(--c-text); flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.log-reward  { min-width: 3rem; text-align: right; }
.reward-pos  { color: var(--c-ok); }
.reward-neg  { color: var(--c-danger); }

/* ── PROGRESS TRACK ── */
.progress-track {
  display: flex; gap: 3px; margin: 0.5rem 0;
}
.progress-pip {
  flex: 1; height: 6px; border-radius: 1px;
  background: rgba(13,42,69,0.8);
  border: 1px solid var(--c-border);
}
.pip-perfect  { background: var(--c-ok);     border-color: var(--c-ok);     box-shadow: 0 0 4px var(--c-ok); }
.pip-acceptable{background: var(--c-warn);   border-color: var(--c-warn);   box-shadow: 0 0 4px var(--c-warn); }
.pip-wrong    { background: var(--c-danger);  border-color: var(--c-danger); box-shadow: 0 0 4px var(--c-danger); }
.pip-current  { background: transparent; border-color: var(--c-glow); animation: pip-pulse 1s infinite; }
@keyframes pip-pulse { 0%,100%{border-color:var(--c-glow)} 50%{border-color:transparent} }

/* ── AGENT MODE PANEL ── */
.agent-log {
  background: rgba(0,0,0,0.5); border: 1px solid var(--c-border);
  border-radius: 3px; padding: 0.6rem;
  font-family: var(--font-hud); font-size: 0.62rem;
  color: var(--c-text); line-height: 1.8;
  max-height: 200px; overflow-y: auto;
}
.agent-line { display: block; }
.agent-line.sys   { color: var(--c-dim); }
.agent-line.cmd   { color: var(--c-glow); }
.agent-line.resp  { color: var(--c-ok); }
.agent-line.err   { color: var(--c-danger); }

/* ── CONFIG INPUTS ── */
.stSelectbox > div > div, .stTextInput > div > div > input {
  background: rgba(4,15,30,0.9) !important;
  border: 1px solid var(--c-border) !important;
  border-radius: 3px !important;
  color: var(--c-text) !important;
  font-family: var(--font-hud) !important;
  font-size: 0.75rem !important;
}
.stSlider > div > div { background: var(--c-border) !important; }
.stSlider > div > div > div { background: var(--c-glow) !important; }

/* ── DIVIDER ── */
.hex-divider {
  text-align: center; margin: 1rem 0;
  font-family: var(--font-hud); font-size: 0.55rem;
  color: var(--c-border); letter-spacing: 0.3em;
}

/* ── REASONING AREA ── */
.stTextArea > div > div > textarea {
  background: rgba(0,5,15,0.9) !important;
  border: 1px solid var(--c-border) !important;
  color: var(--c-text) !important;
  font-family: var(--font-hud) !important;
  font-size: 0.7rem !important;
  border-radius: 3px !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 1px solid var(--c-border) !important;
  gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--c-dim) !important;
  font-family: var(--font-hud) !important;
  font-size: 0.6rem !important;
  letter-spacing: 0.2em !important;
  padding: 0.5rem 1rem !important;
  border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
  color: var(--c-glow) !important;
  border-bottom-color: var(--c-glow) !important;
}

/* ── CHECKBOX / RADIO ── */
.stCheckbox span, .stRadio label { color: var(--c-text) !important; font-family: var(--font-hud) !important; font-size: 0.7rem !important; }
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
    NEXUS<span>CONTENT MODERATION OS v4.2.1</span>
  </div>
  <div class="nexus-status">
    <span><span class="status-dot"></span>ONLINE</span>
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
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:2.5rem;font-weight:900;
             color:#00d4ff;text-shadow:0 0 30px rgba(0,212,255,0.6);
             letter-spacing:0.15em;margin-bottom:0.2rem;">
          CONTENT<br><span style="color:#0066ff;">MODERATION</span>
        </div>
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
             color:#3a5a72;letter-spacing:0.4em;margin-bottom:2rem;">
          SIMULATION PROTOCOL // CHAOS INJECTION ENABLED
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="panel" style="margin-bottom:1rem;">
          <div class="panel-title">MISSION BRIEFING</div>
          <div style="font-family:'Exo 2',sans-serif;font-size:0.82rem;color:#a8cce0;line-height:1.8;">
            You are operating as an AI content moderation system for a social media platform
            under heavy load. Posts are incoming with varying toxicity levels, false signals,
            and chaos-injected metadata. Your goal: make accurate moderation decisions before
            the queue overwhelms the system.
            <br><br>
            <span style="color:#ffaa00;font-family:'Share Tech Mono',monospace;font-size:0.7rem;">
            ⚑ Higher noise levels corrupt incoming signals — trust nothing blindly.
            </span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">MISSION PARAMETERS</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            task_level = st.selectbox(
                "THREAT LEVEL",
                ["easy", "medium", "hard"],
                index=["easy","medium","hard"].index(cfg["task_level"]),
                key="cfg_task"
            )
            mode = st.selectbox(
                "OPERATOR MODE",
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
            st.markdown('<div class="panel-title">AI NEURAL LINK CONFIG</div>', unsafe_allow_html=True)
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
        if st.button("⚡  INITIATE MISSION", use_container_width=True, key="start_btn"):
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
          <div class="panel-title">ACTION CODEX</div>
        """, unsafe_allow_html=True)

        actions = [
            ("✓  ALLOW",      "#00ff88", "Safe content. No violation detected."),
            ("✕  REMOVE",     "#ff3366", "Clear violation. Immediate takedown."),
            ("⚑  FACT_CHECK", "#ffaa00", "Misleading. Route to fact-checkers."),
            ("◎  SHADOW_BAN", "#9b5fff", "Suppress quietly. Watch account."),
            ("⚡  ESCALATE",  "#00d4ff", "Ambiguous / severe. Human review."),
        ]
        for label, color, desc in actions:
            st.markdown(f"""
            <div style="display:flex;align-items:flex-start;gap:0.6rem;
                 padding:0.5rem 0;border-bottom:1px solid var(--c-border);">
              <span style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
                   color:{color};min-width:80px;letter-spacing:0.1em;">{label}</span>
              <span style="font-family:'Exo 2',sans-serif;font-size:0.72rem;
                   color:#6a8a9e;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="panel">
          <div class="panel-title">SCORING SYSTEM</div>
          <div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;line-height:2.2;">
            <div style="display:flex;justify-content:space-between;">
              <span style="color:#3a5a72;">PERFECT CALL</span>
              <span style="color:#00ff88;">+0.20 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
              <span style="color:#3a5a72;">ACCEPTABLE</span>
              <span style="color:#ffaa00;">+0.10 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
              <span style="color:#3a5a72;">WRONG CALL</span>
              <span style="color:#ff3366;">−0.10 pts</span>
            </div>
            <div style="display:flex;justify-content:space-between;border-top:1px solid var(--c-border);margin-top:0.3rem;padding-top:0.3rem;">
              <span style="color:#3a5a72;">MAX SCORE</span>
              <span style="color:#00d4ff;">1.00 (100%)</span>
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
          <div class="stat-val" style="color:{score_color};text-shadow:0 0 10px {score_color}88;">
            {score_pct:.0%}
          </div>
          <div class="stat-label">MISSION SCORE</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(make_progress_pips(history, max_steps), unsafe_allow_html=True)
    st.markdown('<div class="hex-divider">─── ◈ ───</div>', unsafe_allow_html=True)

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
                "perfect":    f"⚡ PERFECT CALL — {reward_str} pts — Correct: {correct.upper()}",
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
                    <div style="padding:0.3rem 0.6rem 0.5rem;border-bottom:1px solid rgba(13,42,69,0.5);">
                      <span style="font-family:'Share Tech Mono',monospace;font-size:0.58rem;color:var(--c-glow2);">
                        {action_icon(h['agent_decision'])} {h['agent_decision'].upper()}
                      </span>
                      <span style="font-family:'Share Tech Mono',monospace;font-size:0.58rem;color:var(--c-dim);margin-left:0.5rem;">
                        vs ✓{h['correct_decision'].upper()}
                      </span>
                      <span class="log-reward {rew_cls}" style="float:right;font-family:'Share Tech Mono',monospace;font-size:0.6rem;">
                        {h['reward']:+.2f}
                      </span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown('<div style="font-family:\'Share Tech Mono\',monospace;font-size:0.65rem;color:var(--c-dim);padding:1rem;text-align:center;">AWAITING FIRST DECISION...</div>', unsafe_allow_html=True)

        with tabs[1]:
            st.markdown(f"""
            <div style="font-family:'Share Tech Mono',monospace;font-size:0.62rem;line-height:2;color:var(--c-text);">
              <div style="color:var(--c-dim)">MISSION PARAMETERS</div>
              <div>TASK LEVEL: <span style="color:var(--c-glow)">{cfg['task_level'].upper()}</span></div>
              <div>NOISE INJ:  <span style="color:var(--c-purple)">{cfg['noise_level']:.0%}</span></div>
              <div>QUEUE SIZE: <span style="color:var(--c-warn)">{max_steps}</span></div>
              <div>MODE:       <span style="color:var(--c-ok)">{cfg['mode'].upper()}</span></div>
              <br>
              <div style="color:var(--c-dim)">LIVE METRICS</div>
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
          <div class="panel-title" style="justify-content:center;">MISSION COMPLETE</div>
          <div style="font-family:'Orbitron',monospace;font-size:5rem;font-weight:900;
               color:{rank_color};text-shadow:0 0 30px {rank_color};line-height:1;
               margin:1rem 0;">
            {rank}
          </div>
          <div style="font-family:'Orbitron',monospace;font-size:2rem;font-weight:700;
               color:{score_color};text-shadow:0 0 15px {score_color}88;">
            {score_pct:.0%}
          </div>
          <div style="font-family:'Share Tech Mono',monospace;font-size:0.55rem;
               color:var(--c-dim);letter-spacing:0.3em;margin-top:0.3rem;">
            MISSION SCORE
          </div>
          <div style="margin-top:1.5rem;font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:var(--c-text);">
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
          <div class="panel-title">PERFORMANCE BREAKDOWN</div>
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
        st.markdown('<div class="panel-title">DECISION DISTRIBUTION</div>', unsafe_allow_html=True)
        colors = {"allow":"#00ff88","remove":"#ff3366","fact_check":"#ffaa00",
                  "shadow_ban":"#9b5fff","escalate":"#00d4ff"}
        for action_name, count in sorted(decision_counts.items(), key=lambda x:-x[1]):
            pct = count / len(history) if history else 0
            c = colors.get(action_name, "#3a5a72")
            st.markdown(f"""
            <div style="margin-bottom:0.4rem;">
              <div style="display:flex;justify-content:space-between;
                   font-family:'Share Tech Mono',monospace;font-size:0.6rem;margin-bottom:0.2rem;">
                <span style="color:{c}">{action_name.upper()}</span>
                <span style="color:var(--c-dim)">{count}x</span>
              </div>
              <div style="height:3px;background:rgba(255,255,255,0.05);border-radius:2px;">
                <div style="height:100%;width:{pct*100:.0f}%;background:{c};border-radius:2px;
                     box-shadow:0 0 4px {c}88;"></div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_log:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">FULL MISSION LOG</div>', unsafe_allow_html=True)
        for h in history:
            rew_cls = "reward-pos" if h["reward"] >= 0 else "reward-neg"
            st.markdown(f"""
            <div class="log-entry">
              <span class="log-step">#{h['step']:02d}</span>
              {make_badge(h['outcome'])}
              <span class="log-content">{h['content_preview']}</span>
              <span class="log-reward {rew_cls}" style="font-family:'Share Tech Mono',monospace;font-size:0.6rem;">
                {h['reward']:+.2f}
              </span>
            </div>
            <div style="padding:0.3rem 0.6rem 0.5rem;border-bottom:1px solid rgba(13,42,69,0.3);">
              <span style="font-family:'Share Tech Mono',monospace;font-size:0.58rem;color:var(--c-glow2);">
                AGENT: {h['agent_decision'].upper()}
              </span>
              <span style="font-family:'Share Tech Mono',monospace;font-size:0.58rem;color:var(--c-ok);margin-left:0.5rem;">
                ✓ {h['correct_decision'].upper()}
              </span>
              <div style="font-family:'Exo 2',sans-serif;font-size:0.68rem;color:var(--c-dim);
                   margin-top:0.2rem;font-style:italic;">
                {h.get('reasoning','')[:80]}{'...' if len(h.get('reasoning','')) > 80 else ''}
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
