# ═══════════════════════════════════════════════════════════
# components.py — Reusable UI Components
# ═══════════════════════════════════════════════════════════
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime

# ══════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════
def render_sidebar():
    with st.sidebar:
        # ── Logo ──
        st.markdown("""
        <div style="text-align:center; padding: 1rem 0 1.5rem;">
            <div style="font-size:2.5rem; margin-bottom:0.3rem;">🤖</div>
            <div style="font-family:'Space Grotesk',sans-serif;
                        font-weight:800; font-size:1.05rem;
                        background:linear-gradient(135deg,#3b82f6,#8b5cf6);
                        -webkit-background-clip:text;
                        -webkit-text-fill-color:transparent;
                        background-clip:text;">
                AI Mock
            </div>
            <div style="font-size:0.72rem; color:#475569;
                        font-weight:500; letter-spacing:0.08em;
                        text-transform:uppercase; margin-top:0.1rem;">
                Interviewer
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<hr style='border-color:rgba(255,255,255,0.08);margin:0 0 1rem;'>",
                    unsafe_allow_html=True)

        # ── Navigation ──
        pages = [
            ("🏠", "Home",          "home"),
            ("⚙️", "Setup",         "setup"),
            ("🎤", "Interview",     "interview"),
            ("📊", "Results",       "results"),
            ("📋", "History",       "history"),
            ("ℹ️", "About",         "about"),
            ("🔧", "Settings",      "settings"),
        ]

        current = st.session_state.get("page", "home")

        for icon, label, key in pages:
            is_active = current == key
            style = """
                background:rgba(59,130,246,0.15);
                color:#3b82f6;
                border:1px solid rgba(59,130,246,0.25);
            """ if is_active else ""

            if st.button(
                f"{icon}  {label}",
                key=f"nav_{key}",
                use_container_width=True,
            ):
                st.session_state.page = key
                st.rerun()

        st.markdown("<hr style='border-color:rgba(255,255,255,0.08);margin:1rem 0;'>",
                    unsafe_allow_html=True)

        # ── Session Info ──
        if st.session_state.get("candidate_name"):
            st.markdown(f"""
            <div style="background:rgba(59,130,246,0.08);
                        border:1px solid rgba(59,130,246,0.2);
                        border-radius:10px; padding:0.9rem 1rem;
                        margin-bottom:0.75rem;">
                <div style="font-size:0.72rem; color:#475569;
                            text-transform:uppercase; letter-spacing:0.08em;
                            font-weight:600; margin-bottom:0.4rem;">
                    Active Session
                </div>
                <div style="font-weight:700; font-size:0.92rem;
                            color:#f8fafc; margin-bottom:0.2rem;">
                    👤 {st.session_state.candidate_name}
                </div>
                <div style="font-size:0.8rem; color:#94a3b8;">
                    💼 {st.session_state.get('job_title','—')}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Interview Progress ──
        questions  = st.session_state.get("questions", [])
        current_q  = st.session_state.get("current_question_index", 0)

        if questions:
            progress = current_q / len(questions)
            st.markdown(f"""
            <div style="margin-bottom:0.5rem;">
                <div style="font-size:0.75rem; color:#475569;
                            font-weight:600; margin-bottom:0.4rem;">
                    INTERVIEW PROGRESS
                </div>
                <div style="font-size:0.85rem; color:#94a3b8;">
                    Question {current_q} of {len(questions)}
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(progress)

        # ── Footer ──
        st.markdown("""
        <div style="position:fixed; bottom:1rem; left:0; width:260px;
                    text-align:center;">
            <div style="font-size:0.72rem; color:#1e293b;">
                Made By Imtiaz . 2026
            </div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════
# PAGE HEADER
# ══════════════════════════════════════
def page_header(title, subtitle="", icon=""):
    st.markdown(f"""
    <div class="fade-in-up" style="margin-bottom:2rem;">
        <div style="font-size:0.78rem; color:#3b82f6; font-weight:700;
                    text-transform:uppercase; letter-spacing:0.1em;
                    margin-bottom:0.5rem;">
            {icon}  AI Mock Interview Simulator
        </div>
        <h1 style="font-family:'Space Grotesk',sans-serif;
                   font-size:clamp(1.6rem,3vw,2.4rem);
                   font-weight:800; margin:0 0 0.5rem;
                   background:linear-gradient(135deg,#f8fafc,#94a3b8);
                   -webkit-background-clip:text;
                   -webkit-text-fill-color:transparent;
                   background-clip:text; line-height:1.2;">
            {title}
        </h1>
        <p style="color:#94a3b8; font-size:1rem; margin:0; line-height:1.6;">
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# FEATURE CARD
# ══════════════════════════════════════
def feature_card(icon, title, desc, color="#3b82f6"):
    st.markdown(f"""
    <div class="feature-card" style="border-color:rgba(255,255,255,0.06);">
        <div style="font-size:2rem; margin-bottom:0.7rem;
                    filter:drop-shadow(0 0 8px {color}66);">
            {icon}
        </div>
        <div style="font-weight:700; font-size:0.9rem;
                    color:#f8fafc; margin-bottom:0.35rem;">
            {title}
        </div>
        <div style="font-size:0.8rem; color:#64748b; line-height:1.5;">
            {desc}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# STAT CARD
# ══════════════════════════════════════
def stat_card(number, label, icon="", color="#3b82f6"):
    st.markdown(f"""
    <div class="stat-card">
        <div style="font-size:1.4rem; margin-bottom:0.3rem;">{icon}</div>
        <div style="font-family:'Space Grotesk',sans-serif;
                    font-size:1.8rem; font-weight:800;
                    background:linear-gradient(135deg,{color},{color}99);
                    -webkit-background-clip:text;
                    -webkit-text-fill-color:transparent;
                    background-clip:text;">
            {number}
        </div>
        <div style="font-size:0.78rem; color:#475569;
                    font-weight:500; margin-top:0.2rem;">
            {label}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# SCORE BADGE
# ══════════════════════════════════════
def score_badge(score):
    if score >= 80:
        cls, label = "badge-green",  "Excellent"
    elif score >= 65:
        cls, label = "badge-blue",   "Good"
    elif score >= 50:
        cls, label = "badge-yellow", "Average"
    elif score >= 35:
        cls, label = "badge-red",    "Below Avg"
    else:
        cls, label = "badge-red",    "Poor"

    st.markdown(
        f'<span class="score-badge {cls}">{label}</span>',
        unsafe_allow_html=True
    )

# ══════════════════════════════════════
# GRADE BADGE
# ══════════════════════════════════════
def grade_badge(grade):
    colors_map = {
        "A": ("#10b981", "rgba(16,185,129,0.15)"),
        "B": ("#3b82f6", "rgba(59,130,246,0.15)"),
        "C": ("#f59e0b", "rgba(245,158,11,0.15)"),
        "D": ("#f97316", "rgba(249,115,22,0.15)"),
        "F": ("#ef4444", "rgba(239,68,68,0.15)"),
    }
    letter = grade[0] if grade else "F"
    color, bg = colors_map.get(letter, ("#ef4444", "rgba(239,68,68,0.15)"))

    st.markdown(f"""
    <div style="text-align:center; padding:1rem;">
        <div style="font-family:'Space Grotesk',sans-serif;
                    font-size:3.5rem; font-weight:900;
                    color:{color};
                    background:{bg};
                    border:2px solid {color}44;
                    border-radius:16px;
                    padding:0.5rem 1.5rem;
                    display:inline-block;
                    box-shadow:0 0 30px {color}33;">
            {letter}
        </div>
        <div style="font-size:0.85rem; color:#94a3b8;
                    margin-top:0.5rem; font-weight:500;">
            {grade}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# RECORDING INDICATOR
# ══════════════════════════════════════
def recording_indicator(is_recording=True):
    if is_recording:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:0.5rem;
                    justify-content:center; padding:0.5rem;">
            <span class="rec-dot"></span>
            <span class="rec-label">RECORDING</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:0.5rem;
                    justify-content:center; padding:0.5rem;">
            <span style="width:12px;height:12px;background:#475569;
                         border-radius:50%;display:inline-block;"></span>
            <span style="color:#475569;font-weight:700;font-size:0.9rem;">
                READY
            </span>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════
# QUESTION DISPLAY CARD
# ══════════════════════════════════════
def question_card(question_num, total, question_text):
    st.markdown(f"""
    <div class="question-card fade-in-up">
        <div class="question-number">
            ❓ Question {question_num} of {total}
        </div>
        <div class="question-text">{question_text}</div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# TIMER DISPLAY
# ══════════════════════════════════════
def timer_display(seconds_remaining, total=30):
    warning = seconds_remaining <= 10
    cls     = "timer-display warning" if warning else "timer-display"
    color   = "#ef4444" if warning else "#3b82f6"

    st.markdown(f"""
    <div style="text-align:center; padding:0.5rem;">
        <div class="{cls}">{seconds_remaining:02d}s</div>
        <div style="font-size:0.78rem; color:#475569;
                    margin-top:0.3rem;">seconds remaining</div>
    </div>
    """, unsafe_allow_html=True)

    progress_val = seconds_remaining / total
    st.progress(progress_val)

# ══════════════════════════════════════
# EMOTION BADGE DISPLAY
# ══════════════════════════════════════
def emotion_badge(emotion):
    emotion_map = {
        "Happy"  : ("😊", "emotion-happy",   "Happy"),
        "Neutral": ("😐", "emotion-neutral",  "Neutral"),
        "Nervous": ("😰", "emotion-nervous",  "Nervous"),
        "Tired"  : ("😴", "emotion-tired",    "Tired"),
        "No Face": ("👤", "emotion-neutral",  "No Face"),
    }
    icon, cls, label = emotion_map.get(
        emotion, ("😐", "emotion-neutral", emotion)
    )

    st.markdown(f"""
    <div style="text-align:center;">
        <span class="score-badge {cls}"
              style="font-size:0.85rem; padding:0.4rem 1rem;">
            {icon} {label}
        </span>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# TRANSCRIPT BOX
# ══════════════════════════════════════
def transcript_box(text="", placeholder="Your answer will appear here..."):
    display = text if text else placeholder
    style   = "color:#94a3b8;" if not text else "color:#f8fafc;"

    st.markdown(f"""
    <div class="transcript-box" style="{style}">
        {display}
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# SCORE GAUGE CHART
# ══════════════════════════════════════
def score_gauge(score, title="Score", height=200):
    color = (
        "#10b981" if score >= 75 else
        "#f59e0b" if score >= 50 else
        "#ef4444"
    )

    fig = go.Figure(go.Indicator(
        mode  = "gauge+number",
        value = score,
        domain= {"x": [0,1], "y": [0,1]},
        title = {"text": title, "font": {"color": "#94a3b8", "size": 13}},
        number= {"font": {"color": color, "size": 32,
                          "family": "Space Grotesk"}},
        gauge = {
            "axis"      : {"range": [0, 100],
                           "tickcolor": "#475569",
                           "tickwidth": 1},
            "bar"       : {"color": color, "thickness": 0.25},
            "bgcolor"   : "rgba(255,255,255,0.04)",
            "bordercolor": "rgba(255,255,255,0.08)",
            "steps"     : [
                {"range": [0,  35], "color": "rgba(239,68,68,0.1)"},
                {"range": [35, 65], "color": "rgba(245,158,11,0.1)"},
                {"range": [65,100], "color": "rgba(16,185,129,0.1)"},
            ],
            "threshold" : {
                "line" : {"color": color, "width": 3},
                "thickness": 0.8,
                "value": score,
            },
        }
    ))

    fig.update_layout(
        height     = height,
        margin     = dict(t=40, b=10, l=20, r=20),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
        font          = {"color": "#94a3b8"},
    )
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════
# SCORES BAR CHART
# ══════════════════════════════════════
def scores_bar_chart(per_question_data):
    if not per_question_data:
        return

    labels    = [f"Q{i+1}" for i in range(len(per_question_data))]
    nlp_scores = [q.get("nlp_score", 0)   for q in per_question_data]
    emo_scores = [q.get("emotion_score",0) for q in per_question_data]
    conf_scores= [
        q.get("confidence", {}).get("confidence_score", 0)
        for q in per_question_data
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="NLP Score", x=labels, y=nlp_scores,
        marker_color="#3b82f6",
        marker_line_width=0,
    ))
    fig.add_trace(go.Bar(
        name="Emotion Score", x=labels, y=emo_scores,
        marker_color="#10b981",
        marker_line_width=0,
    ))
    fig.add_trace(go.Bar(
        name="Confidence", x=labels, y=conf_scores,
        marker_color="#8b5cf6",
        marker_line_width=0,
    ))

    fig.update_layout(
        barmode      = "group",
        paper_bgcolor= "rgba(0,0,0,0)",
        plot_bgcolor = "rgba(0,0,0,0)",
        font         = {"color": "#94a3b8", "family": "Inter"},
        legend       = {"bgcolor": "rgba(0,0,0,0)",
                        "font": {"color": "#94a3b8"}},
        xaxis        = {"gridcolor": "rgba(255,255,255,0.05)",
                        "tickcolor": "#475569"},
        yaxis        = {"gridcolor": "rgba(255,255,255,0.05)",
                        "tickcolor": "#475569",
                        "range": [0, 100]},
        margin       = dict(t=20, b=20, l=20, r=20),
        height       = 280,
        bargap       = 0.2,
        bargroupgap  = 0.08,
    )
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════
# EMOTION PIE CHART
# ══════════════════════════════════════
def emotion_pie_chart(emotion_summary, title="Emotion Distribution"):
    if not emotion_summary:
        return

    emotion_colors = {
        "Happy"  : "#10b981",
        "Neutral": "#3b82f6",
        "Tired"  : "#f59e0b",
        "Nervous": "#ef4444",
        "No Face": "#475569",
    }

    labels = list(emotion_summary.keys())
    values = list(emotion_summary.values())
    clrs   = [emotion_colors.get(l, "#94a3b8") for l in labels]

    fig = go.Figure(go.Pie(
        labels       = labels,
        values       = values,
        hole         = 0.55,
        marker       = {"colors": clrs,
                        "line": {"color": "#0b1120", "width": 2}},
        textinfo     = "label+percent",
        textfont     = {"color": "#f8fafc", "size": 11},
        hovertemplate= "<b>%{label}</b><br>%{value:.1f}%<extra></extra>",
    ))

    fig.update_layout(
        title        = {"text": title, "font": {"color": "#94a3b8", "size": 13}},
        paper_bgcolor= "rgba(0,0,0,0)",
        plot_bgcolor = "rgba(0,0,0,0)",
        font         = {"color": "#94a3b8"},
        legend       = {"bgcolor": "rgba(0,0,0,0)",
                        "font": {"color": "#94a3b8", "size": 10}},
        margin       = dict(t=40, b=10, l=10, r=10),
        height       = 260,
        showlegend   = True,
    )
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════
# RADAR CHART
# ══════════════════════════════════════
def radar_chart(scores_dict, title="Performance Radar"):
    categories = list(scores_dict.keys())
    values     = list(scores_dict.values())
    values    += [values[0]]
    categories+= [categories[0]]

    fig = go.Figure(go.Scatterpolar(
        r     = values,
        theta = categories,
        fill  = "toself",
        fillcolor = "rgba(59,130,246,0.15)",
        line  = {"color": "#3b82f6", "width": 2},
        marker= {"color": "#3b82f6", "size": 6},
    ))

    fig.update_layout(
        polar = {
            "bgcolor": "rgba(255,255,255,0.02)",
            "radialaxis": {
                "visible" : True,
                "range"   : [0, 100],
                "gridcolor": "rgba(255,255,255,0.08)",
                "tickcolor": "#475569",
                "tickfont" : {"color": "#475569", "size": 9},
            },
            "angularaxis": {
                "gridcolor": "rgba(255,255,255,0.08)",
                "tickcolor": "#475569",
                "tickfont" : {"color": "#94a3b8", "size": 10},
            },
        },
        paper_bgcolor = "rgba(0,0,0,0)",
        font          = {"color": "#94a3b8"},
        title         = {"text": title,
                         "font": {"color": "#94a3b8", "size": 13}},
        margin        = dict(t=60, b=20, l=40, r=40),
        height        = 280,
        showlegend    = False,
    )
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════
# TIPS CARD
# ══════════════════════════════════════
def tips_card(tips, title="Tips", icon="💡", color="#f59e0b"):
    tips_html = "".join([
        f"""<div style="display:flex;align-items:flex-start;
                        gap:0.6rem;padding:0.4rem 0;
                        border-bottom:1px solid rgba(255,255,255,0.05);">
                <span style="color:{color};font-size:0.85rem;
                             margin-top:0.1rem;">●</span>
                <span style="font-size:0.88rem;color:#94a3b8;
                             line-height:1.5;">{tip}</span>
            </div>"""
        for tip in tips
    ])

    st.markdown(f"""
    <div class="glass-card" style="border-color:rgba(255,255,255,0.06);">
        <div style="font-weight:700; font-size:0.9rem;
                    color:#f8fafc; margin-bottom:0.8rem;">
            {icon} {title}
        </div>
        {tips_html}
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# STRENGTH / IMPROVEMENT CARDS
# ══════════════════════════════════════
def strengths_improvements(strengths, improvements):
    col1, col2 = st.columns(2)

    with col1:
        items = "".join([
            f'<div style="display:flex;align-items:flex-start;gap:0.5rem;'
            f'padding:0.35rem 0;">'
            f'<span style="color:#10b981;font-weight:700;">✓</span>'
            f'<span style="font-size:0.85rem;color:#94a3b8;">{s}</span>'
            f'</div>'
            for s in (strengths or ["N/A"])
        ])
        st.markdown(f"""
        <div class="glass-card" style="border-color:rgba(16,185,129,0.2);">
            <div style="font-weight:700;font-size:0.88rem;
                        color:#10b981;margin-bottom:0.7rem;">
                ✅ Strengths
            </div>
            {items}
        </div>
        """, unsafe_allow_html=True)

    with col2:
        items = "".join([
            f'<div style="display:flex;align-items:flex-start;gap:0.5rem;'
            f'padding:0.35rem 0;">'
            f'<span style="color:#ef4444;font-weight:700;">✗</span>'
            f'<span style="font-size:0.85rem;color:#94a3b8;">{m}</span>'
            f'</div>'
            for m in (improvements or ["N/A"])
        ])
        st.markdown(f"""
        <div class="glass-card" style="border-color:rgba(239,68,68,0.2);">
            <div style="font-weight:700;font-size:0.88rem;
                        color:#ef4444;margin-bottom:0.7rem;">
                ⚠️ Improve
            </div>
            {items}
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════
# DIVIDER WITH LABEL
# ══════════════════════════════════════
def labeled_divider(text=""):
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:1rem;margin:1.5rem 0;">
        <div style="flex:1;height:1px;background:rgba(255,255,255,0.06);"></div>
        <div style="font-size:0.78rem;color:#475569;font-weight:600;
                    text-transform:uppercase;letter-spacing:0.08em;
                    white-space:nowrap;">
            {text}
        </div>
        <div style="flex:1;height:1px;background:rgba(255,255,255,0.06);"></div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# STEP PROGRESS TRACKER
# ══════════════════════════════════════
def step_tracker(steps, current_step):
    cols = st.columns(len(steps))
    for i, (col, step) in enumerate(zip(cols, steps)):
        with col:
            done    = i < current_step
            active  = i == current_step
            color   = "#10b981" if done else "#3b82f6" if active else "#1e293b"
            border  = "#10b981" if done else "#3b82f6" if active else "#334155"
            icon    = "✓" if done else str(i + 1)

            st.markdown(f"""
            <div style="text-align:center;">
                <div style="width:36px;height:36px;border-radius:50%;
                            background:{color};border:2px solid {border};
                            display:flex;align-items:center;
                            justify-content:center;margin:0 auto 0.4rem;
                            font-weight:700;font-size:0.85rem;color:white;">
                    {icon}
                </div>
                <div style="font-size:0.72rem;
                            color:{'#f8fafc' if active or done else '#475569'};
                            font-weight:{'600' if active else '400'};">
                    {step}
                </div>
            </div>
            """, unsafe_allow_html=True)

# ══════════════════════════════════════
# AI AVATAR
# ══════════════════════════════════════
def ai_avatar(speaking=False, thinking=False):
    pulse = "glow-pulse" if speaking else ""
    icon  = "🤔" if thinking else "🤖"
    label = "Thinking..." if thinking else "Speaking..." if speaking else "Ready"
    color = "#f59e0b" if thinking else "#3b82f6"

    st.markdown(f"""
    <div style="text-align:center; padding:1.2rem;">
        <div class="{pulse}" style="
            width:90px; height:90px;
            border-radius:50%;
            background:linear-gradient(135deg,
                rgba(59,130,246,0.2),
                rgba(139,92,246,0.2));
            border:2px solid {color}44;
            display:flex; align-items:center;
            justify-content:center;
            margin:0 auto 0.8rem;
            font-size:2.8rem;">
            {icon}
        </div>
        <div style="font-size:0.78rem; color:#475569;
                    font-weight:600; text-transform:uppercase;
                    letter-spacing:0.08em;">
            AI Interviewer
        </div>
        <div style="font-size:0.82rem; color:{color};
                    font-weight:500; margin-top:0.2rem;">
            {label}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# HISTORY CARD
# ══════════════════════════════════════
def history_card(date, job_title, score, grade, num_questions):
    color_map = {
        "A": "#10b981", "B": "#3b82f6",
        "C": "#f59e0b", "D": "#f97316", "F": "#ef4444"
    }
    letter = grade[0] if grade else "F"
    color  = color_map.get(letter, "#ef4444")

    st.markdown(f"""
    <div class="history-card">
        <div style="display:flex; justify-content:space-between;
                    align-items:center;">
            <div>
                <div style="font-weight:700; font-size:0.95rem;
                            color:#f8fafc; margin-bottom:0.25rem;">
                    💼 {job_title}
                </div>
                <div style="font-size:0.8rem; color:#475569;">
                    📅 {date} &nbsp;|&nbsp; ❓ {num_questions} Questions
                </div>
            </div>
            <div style="text-align:right;">
                <div style="font-family:'Space Grotesk',sans-serif;
                            font-size:1.5rem; font-weight:800;
                            color:{color};">
                    {score}
                </div>
                <div style="font-size:0.72rem; color:#475569;
                            font-weight:600;">
                    Grade {letter}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════
# LOADING SPINNER OVERLAY
# ══════════════════════════════════════
def loading_message(message="Processing..."):
    st.markdown(f"""
    <div style="text-align:center; padding:2rem;">
        <div style="font-size:2rem; margin-bottom:0.8rem;
                    animation:float 2s ease-in-out infinite;">
            ⚡
        </div>
        <div style="font-size:0.95rem; color:#94a3b8;
                    font-weight:500;">
            {message}
        </div>
    </div>
    """, unsafe_allow_html=True)