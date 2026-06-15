# ═══════════════════════════════════════════════════════════
# about.py — About Project Page
# ═══════════════════════════════════════════════════════════
import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import page_header, labeled_divider

def render_about():

    page_header(
        "About This Project",
        "AI Agentic Voice & Video Interview Simulator — Final Year Project",
        "ℹ️"
    )

    # ══════════════════════════════════════
    # PROJECT OVERVIEW
    # ══════════════════════════════════════
    st.markdown("""
    <div style="
        background:linear-gradient(135deg,
            rgba(59,130,246,0.08),
            rgba(139,92,246,0.08));
        border:1px solid rgba(59,130,246,0.15);
        border-radius:20px;
        padding:2rem;
        margin-bottom:2rem;">
        <div style="font-family:'Space Grotesk',sans-serif;
                    font-size:1.5rem; font-weight:800;
                    color:#f8fafc; margin-bottom:0.8rem;">
            🤖 AI Agentic Voice &amp; Video Interview Simulator
        </div>
        <div style="font-size:0.95rem; color:#94a3b8;
                    line-height:1.8;">
            A complete AI-powered mock interview platform built as a
            Final Year Project for BSIT. The system combines computer
            vision, natural language processing, speech recognition,
            and generative AI to simulate a real interview experience
            and provide intelligent feedback to help candidates improve.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════
    # KEY FEATURES
    # ══════════════════════════════════════
    labeled_divider("Key Features")

    features = [
        ("🤖", "AI Question Generation",
         "Groq LLaMA 3.3 generates tailored interview questions based on job title and description in real time.",
         "#3b82f6"),
        ("😊", "Real-time Emotion Detection",
         "OpenCV Haar Cascade detects Happy, Neutral, Nervous, and Tired emotions frame by frame during the interview.",
         "#10b981"),
        ("🎙️", "Speech Recognition",
         "Google Speech Recognition API transcribes spoken answers using chunk-based processing for full accuracy.",
         "#8b5cf6"),
        ("📊", "NLP Evaluation",
         "Groq AI evaluates transcribed answers for relevance, quality, strengths, and areas of improvement.",
         "#ec4899"),
        ("🎥", "Video Recording",
         "OpenCV records the full interview session with emotion overlays and timer displayed on the webcam feed.",
         "#f59e0b"),
        ("📄", "PDF Report Generation",
         "ReportLab generates a professional multi-page PDF report with charts, scores, and personalized feedback.",
         "#06b6d4"),
    ]

    r1 = st.columns(3)
    for col, (icon, title, desc, color) in zip(r1, features[:3]):
        with col:
            st.markdown(f"""
            <div class="feature-card" style="height:180px;">
                <div style="font-size:1.8rem;margin-bottom:0.6rem;
                            filter:drop-shadow(0 0 8px {color}66);">
                    {icon}
                </div>
                <div style="font-weight:700;font-size:0.88rem;
                            color:#f8fafc;margin-bottom:0.4rem;">
                    {title}
                </div>
                <div style="font-size:0.78rem;color:#475569;
                            line-height:1.5;">
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    r2 = st.columns(3)
    for col, (icon, title, desc, color) in zip(r2, features[3:]):
        with col:
            st.markdown(f"""
            <div class="feature-card" style="height:180px;">
                <div style="font-size:1.8rem;margin-bottom:0.6rem;
                            filter:drop-shadow(0 0 8px {color}66);">
                    {icon}
                </div>
                <div style="font-weight:700;font-size:0.88rem;
                            color:#f8fafc;margin-bottom:0.4rem;">
                    {title}
                </div>
                <div style="font-size:0.78rem;color:#475569;
                            line-height:1.5;">
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # AI PIPELINE
    # ══════════════════════════════════════
    labeled_divider("AI Pipeline Architecture")

    pipeline = [
        ("1", "User Input",
         "Candidate enters job title and description into the Streamlit frontend.",
         "#3b82f6"),
        ("2", "Question Generation",
         "Groq LLaMA 3.3 AI generates tailored interview questions via API call.",
         "#8b5cf6"),
        ("3", "Live Interview",
         "User answers on camera. OpenCV records video and detects emotions per frame.",
         "#10b981"),
        ("4", "Audio Processing",
         "SoundDevice records audio simultaneously. Saved as WAV file with timestamp.",
         "#f59e0b"),
        ("5", "Transcription",
         "Google Speech API converts recorded audio to text in 8-second chunks.",
         "#ec4899"),
        ("6", "NLP Evaluation",
         "Groq AI evaluates the transcribed answer and returns score, feedback, strengths.",
         "#06b6d4"),
        ("7", "Scoring",
         "Confidence score is calculated from NLP, emotion, and face presence data.",
         "#f97316"),
        ("8", "Report",
         "ReportLab generates a professional PDF with all scores, charts, and feedback.",
         "#ef4444"),
    ]

    for i in range(0, len(pipeline), 2):
        cols = st.columns(2)
        for col, (num, title, desc, color) in zip(
            cols, pipeline[i:i+2]
        ):
            with col:
                st.markdown(f"""
                <div style="display:flex;gap:1rem;
                            padding:1rem;
                            background:rgba(255,255,255,0.02);
                            border:1px solid rgba(255,255,255,0.05);
                            border-radius:14px;
                            margin-bottom:0.75rem;">
                    <div style="
                        width:40px;height:40px;
                        border-radius:50%;
                        background:linear-gradient(135deg,
                            {color},{color}88);
                        display:flex;align-items:center;
                        justify-content:center;
                        font-weight:800;font-size:0.9rem;
                        color:white;flex-shrink:0;">
                        {num}
                    </div>
                    <div>
                        <div style="font-weight:700;
                                    font-size:0.88rem;
                                    color:#f8fafc;
                                    margin-bottom:0.25rem;">
                            {title}
                        </div>
                        <div style="font-size:0.78rem;
                                    color:#475569;
                                    line-height:1.5;">
                            {desc}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # SDLC PROCESS
    # ══════════════════════════════════════
    labeled_divider("Development Process — SDLC")

    sdlc = [
        ("📋", "Planning",
         "Identified problem, defined scope, selected tech stack, planned modules."),
        ("🔍", "Requirements",
         "Gathered functional and non-functional requirements for all 11 modules."),
        ("🎨", "Design",
         "Designed system architecture, module structure, UI wireframes, and data flow."),
        ("💻", "Implementation",
         "Built modules one by one: face detection → emotion → audio → NLP → PDF → UI."),
        ("🧪", "Testing",
         "Tested each module independently before integration. Fixed compatibility issues."),
        ("🚀", "Deployment",
         "Deployed on Streamlit. Final integration, documentation and polishing completed."),
    ]

    sdlc_cols = st.columns(3)
    for i, (icon, phase, desc) in enumerate(sdlc):
        with sdlc_cols[i % 3]:
            st.markdown(f"""
            <div style="padding:1rem;
                        background:rgba(255,255,255,0.02);
                        border:1px solid rgba(255,255,255,0.06);
                        border-radius:14px;
                        margin-bottom:0.75rem;
                        height:130px;">
                <div style="font-size:1.5rem;
                            margin-bottom:0.5rem;">{icon}</div>
                <div style="font-weight:700;font-size:0.88rem;
                            color:#3b82f6;margin-bottom:0.3rem;">
                    {phase}
                </div>
                <div style="font-size:0.78rem;color:#475569;
                            line-height:1.5;">
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # FUTURE ENHANCEMENTS
    # ══════════════════════════════════════
    labeled_divider("Future Enhancements")

    enhancements = [
        ("🎙️", "VAPI Voice Agent",
         "Integrate VAPI for AI voice agent that speaks questions aloud."),
        ("🧠", "Custom Emotion Model",
         "Train FER2013 custom model for better emotion accuracy."),
        ("📱", "Mobile App",
         "Build React Native or Flutter mobile version of the platform."),
        ("🌐", "Multi-language",
         "Support Urdu, Arabic, and other languages for transcription."),
        ("📊", "Advanced Analytics",
         "Add speaking speed analysis, pause detection, and eye contact scoring."),
        ("☁️", "Cloud Deployment",
         "Deploy on AWS or Azure with database storage for all users."),
    ]

    enh_cols = st.columns(3)
    for i, (icon, title, desc) in enumerate(enhancements):
        with enh_cols[i % 3]:
            st.markdown(f"""
            <div style="padding:1rem;
                        background:rgba(139,92,246,0.04);
                        border:1px solid rgba(139,92,246,0.12);
                        border-radius:14px;
                        margin-bottom:0.75rem;">
                <div style="font-size:1.4rem;
                            margin-bottom:0.4rem;">{icon}</div>
                <div style="font-weight:700;font-size:0.85rem;
                            color:#8b5cf6;margin-bottom:0.25rem;">
                    {title}
                </div>
                <div style="font-size:0.78rem;color:#475569;
                            line-height:1.5;">
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # DEVELOPER CARD
    # ══════════════════════════════════════
    labeled_divider("Developer")

    st.markdown("""
    <div style="
        max-width:500px;
        margin:0 auto;
        text-align:center;
        background:rgba(255,255,255,0.03);
        border:1px solid rgba(255,255,255,0.08);
        border-radius:20px;
        padding:2rem;">
        <div style="
            width:80px;height:80px;
            border-radius:50%;
            background:linear-gradient(135deg,#3b82f6,#8b5cf6);
            display:flex;align-items:center;
            justify-content:center;
            margin:0 auto 1rem;
            font-size:2rem;">
            👨‍💻
        </div>
        <div style="font-family:'Space Grotesk',sans-serif;
                    font-size:1.2rem;font-weight:800;
                    color:#f8fafc;margin-bottom:0.3rem;">
            Muhammad Imtiaz
        </div>
        <div style="font-size:0.85rem;color:#475569;
                    margin-bottom:1rem;">
            Bachelor of Science in Information Technology
        </div>
        <div style="display:flex;justify-content:center;
                    gap:0.5rem;flex-wrap:wrap;">
            <span style="background:rgba(59,130,246,0.1);
                         border:1px solid rgba(59,130,246,0.2);
                         color:#3b82f6;padding:0.25rem 0.75rem;
                         border-radius:999px;font-size:0.78rem;
                         font-weight:600;">Python</span>
            <span style="background:rgba(16,185,129,0.1);
                         border:1px solid rgba(16,185,129,0.2);
                         color:#10b981;padding:0.25rem 0.75rem;
                         border-radius:999px;font-size:0.78rem;
                         font-weight:600;">AI/ML</span>
            <span style="background:rgba(139,92,246,0.1);
                         border:1px solid rgba(139,92,246,0.2);
                         color:#8b5cf6;padding:0.25rem 0.75rem;
                         border-radius:999px;font-size:0.78rem;
                         font-weight:600;">Streamlit</span>
            <span style="background:rgba(236,72,153,0.1);
                         border:1px solid rgba(236,72,153,0.2);
                         color:#ec4899;padding:0.25rem 0.75rem;
                         border-radius:999px;font-size:0.78rem;
                         font-weight:600;">OpenCV</span>
            <span style="background:rgba(245,158,11,0.1);
                         border:1px solid rgba(245,158,11,0.2);
                         color:#f59e0b;padding:0.25rem 0.75rem;
                         border-radius:999px;font-size:0.78rem;
                         font-weight:600;">NLP</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)