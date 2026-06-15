# ═══════════════════════════════════════════════════════════
# setup.py — Interview Setup Page (Redesigned)
# ═══════════════════════════════════════════════════════════
import streamlit as st
import sys
import os
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import (
    page_header, tips_card, labeled_divider,
    step_tracker, loading_message
)

# ══════════════════════════════════════
# INJECT GLOBAL CSS STYLES
# ══════════════════════════════════════
def inject_styles():
    st.markdown("""
    <style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

    /* ── Root Variables ── */
    :root {
        --bg-base:        #0d1117;
        --bg-card:        #161b22;
        --bg-input:       #0d1117;
        --border:         rgba(48, 54, 61, 0.9);
        --border-focus:   #3b82f6;
        --text-primary:   #e6edf3;
        --text-secondary: #8b949e;
        --text-muted:     #6e7681;
        --accent-blue:    #3b82f6;
        --accent-green:   #10b981;
        --accent-amber:   #f59e0b;
        --accent-purple:  #a78bfa;
        --danger:         #f85149;
        --radius-sm:      8px;
        --radius-md:      12px;
        --radius-lg:      16px;
    }

    /* ── App Shell ── */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
        background-color: var(--bg-base) !important;
        color: var(--text-primary) !important;
    }

    .stApp {
        background: var(--bg-base);
    }

    /* ── Streamlit Input Labels ── */
    label, .stTextInput label, .stTextArea label,
    .stSelectbox label, .stSelectSlider label {
        color: var(--text-secondary) !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.02em !important;
        text-transform: uppercase !important;
        margin-bottom: 4px !important;
    }

    /* ── Text Inputs ── */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: var(--bg-input) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-sm) !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.93rem !important;
        padding: 0.6rem 0.85rem !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        caret-color: var(--accent-blue) !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--accent-blue) !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12) !important;
        outline: none !important;
    }

    /* Placeholder text contrast */
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: var(--text-muted) !important;
        opacity: 1 !important;
    }

    /* ── Selectbox ── */
    .stSelectbox > div > div {
        background-color: var(--bg-input) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-sm) !important;
        color: var(--text-primary) !important;
    }

    .stSelectbox > div > div:focus-within {
        border-color: var(--accent-blue) !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12) !important;
    }

    /* Selectbox dropdown arrow icon */
    .stSelectbox svg {
        color: var(--text-muted) !important;
        fill: var(--text-muted) !important;
    }

    /* Dropdown options panel */
    [data-baseweb="select"] [data-baseweb="popover"] {
        background-color: #1c2128 !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-sm) !important;
    }

    [data-baseweb="option"]:hover {
        background-color: rgba(59, 130, 246, 0.12) !important;
    }

    /* ── Select Slider ── */
    .stSlider > div {
        padding-top: 4px !important;
    }

    .stSlider [data-testid="stSliderThumbValue"],
    .stSlider [data-baseweb="slider"] {
        color: var(--text-primary) !important;
    }

    .stSlider [data-baseweb="slider"] [role="slider"] {
        background-color: var(--accent-blue) !important;
        border-color: var(--accent-blue) !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        border-radius: var(--radius-sm) !important;
        padding: 0.55rem 1.2rem !important;
        transition: all 0.18s ease !important;
        letter-spacing: 0.01em !important;
    }

    /* Primary button */
    .stButton > button[kind="primary"],
    .stButton > button:not([kind]) {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        border: none !important;
        color: #ffffff !important;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.35) !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stButton > button:not([kind]):hover {
        background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%) !important;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.45) !important;
        transform: translateY(-1px) !important;
    }

    .stButton > button:disabled {
        opacity: 0.4 !important;
        cursor: not-allowed !important;
        transform: none !important;
        box-shadow: none !important;
    }

    /* Secondary / Reset button */
    .stButton > button[kind="secondary"] {
        background: transparent !important;
        border: 1px solid var(--border) !important;
        color: var(--text-secondary) !important;
    }

    .stButton > button[kind="secondary"]:hover {
        border-color: var(--text-secondary) !important;
        color: var(--text-primary) !important;
        background: rgba(255,255,255,0.04) !important;
    }

    /* ── Alerts ── */
    .stAlert {
        border-radius: var(--radius-sm) !important;
        font-size: 0.86rem !important;
    }

    [data-testid="stAlert"] {
        border-radius: var(--radius-sm) !important;
    }

    /* Error */
    .stAlert[data-baseweb="notification"][kind="error"],
    div[data-testid="stNotification"] {
        background-color: rgba(248, 81, 73, 0.08) !important;
        border: 1px solid rgba(248, 81, 73, 0.3) !important;
        color: #ffa198 !important;
    }

    /* Success */
    .stAlert[kind="success"] {
        background-color: rgba(16, 185, 129, 0.08) !important;
        border: 1px solid rgba(16, 185, 129, 0.25) !important;
        color: #6ee7b7 !important;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: var(--accent-blue) !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #484f58; }

    /* ── Glass Card ── */
    .glass-card {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-lg) !important;
        padding: 1.4rem 1.5rem !important;
        margin-bottom: 1rem !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.3) !important;
    }

    /* ── Help text ── */
    .stTooltipHoverTarget small,
    [data-testid="InputInstructions"] {
        color: var(--text-muted) !important;
        font-size: 0.78rem !important;
    }

    /* ── Section Divider ── */
    hr {
        border-color: var(--border) !important;
    }

    /* ── Markdown text ── */
    .stMarkdown p, .stMarkdown li {
        color: var(--text-secondary) !important;
    }

    /* ── Column gap fix ── */
    [data-testid="column"] {
        padding: 0 0.5rem !important;
    }
    </style>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════
# GENERATE QUESTIONS
# ══════════════════════════════════════
def generate_questions_groq(job_title, job_description, num_questions):
    try:
        from groq import Groq
        from app.config import GROQ_API_KEY, GROQ_MODEL

        client = Groq(api_key=GROQ_API_KEY)
        prompt = f"""
You are a professional interviewer.
Generate exactly {num_questions} interview questions for:
Job Title: {job_title}
Job Description: {job_description}

Return ONLY a JSON array like this:
["Question 1", "Question 2", "Question 3"]
No extra text, just the JSON array.
"""
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=500
        )
        content = response.choices[0].message.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        questions = json.loads(content)
        return questions[:num_questions]

    except Exception as e:
        st.error(f"Question generation failed: {e}")
        return [
            "Tell me about yourself and your experience.",
            "What are your strongest technical skills?",
            "Describe a challenging project you worked on.",
            "Where do you see yourself in 5 years?",
            "Why should we hire you for this role?",
        ][:num_questions]


# ══════════════════════════════════════
# RENDER SETUP PAGE
# ══════════════════════════════════════
def render_setup():

    # Inject styles first
    inject_styles()

    page_header(
        "Interview Setup",
        "Fill in your details and let AI generate your personalized interview.",
        "⚙️"
    )

    # ── Step tracker ──
    step_tracker(
        ["Profile", "Job Details", "Preferences", "Ready"],
        current_step=0
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # FORM
    # ══════════════════════════════════════
    col_form, col_tips = st.columns([3, 2], gap="large")

    with col_form:

        # ── Section 1 — Candidate Info ──
        st.markdown("""
        <div class="glass-card">
            <div style="font-weight:600; font-size:0.78rem;
                        color:#8b949e; margin-bottom:1.2rem;
                        padding-bottom:0.7rem;
                        border-bottom:1px solid rgba(48,54,61,0.9);
                        text-transform:uppercase; letter-spacing:0.06em;">
                👤 &nbsp;Candidate Information
            </div>
        </div>
        """, unsafe_allow_html=True)

        candidate_name = st.text_input(
            "Full Name *",
            value=st.session_state.get("candidate_name", ""),
            placeholder="e.g. Ahmed Khan",
            help="Your full name for the report"
        )
        email = st.text_input(
            "Email Address",
            value=st.session_state.get("email", ""),
            placeholder="e.g. ahmed@email.com",
            help="Optional — used in report header"
        )

        experience = st.selectbox(
            "Experience Level *",
            ["Fresh Graduate", "1-2 Years", "3-5 Years", "5+ Years"],
            index=["Fresh Graduate","1-2 Years",
                   "3-5 Years","5+ Years"].index(
                st.session_state.get("experience", "Fresh Graduate")
            )
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Section 2 — Job Details ──
        st.markdown("""
        <div class="glass-card">
            <div style="font-weight:600; font-size:0.78rem;
                        color:#8b949e; margin-bottom:1.2rem;
                        padding-bottom:0.7rem;
                        border-bottom:1px solid rgba(48,54,61,0.9);
                        text-transform:uppercase; letter-spacing:0.06em;">
                💼 &nbsp;Job Details
            </div>
        </div>
        """, unsafe_allow_html=True)

        job_title = st.text_input(
            "Job Title *",
            value=st.session_state.get("job_title", ""),
            placeholder="e.g. Backend Software Engineer",
            help="The position you are practicing for"
        )

        job_description = st.text_area(
            "Job Description *",
            value=st.session_state.get("job_description", ""),
            placeholder="Paste the full job description here...\n\nInclude responsibilities, requirements, and skills needed.",
            height=160,
            help="The more detailed, the better AI questions will be"
        )

        domain = st.selectbox(
            "Interview Domain *",
            ["Mixed (HR + Technical)",
             "Technical Only",
             "HR & Behavioral Only",
             "Software Engineering",
             "Data Science & AI",
             "Frontend Development",
             "Backend Development",
             "DevOps & Cloud"],
            index=0,
            help="Select the type of interview"
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Section 3 — Preferences ──
        st.markdown("""
        <div class="glass-card">
            <div style="font-weight:600; font-size:0.78rem;
                        color:#8b949e; margin-bottom:1.2rem;
                        padding-bottom:0.7rem;
                        border-bottom:1px solid rgba(48,54,61,0.9);
                        text-transform:uppercase; letter-spacing:0.06em;">
                🎛️ &nbsp;Interview Preferences
            </div>
        </div>
        """, unsafe_allow_html=True)

        num_questions = st.select_slider(
            "Number of Questions",
            options=[3, 5, 7],
            value=st.session_state.get("num_questions", 3),
            help="More questions = longer interview session"
        )

        answer_duration = st.select_slider(
            "Answer Duration (seconds)",
            options=[20, 30, 45, 60],
            value=st.session_state.get("answer_duration", 30),
            help="Time allowed to answer each question"
        )

        total_sec = num_questions * answer_duration
        st.markdown(f"""
        <div style="background:rgba(59,130,246,0.06);
                    border:1px solid rgba(59,130,246,0.18);
                    border-radius:var(--radius-sm, 8px);
                    padding:0.75rem 1rem;
                    margin-top:0.4rem;
                    display:flex; align-items:center; gap:0.5rem;">
            <span style="font-size:0.82rem; color:#8b949e;">
                <span style="color:#e6edf3; font-weight:600;">{num_questions} questions</span>
                &nbsp;×&nbsp;
                <span style="color:#e6edf3; font-weight:600;">{answer_duration}s</span>
                &nbsp;=&nbsp;
                <span style="color:#3b82f6; font-weight:700; font-family:'DM Mono',monospace;">
                    ~{total_sec // 60}m {total_sec % 60:02d}s
                </span>
                &nbsp;total
            </span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Validation ──
        errors = []
        if not candidate_name.strip():
            errors.append("Full Name is required")
        if not job_title.strip():
            errors.append("Job Title is required")
        if not job_description.strip():
            errors.append("Job Description is required")

        if errors:
            for err in errors:
                st.error(f"⚠️  {err}")

        col_btn1, col_btn2 = st.columns([2, 1])

        with col_btn1:
            if st.button(
                "🚀  Generate Questions & Start",
                use_container_width=True,
                disabled=bool(errors)
            ):
                # Save to session state
                st.session_state.candidate_name   = candidate_name.strip()
                st.session_state.email            = email.strip()
                st.session_state.experience       = experience
                st.session_state.job_title        = job_title.strip()
                st.session_state.job_description  = job_description.strip()
                st.session_state.domain           = domain
                st.session_state.num_questions    = num_questions
                st.session_state.answer_duration  = answer_duration

                # Reset interview state
                st.session_state.current_question_index = 0
                st.session_state.results                = []
                st.session_state.interview_complete     = False
                st.session_state.pdf_path               = None

                # Generate questions
                with st.spinner("🤖  Generating your questions..."):
                    questions = generate_questions_groq(
                        job_title.strip(),
                        job_description.strip(),
                        num_questions
                    )
                    st.session_state.questions = questions

                st.success(f"✅  {len(questions)} questions ready!")
                st.balloons()

                import time
                time.sleep(1.2)

                st.session_state.page = "interview"
                st.rerun()

        with col_btn2:
            if st.button("🔄  Reset", use_container_width=True):
                for key in ["candidate_name","email","experience",
                            "job_title","job_description",
                            "domain","num_questions","answer_duration"]:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()

    # ══════════════════════════════════════
    # RIGHT COLUMN — TIPS
    # ══════════════════════════════════════
    with col_tips:

        tips_card([
            "Connect your webcam before starting",
            "Allow browser/app camera permission",
            "Sit in a well-lit area",
            "Position face in center of frame",
            "Keep camera at eye level",
        ], title="📷 Webcam Tips", icon="📷", color="#3b82f6")

        st.markdown("<br>", unsafe_allow_html=True)

        tips_card([
            "Use headphones to avoid echo",
            "Speak clearly and at normal pace",
            "Reduce background noise",
            "Test microphone before starting",
            "Speak English for best accuracy",
        ], title="🎙️ Microphone Tips", icon="🎙️", color="#10b981")

        st.markdown("<br>", unsafe_allow_html=True)

        tips_card([
            "Read each question fully first",
            "Structure answers using STAR method",
            "Maintain eye contact with camera",
            "Stay calm if you make a mistake",
            "Use specific examples in answers",
        ], title="💡 Interview Tips", icon="💡", color="#f59e0b")

        # ── Preview questions if already generated ──
        if st.session_state.get("questions"):
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
            <div class="glass-card"
                 style="border-color:rgba(16,185,129,0.25) !important;">
                <div style="font-weight:600; font-size:0.76rem;
                            color:#10b981; margin-bottom:0.9rem;
                            text-transform:uppercase; letter-spacing:0.06em;">
                    ✅ &nbsp;Questions Ready
                </div>
            """, unsafe_allow_html=True)

            for i, q in enumerate(st.session_state.questions, 1):
                st.markdown(f"""
                <div style="padding:0.45rem 0;
                            border-bottom:1px solid rgba(48,54,61,0.7);
                            font-size:0.82rem; color:#8b949e;
                            line-height:1.5;">
                    <span style="color:#3b82f6; font-weight:600;
                                 font-family:'DM Mono',monospace;">
                        Q{i}.
                    </span>
                    &nbsp;{q[:72]}{'…' if len(q) > 72 else ''}
                </div>
                """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)