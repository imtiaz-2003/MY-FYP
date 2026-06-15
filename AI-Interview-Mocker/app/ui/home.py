# ═══════════════════════════════════════════════════════════
# home.py — Landing Page (Redesigned UI)
# ═══════════════════════════════════════════════════════════
import streamlit as st
from app.ui.components import (
    page_header, feature_card, stat_card, tips_card, labeled_divider
)

def render_home():

    # ══════════════════════════════════════════════════════
    # INJECT GLOBAL STYLES
    # ══════════════════════════════════════════════════════
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

    :root {
        --blue:    #4f8ef7;
        --indigo:  #7c5cfc;
        --teal:    #0fd9b4;
        --rose:    #f7567c;
        --amber:   #fbbf24;
        --cyan:    #22d3ee;

        --bg-0:    #080c14;
        --bg-1:    #0e1420;
        --bg-2:    #141c2e;
        --surface: rgba(255,255,255,0.04);
        --border:  rgba(255,255,255,0.07);

        --text-primary:   #f0f4ff;
        --text-secondary: #7b8eb8;
        --text-muted:     #3d4f72;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: var(--bg-0) !important;
        color: var(--text-primary);
    }

    /* ── Noise grain overlay ── */
    body::before {
        content: "";
        position: fixed;
        inset: 0;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
        pointer-events: none;
        z-index: 0;
        opacity: 0.6;
    }

    /* ── Ambient glow blobs ── */
    body::after {
        content: "";
        position: fixed;
        top: -20%;
        left: -10%;
        width: 55vw;
        height: 55vw;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(79,142,247,0.07) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
    }

    /* ── Hero ── */
    .hero-wrap {
        position: relative;
        text-align: center;
        padding: 4rem 1rem 2rem;
        overflow: hidden;
    }
    .hero-wrap::before {
        content: "";
        position: absolute;
        bottom: -30%;
        right: -15%;
        width: 50vw; height: 50vw;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(124,92,252,0.08) 0%, transparent 70%);
        pointer-events: none;
    }

    .hero-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: rgba(79,142,247,0.1);
        border: 1px solid rgba(79,142,247,0.25);
        border-radius: 100px;
        padding: 0.35rem 1rem;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--blue);
        margin-bottom: 1.8rem;
        backdrop-filter: blur(8px);
    }

    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: clamp(2.2rem, 5vw, 3.6rem);
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -0.02em;
        color: var(--text-primary);
        margin-bottom: 1.2rem;
    }
    .hero-title .hl {
        background: linear-gradient(135deg, var(--blue) 0%, var(--indigo) 50%, var(--teal) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .hero-sub {
        font-size: 1.05rem;
        font-weight: 300;
        color: var(--text-secondary);
        max-width: 560px;
        margin: 0 auto 2.5rem;
        line-height: 1.7;
    }

    /* ── Stat strip ── */
    .stat-strip {
        display: flex;
        justify-content: center;
        gap: 0;
        flex-wrap: wrap;
        border: 1px solid var(--border);
        border-radius: 16px;
        background: var(--surface);
        backdrop-filter: blur(12px);
        overflow: hidden;
        margin: 0.5rem 0 2rem;
    }
    .stat-item {
        flex: 1;
        min-width: 120px;
        padding: 1.2rem 1rem;
        text-align: center;
        border-right: 1px solid var(--border);
        transition: background 0.2s;
    }
    .stat-item:last-child { border-right: none; }
    .stat-item:hover { background: rgba(255,255,255,0.04); }
    .stat-icon { font-size: 1.3rem; margin-bottom: 0.35rem; }
    .stat-value {
        font-family: 'Syne', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    .stat-label {
        font-size: 0.72rem;
        color: var(--text-muted);
        font-weight: 500;
        letter-spacing: 0.04em;
    }

    /* ── Section label ── */
    .section-label {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin: 0.5rem 0 1.5rem;
    }
    .section-label span {
        font-family: 'Syne', sans-serif;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--text-muted);
    }
    .section-label::before,
    .section-label::after {
        content: "";
        flex: 1;
        height: 1px;
        background: var(--border);
    }

    /* ── Feature cards ── */
    .feat-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.6rem 1.4rem;
        height: 100%;
        transition: transform 0.25s, border-color 0.25s, box-shadow 0.25s;
        backdrop-filter: blur(12px);
        position: relative;
        overflow: hidden;
    }
    .feat-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 50px rgba(0,0,0,0.4);
    }
    .feat-card::before {
        content: "";
        position: absolute;
        inset: 0;
        border-radius: inherit;
        opacity: 0;
        transition: opacity 0.25s;
        background: linear-gradient(135deg, rgba(255,255,255,0.03), transparent);
    }
    .feat-card:hover::before { opacity: 1; }

    .feat-icon-wrap {
        width: 46px; height: 46px;
        border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.2rem;
        margin-bottom: 1rem;
    }
    .feat-title {
        font-family: 'Syne', sans-serif;
        font-size: 0.95rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    .feat-desc {
        font-size: 0.82rem;
        color: var(--text-secondary);
        line-height: 1.6;
        font-weight: 300;
    }

    /* ── Steps ── */
    .steps-wrap {
        display: flex;
        gap: 0;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        overflow: hidden;
        backdrop-filter: blur(12px);
    }
    .step-item {
        flex: 1;
        padding: 1.5rem 1rem;
        text-align: center;
        border-right: 1px solid var(--border);
        position: relative;
        transition: background 0.2s;
    }
    .step-item:last-child { border-right: none; }
    .step-item:hover { background: rgba(255,255,255,0.03); }
    .step-num {
        width: 36px; height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, var(--blue), var(--indigo));
        display: flex; align-items: center; justify-content: center;
        font-family: 'Syne', sans-serif;
        font-weight: 800;
        font-size: 0.85rem;
        color: #fff;
        margin: 0 auto 0.75rem;
        box-shadow: 0 4px 16px rgba(79,142,247,0.3);
    }
    .step-title {
        font-family: 'Syne', sans-serif;
        font-size: 0.82rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.4rem;
    }
    .step-desc {
        font-size: 0.75rem;
        color: var(--text-muted);
        line-height: 1.5;
    }
    /* connector arrow */
    .step-item:not(:last-child)::after {
        content: "›";
        position: absolute;
        right: -8px; top: 50%;
        transform: translateY(-50%);
        font-size: 1rem;
        color: var(--text-muted);
        z-index: 2;
    }



    /* ── Footer CTA ── */
    .footer-cta {
        text-align: center;
        border: 1px solid rgba(79,142,247,0.15);
        border-radius: 24px;
        padding: 3.5rem 1.5rem;
        margin: 0.5rem 0 2.5rem;
        background:
            radial-gradient(ellipse 70% 60% at 50% 0%, rgba(79,142,247,0.07), transparent),
            var(--surface);
        backdrop-filter: blur(12px);
        position: relative;
        overflow: hidden;
    }
    .footer-cta::after {
        content: "";
        position: absolute;
        inset: 0;
        background: url("data:image/svg+xml,%3Csvg width='40' height='40' viewBox='0 0 40 40' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Ccircle cx='20' cy='20' r='1' fill='%234f8ef7' fill-opacity='0.06'/%3E%3C/g%3E%3C/svg%3E") repeat;
        pointer-events: none;
    }
    .footer-cta-title {
        font-family: 'Syne', sans-serif;
        font-size: clamp(1.6rem, 3.5vw, 2.4rem);
        font-weight: 800;
        line-height: 1.15;
        background: linear-gradient(135deg, var(--blue), var(--indigo) 50%, var(--teal));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.65rem;
    }
    .footer-cta-sub {
        font-size: 0.92rem;
        color: var(--text-muted);
        margin-bottom: 1.8rem;
    }

    /* ── Streamlit button override ── */
    .stButton > button {
        background: linear-gradient(135deg, var(--blue), var(--indigo)) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        letter-spacing: 0.02em !important;
        padding: 0.65rem 1.4rem !important;
        transition: opacity 0.2s, transform 0.15s !important;
        box-shadow: 0 4px 20px rgba(79,142,247,0.3) !important;
    }
    .stButton > button:hover {
        opacity: 0.88 !important;
        transform: translateY(-1px) !important;
    }

    /* secondary / ghost style for second button */
    div[data-testid="column"]:nth-child(2) .stButton > button {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        box-shadow: none !important;
    }
    div[data-testid="column"]:nth-child(2) .stButton > button:hover {
        border-color: rgba(255,255,255,0.15) !important;
    }

    /* hide Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1rem !important; max-width: 1080px; }
    </style>
    """, unsafe_allow_html=True)


    # ══════════════════════════════════════
    # HERO SECTION
    # ══════════════════════════════════════
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-eyebrow">
            &nbsp;·&nbsp; AI-Powered System
        </div>
        <h1 class="hero-title">
            AI Agentic <span class="hl">Voice &amp; Video</span><br/>Interview Simulator
        </h1>
        <p class="hero-sub">
            Practice smarter with AI-powered mock interviews.
            Real-time emotion analysis, speech evaluation,
            NLP scoring — and a professional PDF report —
            all in one seamless platform.
        </p>
    </div>
    """, unsafe_allow_html=True)
# ══════════════════════════════════════
# ══════════════════════════════════════
    # CTA BUTTONS
    # ══════════════════════════════════════
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🎤  Start Interview", use_container_width=True, key="home_start_interview"):
                st.session_state.page = "setup"
                st.rerun()
        with c2:
            if st.button("📋  View History", use_container_width=True, key="home_view_history"):
                st.session_state.page = "history"
                st.rerun()
        with c3:
            st.markdown("""
            <a href="https://ai-recruiter-qvt6.vercel.app/create-interview"
               target="_self" rel="noopener noreferrer"
               style="
                display:inline-flex;
                align-items:center;
                justify-content:center;
                width:100%;
                text-align:center;
                font-family:'Source Sans Pro','Source Sans 3',sans-serif;
                font-weight:400;
                font-size:1rem;
                color:#ffffff;
                background:rgb(99,112,236);
                border:1px solid rgba(250,250,250,0.2);
                border-radius:8px;
                padding:0.45rem 0.9rem;
                text-decoration:none;
                box-sizing:border-box;
                min-height:38px;
                line-height:1.4;
                cursor:pointer;
               "
               onmouseover="this.style.background='rgb(80,93,220)';"
               onmouseout="this.style.background='rgb(99,112,236)';">
                🤖&nbsp; Talk to Voice Agent
            </a>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
  

    # ══════════════════════════════════════
    # STAT STRIP
    # ══════════════════════════════════════
    st.markdown("""
    <div class="section-label">
        <span>Platform Highlights</span>
    </div>
    <div class="stat-strip">
        <div class="stat-item">
            <div class="stat-icon">🤖</div>
            <div class="stat-value">AI</div>
            <div class="stat-label">Powered Questions</div>
        </div>
        <div class="stat-item">
            <div class="stat-icon">😊</div>
            <div class="stat-value">Real-Time</div>
            <div class="stat-label">Emotion Detection</div>
        </div>
        <div class="stat-item">
            <div class="stat-icon">📝</div>
            <div class="stat-value">NLP</div>
            <div class="stat-label">Answer Evaluation</div>
        </div>
        <div class="stat-item">
            <div class="stat-icon">📄</div>
            <div class="stat-value">PDF</div>
            <div class="stat-label">Instant Report</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # FEATURE CARDS
    # ══════════════════════════════════════
    st.markdown("""<div class="section-label"><span>Core Features</span></div>""",
                unsafe_allow_html=True)

    features = [
        ("🤖", "AI Question Generation",
         "Groq LLaMA generates tailored questions based on your job title and description.",
         "rgba(79,142,247,0.12)", "rgba(79,142,247,0.25)"),
        ("😊", "Emotion Detection",
         "OpenCV analyses Happy, Neutral, Nervous and Tired emotions in real-time.",
         "rgba(15,217,180,0.12)", "rgba(15,217,180,0.25)"),
        ("🎙️", "Speech Recognition",
         "Google Speech API transcribes your spoken answers chunk by chunk accurately.",
         "rgba(124,92,252,0.12)", "rgba(124,92,252,0.25)"),
        ("📊", "NLP Evaluation",
         "Your transcribed answers are scored by Groq AI for relevance and quality.",
         "rgba(247,86,124,0.12)", "rgba(247,86,124,0.25)"),
        ("🎥", "Live Video Recording",
         "Webcam records your session while emotions are tracked every frame.",
         "rgba(251,191,36,0.12)", "rgba(251,191,36,0.25)"),
        ("📄", "PDF Report",
         "A professional multi-page report is generated with all scores and feedback.",
         "rgba(34,211,238,0.12)", "rgba(34,211,238,0.25)"),
    ]

    row1_cols = st.columns(3)
    for col, (icon, title, desc, bg, border) in zip(row1_cols, features[:3]):
        with col:
            st.markdown(f"""
            <div class="feat-card" style="border-color:{border};">
                <div class="feat-icon-wrap" style="background:{bg};">{icon}</div>
                <div class="feat-title">{title}</div>
                <div class="feat-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    row2_cols = st.columns(3)
    for col, (icon, title, desc, bg, border) in zip(row2_cols, features[3:]):
        with col:
            st.markdown(f"""
            <div class="feat-card" style="border-color:{border};">
                <div class="feat-icon-wrap" style="background:{bg};">{icon}</div>
                <div class="feat-title">{title}</div>
                <div class="feat-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # HOW IT WORKS
    # ══════════════════════════════════════
    st.markdown("""<div class="section-label"><span>How It Works</span></div>""",
                unsafe_allow_html=True)

    steps = [
        ("1", "Setup Profile",
         "Enter your name, job title and paste the job description."),
        ("2", "AI Generates Questions",
         "Groq AI creates relevant interview questions for your role."),
        ("3", "Answer on Camera",
         "Speak your answers while webcam records video and emotion."),
        ("4", "AI Evaluates",
         "Your speech is transcribed and scored by Groq AI instantly."),
        ("5", "Get Report",
         "Download a professional PDF with scores, feedback and tips."),
    ]

    step_html = '<div class="steps-wrap">'
    for num, title, desc in steps:
        step_html += f"""
        <div class="step-item">
            <div class="step-num">{num}</div>
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>"""
    step_html += "</div>"
    st.markdown(step_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # IMAGE CAROUSEL  (via components.v1.html so JS works)
    # ══════════════════════════════════════
    import streamlit.components.v1 as components

    st.markdown("""<div class="section-label"><span>Why Practice With Us</span></div>""",
                unsafe_allow_html=True)

    components.html("""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8"/>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400&display=swap');

      * { box-sizing: border-box; margin: 0; padding: 0; }

      body {
        background: transparent;
        font-family: 'DM Sans', sans-serif;
      }

      .carousel-wrap {
        position: relative;
        border-radius: 20px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.07);
        background: rgba(255,255,255,0.04);
      }

      .carousel-track {
        display: flex;
        transition: transform 0.7s cubic-bezier(0.4,0,0.2,1);
        will-change: transform;
      }

      .carousel-slide {
        min-width: 100%;
        position: relative;
        flex-shrink: 0;
      }

      .carousel-slide img {
        width: 100%;
        height: 320px;
        object-fit: cover;
        display: block;
        filter: brightness(0.65) saturate(0.85);
      }

      .carousel-caption {
        position: absolute;
        bottom: 0; left: 0; right: 0;
        padding: 2.5rem 1.8rem 1.4rem;
        background: linear-gradient(to top, rgba(8,12,20,0.95) 0%, transparent 100%);
      }

      .carousel-tag {
        display: inline-block;
        background: rgba(79,142,247,0.2);
        border: 1px solid rgba(79,142,247,0.4);
        border-radius: 100px;
        padding: 0.18rem 0.7rem;
        font-size: 0.65rem;
        font-weight: 600;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #4f8ef7;
        margin-bottom: 0.5rem;
      }

      .carousel-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.15rem;
        font-weight: 700;
        color: #f0f4ff;
        line-height: 1.3;
        margin-bottom: 0.3rem;
      }

      .carousel-sub {
        font-size: 0.8rem;
        color: #7b8eb8;
        font-weight: 300;
      }

      /* dots */
      .carousel-dots {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 0.45rem;
        padding: 0.85rem 0 0.65rem;
        background: #0e1420;
      }

      .dot {
        height: 6px;
        border-radius: 3px;
        background: #3d4f72;
        cursor: pointer;
        transition: background 0.3s, width 0.3s;
        width: 6px;
        border: none;
        padding: 0;
      }
      .dot.active {
        background: #4f8ef7;
        width: 22px;
      }

      /* arrows */
      .arrow {
        position: absolute;
        top: 45%;
        transform: translateY(-50%);
        width: 36px; height: 36px;
        border-radius: 50%;
        background: rgba(8,12,20,0.72);
        border: 1px solid rgba(255,255,255,0.1);
        color: #f0f4ff;
        font-size: 1rem;
        cursor: pointer;
        display: flex; align-items: center; justify-content: center;
        backdrop-filter: blur(8px);
        transition: background 0.2s;
        z-index: 10;
        user-select: none;
        line-height: 1;
      }
      .arrow:hover { background: rgba(79,142,247,0.3); }
      .arrow-prev { left: 12px; }
      .arrow-next { right: 12px; }
    </style>
    </head>
    <body>

    <div class="carousel-wrap">
      <div class="carousel-track" id="track">

        <div class="carousel-slide">
          <img src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=1200&q=80&auto=format&fit=crop" alt="Interview"/>
          <div class="carousel-caption">
            <div class="carousel-tag">AI Powered</div>
            <div class="carousel-title">Intelligent Question Generation</div>
            <div class="carousel-sub">Questions tailored to your exact role and job description</div>
          </div>
        </div>

        <div class="carousel-slide">
          <img src="https://images.unsplash.com/photo-1551836022-deb4988cc6c0?w=1200&q=80&auto=format&fit=crop" alt="Video interview"/>
          <div class="carousel-caption">
            <div class="carousel-tag">Real-Time Analysis</div>
            <div class="carousel-title">Emotion &amp; Confidence Tracking</div>
            <div class="carousel-sub">OpenCV reads your facial cues frame by frame as you speak</div>
          </div>
        </div>

        <div class="carousel-slide">
          <img src="https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=1200&q=80&auto=format&fit=crop" alt="Data analysis"/>
          <div class="carousel-caption">
            <div class="carousel-tag">NLP Scoring</div>
            <div class="carousel-title">Deep Answer Evaluation</div>
            <div class="carousel-sub">Groq AI scores your responses for relevance, clarity and depth</div>
          </div>
        </div>

        <div class="carousel-slide">
          <img src="https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=1200&q=80&auto=format&fit=crop" alt="PDF Report"/>
          <div class="carousel-caption">
            <div class="carousel-tag">Instant Results</div>
            <div class="carousel-title">Professional PDF Report</div>
            <div class="carousel-sub">Download a full report with scores, charts and actionable feedback</div>
          </div>
        </div>

      </div>

      <button class="arrow arrow-prev" onclick="move(-1)">&#8592;</button>
      <button class="arrow arrow-next" onclick="move(1)">&#8594;</button>
    </div>

    <div class="carousel-dots" id="dots">
      <button class="dot active" onclick="go(0)"></button>
      <button class="dot"        onclick="go(1)"></button>
      <button class="dot"        onclick="go(2)"></button>
      <button class="dot"        onclick="go(3)"></button>
    </div>

    <script>
      var cur = 0, total = 4, timer;
      var track = document.getElementById('track');
      var dots  = document.querySelectorAll('.dot');

      function go(n) {
        cur = (n + total) % total;
        track.style.transform = 'translateX(-' + (cur * 100) + '%)';
        dots.forEach(function(d, i){ d.classList.toggle('active', i === cur); });
      }

      function move(dir) { clearInterval(timer); go(cur + dir); start(); }
      function go_ext(n) { clearInterval(timer); go(n); start(); }

      // expose for onclick
      window.move = move;
      window.go   = go_ext;

      function start() { timer = setInterval(function(){ go(cur + 1); }, 4000); }
      start();
    </script>

    </body>
    </html>
    """, height=410, scrolling=False)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # FOOTER CTA
    # ══════════════════════════════════════
    st.markdown("""
    <div class="footer-cta">
        <div class="footer-cta-title">Ready to ace your next interview?</div>
        <div class="footer-cta-sub">
            Start your AI-powered mock interview session now.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1.5, 1, 1.5])
    with col2:
        if st.button("🚀  Get Started Now", use_container_width=True):
            st.session_state.page = "setup"
            st.rerun()