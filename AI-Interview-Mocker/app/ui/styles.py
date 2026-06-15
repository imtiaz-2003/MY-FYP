# ═══════════════════════════════════════════════════════════
# styles.py — Global CSS + Theme for AI Interview Simulator
# ═══════════════════════════════════════════════════════════

def load_css():
    return """
<style>

/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ── CSS Variables ── */
:root {
    --bg-primary:    #0b1120;
    --bg-secondary:  #111827;
    --bg-card:       rgba(255,255,255,0.04);
    --bg-card-hover: rgba(255,255,255,0.08);
    --border:        rgba(255,255,255,0.08);
    --border-active: rgba(59,130,246,0.5);

    --blue:    #3b82f6;
    --cyan:    #06b6d4;
    --purple:  #8b5cf6;
    --pink:    #ec4899;
    --green:   #10b981;
    --yellow:  #f59e0b;
    --red:     #ef4444;
    --orange:  #f97316;

    --text-primary:   #f8fafc;
    --text-secondary: #94a3b8;
    --text-muted:     #475569;

    --radius-sm: 8px;
    --radius-md: 14px;
    --radius-lg: 20px;
    --radius-xl: 28px;

    --shadow-sm: 0 2px 8px rgba(0,0,0,0.3);
    --shadow-md: 0 4px 24px rgba(0,0,0,0.4);
    --shadow-lg: 0 8px 48px rgba(0,0,0,0.5);
    --shadow-blue: 0 0 32px rgba(59,130,246,0.15);
    --shadow-purple: 0 0 32px rgba(139,92,246,0.15);
}

/* ── Base Reset ── */
* { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stApp"] {
    background: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Hide Streamlit Branding ── */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }

/* ── Keep sidebar toggle button visible ── */
[data-testid="stSidebarCollapseButton"] {
    display        : flex !important;
    visibility     : visible !important;
    background     : rgba(59,130,246,0.15) !important;
    border         : 1px solid rgba(59,130,246,0.3) !important;
    border-radius  : 8px !important;
    color          : #3b82f6 !important;
}
[data-testid="stSidebarCollapseButton"]:hover {
    background     : rgba(59,130,246,0.3) !important;
}

/* ── Sidebar expand button (when collapsed) ── */
[data-testid="collapsedControl"] {
    display        : flex !important;
    visibility     : visible !important;
    background     : rgba(59,130,246,0.15) !important;
    border         : 1px solid rgba(59,130,246,0.3) !important;
    border-radius  : 0 8px 8px 0 !important;
    color          : #3b82f6 !important;
    top            : 50% !important;
}
[data-testid="collapsedControl"]:hover {
    background     : rgba(59,130,246,0.3) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-secondary); }
::-webkit-scrollbar-thumb {
    background: var(--blue);
    border-radius: 10px;
}

/* ── Main Container ── */
.main .block-container {
    padding: 1.5rem 2rem 3rem !important;
    max-width: 1200px !important;
}

/* ══════════════════════════════════════
   SIDEBAR
══════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * {
    color: var(--text-primary) !important;
}

/* ══════════════════════════════════════
   GLASSMORPHISM CARD
══════════════════════════════════════ */
.glass-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.5rem;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    transition: all 0.3s ease;
    box-shadow: var(--shadow-md);
}
.glass-card:hover {
    background: var(--bg-card-hover);
    border-color: var(--border-active);
    box-shadow: var(--shadow-blue);
    transform: translateY(-2px);
}

/* ══════════════════════════════════════
   GRADIENT HEADINGS
══════════════════════════════════════ */
.gradient-text-blue {
    background: linear-gradient(135deg, #3b82f6, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.gradient-text-purple {
    background: linear-gradient(135deg, #8b5cf6, #ec4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.gradient-text-green {
    background: linear-gradient(135deg, #10b981, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

/* ══════════════════════════════════════
   HERO SECTION
══════════════════════════════════════ */
.hero-section {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
}
.hero-badge {
    display: inline-block;
    background: rgba(59,130,246,0.12);
    border: 1px solid rgba(59,130,246,0.3);
    color: var(--blue);
    padding: 0.35rem 1rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 800;
    line-height: 1.15;
    margin-bottom: 1rem;
    background: linear-gradient(135deg, #f8fafc 0%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-subtitle {
    font-size: 1.05rem;
    color: var(--text-secondary);
    max-width: 580px;
    margin: 0 auto 2rem;
    line-height: 1.7;
}

/* ══════════════════════════════════════
   FEATURE CARDS
══════════════════════════════════════ */
.feature-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.4rem 1.2rem;
    text-align: center;
    transition: all 0.3s ease;
    height: 100%;
    cursor: pointer;
}
.feature-card:hover {
    background: var(--bg-card-hover);
    border-color: var(--border-active);
    transform: translateY(-4px);
    box-shadow: var(--shadow-blue);
}
.feature-icon {
    font-size: 2.2rem;
    margin-bottom: 0.8rem;
    display: block;
}
.feature-title {
    font-weight: 700;
    font-size: 0.95rem;
    color: var(--text-primary);
    margin-bottom: 0.4rem;
}
.feature-desc {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

/* ══════════════════════════════════════
   STAT CARDS
══════════════════════════════════════ */
.stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.2rem;
    text-align: center;
}
.stat-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #3b82f6, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.stat-label {
    font-size: 0.8rem;
    color: var(--text-secondary);
    margin-top: 0.2rem;
    font-weight: 500;
}

/* ══════════════════════════════════════
   BUTTONS
══════════════════════════════════════ */
.stButton > button {
    background: linear-gradient(135deg, #3b82f6, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-md) !important;
    padding: 0.65rem 1.8rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(59,130,246,0.3) !important;
    letter-spacing: 0.02em !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(59,130,246,0.45) !important;
    filter: brightness(1.1) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ══════════════════════════════════════
   INPUTS
══════════════════════════════════════ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}
label, .stSelectbox label {
    color: var(--text-secondary) !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
}

/* ══════════════════════════════════════
   METRICS
══════════════════════════════════════ */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
    padding: 1rem 1.2rem !important;
}
[data-testid="stMetricValue"] {
    color: var(--blue) !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 800 !important;
    font-size: 1.8rem !important;
}
[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.82rem !important;
}

/* ══════════════════════════════════════
   PROGRESS BAR
══════════════════════════════════════ */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #3b82f6, #8b5cf6) !important;
    border-radius: 999px !important;
}
.stProgress > div > div {
    background: var(--bg-card) !important;
    border-radius: 999px !important;
}

/* ══════════════════════════════════════
   EXPANDER
══════════════════════════════════════ */
.streamlit-expanderHeader {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}
.streamlit-expanderContent {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border) !important;
    border-top: none !important;
}

/* ══════════════════════════════════════
   TABS
══════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: var(--radius-md) !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-secondary) !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#3b82f6,#8b5cf6) !important;
    color: white !important;
}

/* ══════════════════════════════════════
   ALERTS
══════════════════════════════════════ */
.stSuccess {
    background: rgba(16,185,129,0.1) !important;
    border: 1px solid rgba(16,185,129,0.3) !important;
    border-radius: var(--radius-sm) !important;
    color: #10b981 !important;
}
.stError {
    background: rgba(239,68,68,0.1) !important;
    border: 1px solid rgba(239,68,68,0.3) !important;
    border-radius: var(--radius-sm) !important;
}
.stWarning {
    background: rgba(245,158,11,0.1) !important;
    border: 1px solid rgba(245,158,11,0.3) !important;
    border-radius: var(--radius-sm) !important;
}
.stInfo {
    background: rgba(59,130,246,0.1) !important;
    border: 1px solid rgba(59,130,246,0.3) !important;
    border-radius: var(--radius-sm) !important;
}

/* ══════════════════════════════════════
   DIVIDER
══════════════════════════════════════ */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1.5rem 0 !important;
}

/* ══════════════════════════════════════
   SCORE BADGE
══════════════════════════════════════ */
.score-badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.05em;
}
.badge-green  { background:rgba(16,185,129,0.15); color:#10b981; border:1px solid rgba(16,185,129,0.3); }
.badge-blue   { background:rgba(59,130,246,0.15);  color:#3b82f6; border:1px solid rgba(59,130,246,0.3); }
.badge-yellow { background:rgba(245,158,11,0.15);  color:#f59e0b; border:1px solid rgba(245,158,11,0.3); }
.badge-red    { background:rgba(239,68,68,0.15);   color:#ef4444; border:1px solid rgba(239,68,68,0.3); }
.badge-purple { background:rgba(139,92,246,0.15);  color:#8b5cf6; border:1px solid rgba(139,92,246,0.3); }

/* ══════════════════════════════════════
   RECORDING INDICATOR
══════════════════════════════════════ */
@keyframes pulse-red {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.5; transform: scale(1.2); }
}
.rec-dot {
    display: inline-block;
    width: 12px; height: 12px;
    background: #ef4444;
    border-radius: 50%;
    animation: pulse-red 1.2s ease-in-out infinite;
    margin-right: 6px;
    vertical-align: middle;
}
.rec-label {
    color: #ef4444;
    font-weight: 700;
    font-size: 0.9rem;
    vertical-align: middle;
}

/* ══════════════════════════════════════
   TIMELINE / STEP
══════════════════════════════════════ */
.step-item {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 0.8rem 0;
    border-bottom: 1px solid var(--border);
}
.step-number {
    width: 32px; height: 32px;
    background: linear-gradient(135deg,#3b82f6,#8b5cf6);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.85rem;
    flex-shrink: 0;
    color: white;
}
.step-content { flex: 1; }
.step-title {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--text-primary);
    margin-bottom: 0.2rem;
}
.step-desc {
    font-size: 0.82rem;
    color: var(--text-secondary);
}

/* ══════════════════════════════════════
   QUESTION CARD
══════════════════════════════════════ */
.question-card {
    background: linear-gradient(135deg,
        rgba(59,130,246,0.08),
        rgba(139,92,246,0.08));
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: var(--radius-lg);
    padding: 1.8rem;
    margin: 1rem 0;
    position: relative;
}
.question-number {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--blue);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.6rem;
}
.question-text {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.5;
}

/* ══════════════════════════════════════
   EMOTION BADGE
══════════════════════════════════════ */
.emotion-happy    { color:#10b981; background:rgba(16,185,129,0.1);
                    border:1px solid rgba(16,185,129,0.25); }
.emotion-neutral  { color:#3b82f6; background:rgba(59,130,246,0.1);
                    border:1px solid rgba(59,130,246,0.25); }
.emotion-nervous  { color:#ef4444; background:rgba(239,68,68,0.1);
                    border:1px solid rgba(239,68,68,0.25); }
.emotion-tired    { color:#f59e0b; background:rgba(245,158,11,0.1);
                    border:1px solid rgba(245,158,11,0.25); }

/* ══════════════════════════════════════
   SIDEBAR NAV ITEM
══════════════════════════════════════ */
.nav-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.65rem 1rem;
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all 0.2s ease;
    color: var(--text-secondary);
    font-size: 0.9rem;
    font-weight: 500;
    margin-bottom: 0.2rem;
    text-decoration: none;
}
.nav-item:hover, .nav-item.active {
    background: rgba(59,130,246,0.12);
    color: var(--blue);
}

/* ══════════════════════════════════════
   ANIMATIONS
══════════════════════════════════════ */
@keyframes fadeInUp {
    from { opacity:0; transform:translateY(20px); }
    to   { opacity:1; transform:translateY(0); }
}
@keyframes fadeIn {
    from { opacity:0; }
    to   { opacity:1; }
}
@keyframes glow-pulse {
    0%,100% { box-shadow: 0 0 20px rgba(59,130,246,0.3); }
    50%      { box-shadow: 0 0 40px rgba(59,130,246,0.6); }
}
@keyframes float {
    0%,100% { transform: translateY(0px); }
    50%      { transform: translateY(-8px); }
}
@keyframes shimmer {
    0%   { background-position: -1000px 0; }
    100% { background-position: 1000px 0; }
}

.fade-in-up  { animation: fadeInUp 0.6s ease forwards; }
.fade-in     { animation: fadeIn   0.4s ease forwards; }
.glow-pulse  { animation: glow-pulse 2s ease-in-out infinite; }
.float-anim  { animation: float 3s ease-in-out infinite; }

/* ══════════════════════════════════════
   WEBCAM CONTAINER
══════════════════════════════════════ */
.webcam-container {
    border-radius: var(--radius-lg);
    overflow: hidden;
    border: 2px solid var(--border-active);
    box-shadow: var(--shadow-blue);
    position: relative;
}
.webcam-container.recording {
    border-color: #ef4444;
    box-shadow: 0 0 30px rgba(239,68,68,0.3);
    animation: glow-pulse 1.5s ease-in-out infinite;
}

/* ══════════════════════════════════════
   TIMER
══════════════════════════════════════ */
.timer-display {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(135deg,#3b82f6,#06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
}
.timer-display.warning {
    background: linear-gradient(135deg,#f59e0b,#ef4444);
    -webkit-background-clip: text;
    background-clip: text;
}

/* ══════════════════════════════════════
   TRANSCRIPT BOX
══════════════════════════════════════ */
.transcript-box {
    background: rgba(59,130,246,0.05);
    border: 1px solid rgba(59,130,246,0.15);
    border-radius: var(--radius-md);
    padding: 1.2rem 1.4rem;
    font-size: 0.95rem;
    color: var(--text-primary);
    line-height: 1.7;
    min-height: 80px;
    font-style: italic;
}

/* ══════════════════════════════════════
   RESULTS SCORE RING
══════════════════════════════════════ */
.score-ring-container {
    text-align: center;
    padding: 1.5rem;
}
.score-ring-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.5rem;
    font-weight: 900;
    background: linear-gradient(135deg,#3b82f6,#8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.score-ring-label {
    font-size: 0.9rem;
    color: var(--text-secondary);
    font-weight: 500;
    margin-top: 0.3rem;
}
.grade-display {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    margin-top: 0.5rem;
}

/* ══════════════════════════════════════
   TABLE STYLE
══════════════════════════════════════ */
.stDataFrame {
    background: var(--bg-card) !important;
    border-radius: var(--radius-md) !important;
    border: 1px solid var(--border) !important;
}

/* ══════════════════════════════════════
   ABOUT PAGE TECH BADGE
══════════════════════════════════════ */
.tech-badge {
    display: inline-block;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 0.3rem 0.9rem;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-secondary);
    margin: 0.25rem;
    transition: all 0.2s ease;
}
.tech-badge:hover {
    border-color: var(--blue);
    color: var(--blue);
    background: rgba(59,130,246,0.08);
}

/* ══════════════════════════════════════
   SETTINGS TOGGLE
══════════════════════════════════════ */
.stSlider > div > div {
    background: var(--bg-card) !important;
}

/* ══════════════════════════════════════
   HISTORY CARD
══════════════════════════════════════ */
.history-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.2rem 1.4rem;
    transition: all 0.25s ease;
    margin-bottom: 0.75rem;
}
.history-card:hover {
    border-color: var(--border-active);
    background: var(--bg-card-hover);
    transform: translateX(4px);
}

</style>
"""

# ══════════════════════════════════════
# INJECT CSS INTO STREAMLIT
# ══════════════════════════════════════
def inject_css(st):
    st.markdown(load_css(), unsafe_allow_html=True)