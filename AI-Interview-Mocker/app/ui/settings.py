# ═══════════════════════════════════════════════════════════
# settings.py — Settings Page (Redesigned UI)
# ═══════════════════════════════════════════════════════════
import streamlit as st
import os
import sys
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import page_header, labeled_divider

# ══════════════════════════════════════
# LOAD / SAVE SETTINGS
# ══════════════════════════════════════
SETTINGS_FILE = "reports/settings.json"

def load_settings():
    defaults = {
        "answer_duration"   : 30,
        "num_questions"     : 3,
        "language"          : "en-US",
        "camera_index"      : 0,
        "audio_rate"        : 44100,
        "chunk_size"        : 8,
        "groq_model"        : "llama-3.3-70b-versatile",
        "show_emotion"      : True,
        "show_timer"        : True,
        "show_transcription": True,
        "auto_next"         : False,
        "save_video"        : True,
        "save_audio"        : True,
        "theme"             : "Dark",
    }
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                saved = json.load(f)
                defaults.update(saved)
    except:
        pass
    return defaults

def save_settings(settings):
    os.makedirs("reports", exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=4)

# ══════════════════════════════════════
# RENDER SETTINGS PAGE
# ══════════════════════════════════════
def render_settings():

    # ══════════════════════════════════════════════════════
    # INJECT STYLES
    # ══════════════════════════════════════════════════════
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

    :root {
        --blue:   #4f8ef7;
        --indigo: #7c5cfc;
        --teal:   #0fd9b4;
        --rose:   #f7567c;
        --amber:  #fbbf24;
        --green:  #10b981;
        --red:    #ef4444;

        --bg-0:    #080c14;
        --bg-1:    #0e1420;
        --surface: rgba(255,255,255,0.04);
        --surface-hover: rgba(255,255,255,0.07);
        --border:  rgba(255,255,255,0.07);
        --border-light: rgba(255,255,255,0.12);

        --text-primary:   #f0f4ff;
        --text-secondary: #7b8eb8;
        --text-muted:     #3d4f72;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
        background-color: var(--bg-0) !important;
        color: var(--text-primary) !important;
    }

    /* ── page header ── */
    .pg-header {
        padding: 2rem 0 1.5rem;
        border-bottom: 1px solid var(--border);
        margin-bottom: 1.8rem;
    }
    .pg-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(79,142,247,0.1);
        border: 1px solid rgba(79,142,247,0.22);
        border-radius: 100px;
        padding: 0.25rem 0.85rem;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: var(--blue);
        margin-bottom: 0.9rem;
    }
    .pg-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.9rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: var(--text-primary);
        margin-bottom: 0.35rem;
    }
    .pg-sub {
        font-size: 0.88rem;
        color: var(--text-secondary);
        font-weight: 300;
    }

    /* ── section label ── */
    .section-label {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin: 1.2rem 0 1.2rem;
    }
    .section-label span {
        font-family: 'Syne', sans-serif;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--text-muted);
        white-space: nowrap;
    }
    .section-label::before, .section-label::after {
        content: ""; flex: 1;
        height: 1px; background: var(--border);
    }

    /* ── glass panel ── */
    .s-panel {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.5rem 1.4rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(12px);
        transition: border-color 0.2s;
    }
    .s-panel:hover { border-color: var(--border-light); }

    .s-panel-title {
        font-family: 'Syne', sans-serif;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* ── info badge ── */
    .info-badge {
        border-radius: 12px;
        padding: 0.75rem 1rem;
        font-size: 0.8rem;
        margin-top: 0.8rem;
        display: flex;
        align-items: flex-start;
        gap: 0.6rem;
    }
    .info-badge-icon { font-size: 0.9rem; margin-top: 0.05rem; flex-shrink: 0; }
    .info-badge-text { color: #94a3b8; line-height: 1.5; }

    /* ── storage row ── */
    .stor-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.6rem 0;
        border-bottom: 1px solid var(--border);
    }
    .stor-row:last-child { border-bottom: none; }
    .stor-label { font-size: 0.82rem; color: var(--text-secondary); font-weight: 400; }
    .stor-value { font-size: 0.78rem; color: var(--text-muted); }
    .stor-badge {
        font-size: 0.68rem;
        font-weight: 700;
        padding: 0.2rem 0.55rem;
        border-radius: 100px;
        letter-spacing: 0.04em;
    }

    /* ── model info card ── */
    .model-card {
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        margin-top: 1rem;
        border: 1px solid;
    }
    .model-card-title {
        font-family: 'Syne', sans-serif;
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }
    .model-card-desc {
        font-size: 0.79rem;
        color: #94a3b8;
        line-height: 1.5;
        font-weight: 300;
    }

    /* ── api status ── */
    .api-status {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        padding: 0.8rem 1rem;
        border-radius: 12px;
        border: 1px solid;
        font-size: 0.82rem;
        font-weight: 500;
        margin-bottom: 0.6rem;
    }
    .api-dot {
        width: 8px; height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
    }

    /* ── Streamlit overrides ── */

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: 0.3rem !important;
        gap: 0.2rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 10px !important;
        color: var(--text-muted) !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        padding: 0.5rem 1rem !important;
        transition: all 0.2s !important;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--blue), var(--indigo)) !important;
        color: #fff !important;
        box-shadow: 0 4px 14px rgba(79,142,247,0.35) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none !important; }
    .stTabs [data-baseweb="tab-border"]    { display: none !important; }

    /* Select boxes */
    .stSelectbox > div > div,
    .stSelectbox [data-baseweb="select"] > div {
        background: var(--bg-1) !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 10px !important;
        color: var(--text-primary) !important;
    }

    /* Sliders */
    .stSlider [data-baseweb="slider"] {
        padding-top: 0.5rem !important;
    }
    .stSlider [data-testid="stThumbValue"] {
        background: var(--blue) !important;
        border-radius: 6px !important;
        color: #fff !important;
        font-size: 0.75rem !important;
    }

    /* Toggle */
    .stToggle label { color: var(--text-secondary) !important; font-size: 0.85rem !important; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--blue), var(--indigo)) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        letter-spacing: 0.02em !important;
        padding: 0.6rem 1.2rem !important;
        transition: opacity 0.2s, transform 0.15s !important;
        box-shadow: 0 4px 18px rgba(79,142,247,0.28) !important;
    }
    .stButton > button:hover {
        opacity: 0.88 !important;
        transform: translateY(-1px) !important;
    }

    /* Danger buttons (clear data) */
    [data-testid="column"]:first-child .stButton > button {
        background: rgba(239,68,68,0.12) !important;
        border: 1px solid rgba(239,68,68,0.25) !important;
        color: #fca5a5 !important;
        box-shadow: none !important;
    }
    [data-testid="column"]:first-child .stButton > button:hover {
        background: rgba(239,68,68,0.22) !important;
    }

    /* Metrics */
    [data-testid="metric-container"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
    }
    [data-testid="metric-container"] label {
        color: var(--text-muted) !important;
        font-size: 0.75rem !important;
        font-family: 'Syne', sans-serif !important;
        letter-spacing: 0.06em !important;
        text-transform: uppercase !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-family: 'Syne', sans-serif !important;
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        color: var(--text-primary) !important;
    }

    /* Alerts */
    .stAlert {
        background: rgba(251,191,36,0.07) !important;
        border: 1px solid rgba(251,191,36,0.2) !important;
        border-radius: 12px !important;
        color: #fde68a !important;
        font-size: 0.82rem !important;
    }
    .stSuccess {
        background: rgba(16,185,129,0.07) !important;
        border: 1px solid rgba(16,185,129,0.2) !important;
        border-radius: 12px !important;
        color: #6ee7b7 !important;
        font-size: 0.82rem !important;
    }
    .stError {
        background: rgba(239,68,68,0.07) !important;
        border: 1px solid rgba(239,68,68,0.2) !important;
        border-radius: 12px !important;
        color: #fca5a5 !important;
        font-size: 0.82rem !important;
    }

    /* Labels */
    label[data-testid="stWidgetLabel"] p {
        font-size: 0.82rem !important;
        color: var(--text-secondary) !important;
        font-weight: 400 !important;
        margin-bottom: 0.3rem !important;
    }

    /* hide Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem !important; max-width: 1080px; }
    </style>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════
    # PAGE HEADER
    # ══════════════════════════════════════
    st.markdown("""
    <div class="pg-header">
        <div class="pg-eyebrow">🔧 Configuration</div>
        <div class="pg-title">Settings</div>
        <div class="pg-sub">Customize your interview experience and system preferences.</div>
    </div>
    """, unsafe_allow_html=True)

    settings = load_settings()

    # ══════════════════════════════════════
    # TABS
    # ══════════════════════════════════════
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎤  Interview",
        "📷  Camera & Audio",
        "🤖  AI Model",
        "🗂️  Data & Storage",
    ])

    # ══════════════════════════════════════
    # TAB 1 — INTERVIEW SETTINGS
    # ══════════════════════════════════════
    with tab1:
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2, gap="medium")

        with col1:
            st.markdown("""
            <div class="s-panel">
                <div class="s-panel-title" style="color:#4f8ef7;">
                    ⏱️ Timing
                </div>
            </div>
            """, unsafe_allow_html=True)

            # We render controls outside the HTML div (Streamlit limitation)
            with st.container():
                st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                            '<div class="s-panel-title" style="color:#4f8ef7;">⏱️ Timing</div>',
                            unsafe_allow_html=True)

                settings["answer_duration"] = st.select_slider(
                    "Answer Duration (seconds)",
                    options=[15, 20, 30, 45, 60, 90],
                    value=settings.get("answer_duration", 30),
                    help="How long the candidate has to answer each question"
                )
                settings["num_questions"] = st.select_slider(
                    "Default Number of Questions",
                    options=[3, 5, 7, 10],
                    value=settings.get("num_questions", 3),
                    help="Default questions per interview session"
                )
                st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            with st.container():
                st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                            '<div class="s-panel-title" style="color:#0fd9b4;">🖥️ Display Options</div>',
                            unsafe_allow_html=True)

                settings["show_emotion"] = st.toggle(
                    "Show Emotion Detection",
                    value=settings.get("show_emotion", True),
                    help="Display emotion label on webcam feed"
                )
                settings["show_timer"] = st.toggle(
                    "Show Timer",
                    value=settings.get("show_timer", True),
                    help="Show countdown timer during recording"
                )
                settings["show_transcription"] = st.toggle(
                    "Show Live Transcription",
                    value=settings.get("show_transcription", True),
                    help="Display transcribed text after recording"
                )
                settings["auto_next"] = st.toggle(
                    "Auto Next Question",
                    value=settings.get("auto_next", False),
                    help="Automatically move to next question after evaluation"
                )
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""<div class="section-label"><span>Language</span></div>""",
                    unsafe_allow_html=True)

        with st.container():
            st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;">'
                        '<div class="s-panel-title" style="color:#7c5cfc;">🌐 Speech Recognition Language</div>',
                        unsafe_allow_html=True)

            lang_options = {
                "English (US)": "en-US",
                "English (UK)": "en-GB",
                "English (AU)": "en-AU",
            }
            current_lang = next(
                (k for k, v in lang_options.items()
                 if v == settings.get("language", "en-US")),
                "English (US)"
            )
            selected_lang = st.selectbox(
                "Language",
                list(lang_options.keys()),
                index=list(lang_options.keys()).index(current_lang),
                help="Language for Google Speech Recognition",
                label_visibility="collapsed"
            )
            settings["language"] = lang_options[selected_lang]

            st.markdown("""
            <div class="info-badge" style="background:rgba(124,92,252,0.07);border:1px solid rgba(124,92,252,0.15);">
                <span class="info-badge-icon">💡</span>
                <span class="info-badge-text">
                    For best results use English. Speak clearly and at a moderate pace.
                </span>
            </div>
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════
    # TAB 2 — CAMERA & AUDIO
    # ══════════════════════════════════════
    with tab2:
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2, gap="medium")

        with col1:
            with st.container():
                st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                            '<div class="s-panel-title" style="color:#4f8ef7;">📷 Camera Settings</div>',
                            unsafe_allow_html=True)

                settings["camera_index"] = st.selectbox(
                    "Camera Device",
                    options=[0, 1, 2],
                    index=settings.get("camera_index", 0),
                    format_func=lambda x: f"Camera {x}" + (" (Default)" if x == 0 else ""),
                    help="Select which camera to use"
                )
                settings["save_video"] = st.toggle(
                    "Save Video Recordings",
                    value=settings.get("save_video", True),
                    help="Save interview video to recordings/videos/"
                )

                if st.button("📷  Test Camera", use_container_width=True):
                    import cv2
                    cap = cv2.VideoCapture(settings["camera_index"])
                    if cap.isOpened():
                        ret, frame = cap.read()
                        cap.release()
                        if ret:
                            st.success("✅ Camera working correctly!")
                        else:
                            st.error("❌ Camera opened but no frame.")
                    else:
                        st.error("❌ Cannot open camera. Check connection and permissions.")

                st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            with st.container():
                st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                            '<div class="s-panel-title" style="color:#0fd9b4;">🎙️ Audio Settings</div>',
                            unsafe_allow_html=True)

                rate_options = {
                    "44100 Hz (High Quality)": 44100,
                    "22050 Hz (Medium)"      : 22050,
                    "16000 Hz (Low)"         : 16000,
                }
                current_rate = next(
                    (k for k, v in rate_options.items()
                     if v == settings.get("audio_rate", 44100)),
                    "44100 Hz (High Quality)"
                )
                selected_rate = st.selectbox(
                    "Sample Rate",
                    list(rate_options.keys()),
                    index=list(rate_options.keys()).index(current_rate),
                    help="Higher rate = better quality but larger files"
                )
                settings["audio_rate"] = rate_options[selected_rate]

                chunk_options = {
                    "6 seconds" : 6,
                    "8 seconds" : 8,
                    "10 seconds": 10,
                }
                current_chunk = next(
                    (k for k, v in chunk_options.items()
                     if v == settings.get("chunk_size", 8)),
                    "8 seconds"
                )
                selected_chunk = st.selectbox(
                    "Transcription Chunk Size",
                    list(chunk_options.keys()),
                    index=list(chunk_options.keys()).index(current_chunk),
                    help="Audio chunk size for speech recognition"
                )
                settings["chunk_size"] = chunk_options[selected_chunk]

                settings["save_audio"] = st.toggle(
                    "Save Audio Recordings",
                    value=settings.get("save_audio", True),
                    help="Save interview audio to recordings/audios/"
                )

                if st.button("🎙️  Test Microphone", use_container_width=True):
                    try:
                        import sounddevice as sd
                        devices = sd.query_devices()
                        input_devices = [d for d in devices if d['max_input_channels'] > 0]
                        if input_devices:
                            st.success(f"✅ Found {len(input_devices)} input device(s)!")
                        else:
                            st.error("❌ No microphone found.")
                    except Exception as e:
                        st.error(f"❌ Audio error: {e}")

                st.markdown("</div>", unsafe_allow_html=True)

        # Storage info
        st.markdown("""<div class="section-label"><span>Storage Overview</span></div>""",
                    unsafe_allow_html=True)

        audio_dir = "recordings/audios"
        video_dir = "recordings/videos"
        audio_count = len([f for f in os.listdir(audio_dir) if f.endswith(".wav")]) \
                      if os.path.exists(audio_dir) else 0
        video_count = len([f for f in os.listdir(video_dir) if f.endswith(".avi")]) \
                      if os.path.exists(video_dir) else 0
        reports_count = len([f for f in os.listdir("reports") if f.endswith(".json")]) \
                        if os.path.exists("reports") else 0

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("🎙️ Audio Files", audio_count)
        with c2:
            st.metric("🎥 Video Files", video_count)
        with c3:
            st.metric("📋 Reports", reports_count)

    # ══════════════════════════════════════
    # TAB 3 — AI MODEL
    # ══════════════════════════════════════
    with tab3:
        st.markdown("<br>", unsafe_allow_html=True)

        with st.container():
            st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                        '<div class="s-panel-title" style="color:#7c5cfc;">🤖 Groq AI Model</div>',
                        unsafe_allow_html=True)

            model_options = [
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant",
                "mixtral-8x7b-32768",
            ]
            current_model = settings.get("groq_model", "llama-3.3-70b-versatile")
            if current_model not in model_options:
                model_options.append(current_model)

            settings["groq_model"] = st.selectbox(
                "Select Model",
                model_options,
                index=model_options.index(current_model),
                help="Select the Groq AI model to use",
                label_visibility="collapsed"
            )

            # Model info cards
            model_info = {
                "llama-3.3-70b-versatile": ("⭐ Recommended", "Best balance of quality and speed. Great for question generation and evaluation.", "#0fd9b4"),
                "llama-3.1-8b-instant"   : ("⚡ Fastest",     "Fastest response time. Good for quick evaluations.",                               "#4f8ef7"),
                "mixtral-8x7b-32768"     : ("🧠 Large Context","Supports very long job descriptions and complex prompts.",                          "#7c5cfc"),
            }
            info = model_info.get(settings["groq_model"],
                                  ("ℹ️ Custom", "Custom model selected.", "#3d4f72"))

            st.markdown(f"""
            <div class="model-card"
                 style="background:{info[2]}0d;
                        border-color:{info[2]}30;">
                <div class="model-card-title" style="color:{info[2]};">{info[0]}</div>
                <div class="model-card-desc">{info[1]}</div>
            </div>
            </div>
            """, unsafe_allow_html=True)

        # API Key
        st.markdown("""<div class="section-label"><span>API Key</span></div>""",
                    unsafe_allow_html=True)

        with st.container():
            st.markdown('<div style="background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.5rem 1.4rem;margin-bottom:1rem;">'
                        '<div class="s-panel-title" style="color:#fbbf24;">🔑 API Key Status</div>',
                        unsafe_allow_html=True)

            try:
                from app.config import GROQ_API_KEY
                if GROQ_API_KEY and len(GROQ_API_KEY) > 10:
                    masked = GROQ_API_KEY[:8] + "••••••••" + GROQ_API_KEY[-4:]
                    st.markdown(f"""
                    <div class="api-status"
                         style="background:rgba(16,185,129,0.08);
                                border-color:rgba(16,185,129,0.22);
                                color:#6ee7b7;">
                        <div class="api-dot" style="background:#10b981;
                             box-shadow:0 0 8px rgba(16,185,129,0.6);"></div>
                        Connected &nbsp;·&nbsp;
                        <code style="font-size:0.78rem;
                                     color:#94a3b8;">{masked}</code>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="api-status"
                         style="background:rgba(239,68,68,0.08);
                                border-color:rgba(239,68,68,0.22);
                                color:#fca5a5;">
                        <div class="api-dot" style="background:#ef4444;"></div>
                        API Key not set in config.py
                    </div>
                    """, unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f"""
                <div class="api-status"
                     style="background:rgba(239,68,68,0.08);
                            border-color:rgba(239,68,68,0.22);
                            color:#fca5a5;">
                    <div class="api-dot" style="background:#ef4444;"></div>
                    Could not load config: {e}
                </div>
                """, unsafe_allow_html=True)

            st.markdown("""
            <div class="info-badge"
                 style="background:rgba(251,191,36,0.06);
                        border:1px solid rgba(251,191,36,0.15);">
                <span class="info-badge-icon">💡</span>
                <span class="info-badge-text">
                    To update your API key, edit
                    <code style="font-size:0.77rem;color:#7b8eb8;">app/config.py</code>
                    and restart the app.
                </span>
            </div>
            </div>
            """, unsafe_allow_html=True)

        # Test connection
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1.4, 1])
        with col2:
            if st.button("🧪  Test Groq API Connection", use_container_width=True):
                with st.spinner("Testing connection..."):
                    try:
                        from groq import Groq
                        from app.config import GROQ_API_KEY
                        client = Groq(api_key=GROQ_API_KEY)
                        resp = client.chat.completions.create(
                            model=settings["groq_model"],
                            messages=[{"role": "user", "content": "Say OK"}],
                            max_tokens=5
                        )
                        st.success("✅ Groq API connected successfully!")
                    except Exception as e:
                        st.error(f"❌ API Error: {e}")

    # ══════════════════════════════════════
    # TAB 4 — DATA & STORAGE
    # ══════════════════════════════════════
    with tab4:
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2, gap="medium")

        with col1:
            with st.container():
                st.markdown("""
                <div style="background:rgba(239,68,68,0.05);
                            border:1px solid rgba(239,68,68,0.15);
                            border-radius:18px;padding:1.5rem 1.4rem;
                            margin-bottom:1rem;">
                    <div class="s-panel-title" style="color:#f87171;">
                        🗑️ Clear Data
                    </div>
                """, unsafe_allow_html=True)

                st.warning("⚠️ These actions cannot be undone!")

                if st.button("🗑️  Clear All Audio Files", use_container_width=True):
                    if os.path.exists("recordings/audios"):
                        files = [f for f in os.listdir("recordings/audios") if f.endswith(".wav")]
                        for f in files:
                            os.remove(os.path.join("recordings/audios", f))
                        st.success(f"✅ Deleted {len(files)} audio files.")

                if st.button("🗑️  Clear All Video Files", use_container_width=True):
                    if os.path.exists("recordings/videos"):
                        files = [f for f in os.listdir("recordings/videos") if f.endswith(".avi")]
                        for f in files:
                            os.remove(os.path.join("recordings/videos", f))
                        st.success(f"✅ Deleted {len(files)} video files.")

                if st.button("🗑️  Clear All Reports", use_container_width=True):
                    if os.path.exists("reports"):
                        files = [f for f in os.listdir("reports")
                                 if f.endswith((".json", ".pdf"))
                                 and f != "settings.json"]
                        for f in files:
                            os.remove(os.path.join("reports", f))
                        st.success(f"✅ Deleted {len(files)} report files.")

                st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            dirs = {
                "recordings/audios": ("🎙️", "Audio",   ".wav",      "#4f8ef7"),
                "recordings/videos": ("🎥", "Video",   ".avi",      "#0fd9b4"),
                "reports"          : ("📋", "Reports", ".json/.pdf","#7c5cfc"),
                "models"           : ("🧠", "Models",  "–",         "#fbbf24"),
            }

            # Collect real data
            stor_data = []
            total_mb  = 0.0
            for path, (icon, label, ext, color) in dirs.items():
                count = 0
                size  = 0
                if os.path.exists(path):
                    for f in os.listdir(path):
                        fp = os.path.join(path, f)
                        if os.path.isfile(fp):
                            count += 1
                            size  += os.path.getsize(fp)
                size_mb = size / (1024 * 1024)
                total_mb += size_mb
                stor_data.append((icon, label, ext, color, count, size_mb))

            # Build progress rows
            stor_rows = ""
            for icon, label, ext, color, count, size_mb in stor_data:
                pct = (size_mb / total_mb * 100) if total_mb > 0 else 0
                # clamp so empty bars still show a sliver
                bar_pct = max(pct, 1.5) if size_mb > 0 else 0

                stor_rows += f"""
                <div style="margin-bottom:1.1rem;">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.45rem;">
                        <div style="display:flex;align-items:center;gap:0.55rem;">
                            <div style="width:32px;height:32px;border-radius:9px;background:{color}18;display:flex;align-items:center;justify-content:center;font-size:0.95rem;flex-shrink:0;">{icon}</div>
                            <div>
                                <div style="font-family:'Syne',sans-serif;font-size:0.82rem;font-weight:700;color:#f0f4ff;line-height:1.2;">{label}</div>
                                <div style="font-size:0.68rem;color:#3d4f72;letter-spacing:0.04em;">{ext}</div>
                            </div>
                        </div>
                        <div style="text-align:right;flex-shrink:0;">
                            <div style="font-family:'Syne',sans-serif;font-size:0.9rem;font-weight:800;color:{color};">{count}<span style="font-size:0.7rem;font-weight:500;color:#3d4f72;"> files</span></div>
                            <div style="font-size:0.72rem;color:#7b8eb8;">{size_mb:.1f} MB</div>
                        </div>
                    </div>
                    <div style="height:5px;border-radius:100px;background:rgba(255,255,255,0.05);overflow:hidden;">
                        <div style="height:100%;width:{bar_pct:.1f}%;border-radius:100px;background:linear-gradient(90deg,{color}cc,{color});box-shadow:0 0 8px {color}55;"></div>
                    </div>
                    <div style="text-align:right;font-size:0.67rem;color:#3d4f72;margin-top:0.25rem;">{pct:.0f}% of total</div>
                </div>
                """

            total_files = sum(d[4] for d in stor_data)
            footer = f"""
            <div style="border-top:1px solid rgba(255,255,255,0.06);padding-top:0.9rem;margin-top:0.2rem;display:flex;justify-content:space-between;align-items:center;">
                <div style="font-size:0.75rem;color:#3d4f72;font-family:'Syne',sans-serif;letter-spacing:0.06em;text-transform:uppercase;">Total Usage</div>
                <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:800;color:#f0f4ff;">{total_mb:.1f}<span style="font-size:0.72rem;font-weight:400;color:#7b8eb8;"> MB &nbsp;·&nbsp; {total_files} files</span></div>
            </div>
            """

            st.markdown(f"""
            <div style="background:var(--surface);
                        border:1px solid var(--border);
                        border-radius:18px;
                        padding:1.5rem 1.4rem;">
                <div class="s-panel-title" style="color:#4f8ef7;
                     margin-bottom:1.3rem;">📊 Storage Summary</div>
                {stor_rows}
                {footer}
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════
    # SAVE BUTTON
    # ══════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<div class="section-label"><span></span></div>""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1.5, 1.2, 1.5])
    with col2:
        if st.button("💾  Save All Settings", use_container_width=True):
            save_settings(settings)
            st.session_state.answer_duration = settings["answer_duration"]
            st.session_state.num_questions   = settings["num_questions"]
            try:
                import app.config as cfg
                cfg.GROQ_MODEL = settings["groq_model"]
            except:
                pass
            st.success("✅ Settings saved successfully!")
            st.balloons()