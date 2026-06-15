# ═══════════════════════════════════════════════════════════
# results.py — Results Analytics Dashboard
# ═══════════════════════════════════════════════════════════
import streamlit as st
import os
import sys
import json
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import (
    page_header, score_gauge, scores_bar_chart,
    emotion_pie_chart, radar_chart, grade_badge,
    labeled_divider, strengths_improvements,
    tips_card, history_card
)

# ══════════════════════════════════════
# CALCULATE SUMMARY FROM RESULTS
# ══════════════════════════════════════
def calculate_summary(results, job_title):
    n = len(results)
    if n == 0:
        return None

    per_question = []
    total_emotion_summary = {}

    for r in results:
        evaluation      = r.get("evaluation", {})
        emotion_summary = r.get("emotion_summary", {})
        nlp_score       = evaluation.get("score", 0)
        emotion_score   = r.get("emotion_score", 0)

        # Confidence score
        happy   = emotion_summary.get("Happy",   0)
        neutral = emotion_summary.get("Neutral", 0)
        nervous = emotion_summary.get("Nervous", 0)
        tired   = emotion_summary.get("Tired",   0)
        no_face = emotion_summary.get("No Face", 0)

        emotion_calc = min(100,
            happy*1.0 + neutral*0.8 +
            nervous*0.2 + tired*0.3
        )
        face_score   = max(0, 100 - no_face)
        conf_score   = round(
            (emotion_calc*0.4) +
            (nlp_score*0.4)    +
            (face_score*0.2), 1
        )

        if conf_score >= 80:
            conf_level = "High"
            conf_tip   = "Excellent confidence!"
        elif conf_score >= 60:
            conf_level = "Medium"
            conf_tip   = "Work on staying calm."
        elif conf_score >= 40:
            conf_level = "Low"
            conf_tip   = "Focus on eye contact."
        else:
            conf_level = "Very Low"
            conf_tip   = "Practice regularly."

        per_question.append({
            "question"       : r.get("question", ""),
            "user_answer"    : r.get("user_answer", ""),
            "nlp_score"      : nlp_score,
            "emotion_score"  : emotion_score,
            "audio_path"     : r.get("audio_path", ""),
            "video_path"     : r.get("video_path", ""),
            "feedback"       : evaluation.get("feedback", ""),
            "strengths"      : evaluation.get("strengths", []),
            "improvements"   : evaluation.get("missing_points", []),
            "relevance"      : evaluation.get("relevance", "N/A"),
            "emotion_summary": emotion_summary,
            "confidence"     : {
                "confidence_score": conf_score,
                "confidence_level": conf_level,
                "tip"             : conf_tip,
            }
        })

        # Merge emotion summaries
        for emo, pct in emotion_summary.items():
            total_emotion_summary[emo] = (
                total_emotion_summary.get(emo, 0) + pct
            )

    # Average emotion summary
    avg_emotion_summary = {
        k: round(v/n, 1)
        for k, v in total_emotion_summary.items()
    }

    avg_nlp     = round(sum(
        q["nlp_score"] for q in per_question
    ) / n, 1)
    avg_emotion = round(sum(
        q["emotion_score"] for q in per_question
    ) / n, 1)
    avg_conf    = round(sum(
        q["confidence"]["confidence_score"]
        for q in per_question
    ) / n, 1)
    final_score = round(
        (avg_nlp*0.5) + (avg_conf*0.3) + (avg_emotion*0.2), 1
    )

    if final_score >= 80:   grade = "A — Excellent"
    elif final_score >= 65: grade = "B — Good"
    elif final_score >= 50: grade = "C — Average"
    elif final_score >= 35: grade = "D — Below Average"
    else:                   grade = "F — Needs Improvement"

    return {
        "final_score"        : final_score,
        "grade"              : grade,
        "avg_nlp"            : avg_nlp,
        "avg_emotion"        : avg_emotion,
        "avg_confidence"     : avg_conf,
        "per_question"       : per_question,
        "avg_emotion_summary": avg_emotion_summary,
    }

# ══════════════════════════════════════
# GENERATE PDF
# ══════════════════════════════════════
def generate_pdf(timestamp=None):
    try:
        from app.feedback.pdf_report import generate_pdf_report
        pdf_path = generate_pdf_report()
        return pdf_path
    except Exception as e:
        st.error(f"PDF generation failed: {e}")
        return None

# ══════════════════════════════════════
# GENERATE AI FEEDBACK
# ══════════════════════════════════════
def generate_ai_feedback(summary, job_title):
    try:
        from groq import Groq
        from app.config import GROQ_API_KEY, GROQ_MODEL

        client = Groq(api_key=GROQ_API_KEY)
        prompt = f"""
You are a professional interview coach.
Candidate interviewed for: {job_title}
Final Score: {summary['final_score']}/100
Grade: {summary['grade']}
NLP Score: {summary['avg_nlp']}/100
Emotion Score: {summary['avg_emotion']}/100
Confidence: {summary['avg_confidence']}/100

Return ONLY a JSON object:
{{
    "overall_feedback"   : "2-3 sentence summary",
    "top_strengths"      : ["s1","s2","s3"],
    "top_improvements"   : ["i1","i2","i3"],
    "communication_tips" : ["t1","t2"],
    "technical_tips"     : ["t1","t2"],
    "confidence_tips"    : ["t1","t2"],
    "action_plan"        : ["a1","a2","a3"],
    "encouragement"      : "one motivational sentence"
}}
"""
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=600
        )
        content = response.choices[0].message.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        return json.loads(content)

    except Exception as e:
        return None

# ══════════════════════════════════════
# RENDER RESULTS PAGE
# ══════════════════════════════════════
def render_results():

    # ── Guard ──
    results   = st.session_state.get("results", [])
    job_title = st.session_state.get("job_title", "Interview")
    candidate = st.session_state.get("candidate_name", "Candidate")

    if not results:
        st.warning("⚠️ No results found. Complete an interview first.")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Go to Setup"):
                st.session_state.page = "setup"
                st.rerun()
        with col2:
            if st.button("📋 View History"):
                st.session_state.page = "history"
                st.rerun()
        return

    # ── Calculate summary ──
    summary = calculate_summary(results, job_title)
    if not summary:
        st.error("Could not calculate summary.")
        return

    page_header(
        "Results Dashboard",
        f"Interview analysis for {candidate} — {job_title}",
        "📊"
    )

    # ══════════════════════════════════════
    # TOP SCORE SECTION
    # ══════════════════════════════════════
    col_score, col_grade, col_actions = st.columns([2,1,2])

    with col_score:
        final = summary["final_score"]
        color = (
            "#10b981" if final >= 75 else
            "#f59e0b" if final >= 50 else
            "#ef4444"
        )
        st.markdown(f"""
        <div style="text-align:center; padding:1.5rem;
                    background:linear-gradient(135deg,
                        rgba(59,130,246,0.08),
                        rgba(139,92,246,0.08));
                    border:1px solid rgba(59,130,246,0.15);
                    border-radius:20px;">
            <div style="font-size:0.78rem; color:#475569;
                        font-weight:700; text-transform:uppercase;
                        letter-spacing:0.1em; margin-bottom:0.5rem;">
                Final Score
            </div>
            <div style="font-family:'Space Grotesk',sans-serif;
                        font-size:4rem; font-weight:900;
                        color:{color}; line-height:1;">
                {final}
            </div>
            <div style="font-size:0.9rem; color:#475569;
                        margin-top:0.3rem;">
                out of 100
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_grade:
        grade_badge(summary["grade"])

    with col_actions:
        st.markdown("""
        <div style="padding:0.5rem 0;">
            <div style="font-size:0.78rem; color:#475569;
                        font-weight:700; text-transform:uppercase;
                        letter-spacing:0.08em; margin-bottom:0.8rem;">
                Actions
            </div>
        </div>
        """, unsafe_allow_html=True)

        # PDF generation
        if st.button(
            "📄 Generate PDF Report",
            use_container_width=True
        ):
            with st.spinner("Generating PDF..."):
                pdf_path = generate_pdf()
            if pdf_path:
                st.session_state.pdf_path = pdf_path
                st.success("✅ PDF ready!")

        # PDF download
        pdf_path = st.session_state.get("pdf_path")
        if pdf_path and os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF Report",
                    f,
                    file_name=f"interview_report_{job_title.replace(' ','_')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        if st.button(
            "🔄 Start New Interview",
            use_container_width=True
        ):
            for key in ["results","questions","current_question_index",
                        "interview_complete","pdf_path",
                        "recording_state","current_transcript",
                        "current_evaluation"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.page = "setup"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # SCORE METRICS ROW
    # ══════════════════════════════════════
    labeled_divider("Score Breakdown")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("📝 NLP Score",
                  f"{summary['avg_nlp']}/100")
    with c2:
        st.metric("😊 Emotion Score",
                  f"{summary['avg_emotion']}/100")
    with c3:
        st.metric("💪 Confidence",
                  f"{summary['avg_confidence']}/100")
    with c4:
        st.metric("❓ Questions",
                  f"{len(results)}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # CHARTS ROW
    # ══════════════════════════════════════
    labeled_divider("Performance Analytics")

    tab1, tab2, tab3 = st.tabs([
        "📊 Score Gauges",
        "📈 Question Comparison",
        "🎭 Emotion Analysis"
    ])

    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1:
            score_gauge(
                summary["avg_nlp"],
                "NLP Score", 200
            )
        with c2:
            score_gauge(
                summary["avg_confidence"],
                "Confidence", 200
            )
        with c3:
            score_gauge(
                summary["avg_emotion"],
                "Emotion Score", 200
            )

        # Radar chart
        radar_chart({
            "NLP Quality"    : summary["avg_nlp"],
            "Confidence"     : summary["avg_confidence"],
            "Emotion"        : summary["avg_emotion"],
            "Communication"  : round(
                (summary["avg_nlp"]+summary["avg_confidence"])/2, 1
            ),
            "Overall"        : summary["final_score"],
        }, "Overall Performance Radar")

    with tab2:
        scores_bar_chart(summary["per_question"])

        # Table summary
        st.markdown("""
        <div style="font-weight:700; font-size:0.88rem;
                    color:#f8fafc; margin:1rem 0 0.5rem;">
            Per Question Summary
        </div>
        """, unsafe_allow_html=True)

        for i, q in enumerate(summary["per_question"], 1):
            nlp  = q["nlp_score"]
            conf = q["confidence"]["confidence_score"]
            emo  = q["emotion_score"]
            comb = round((nlp*0.5)+(conf*0.3)+(emo*0.2), 1)

            color = (
                "#10b981" if comb >= 70 else
                "#f59e0b" if comb >= 50 else
                "#ef4444"
            )
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;
                        align-items:center;padding:0.6rem 0.8rem;
                        background:rgba(255,255,255,0.02);
                        border:1px solid rgba(255,255,255,0.05);
                        border-radius:10px;margin-bottom:0.4rem;">
                <div style="font-size:0.85rem;color:#94a3b8;flex:3;">
                    <b style="color:#3b82f6;">Q{i}.</b>
                    {q['question'][:60]}...
                </div>
                <div style="display:flex;gap:1rem;flex-shrink:0;">
                    <span style="font-size:0.8rem;color:#475569;">
                        NLP: <b style="color:#f8fafc;">{nlp}</b>
                    </span>
                    <span style="font-size:0.8rem;color:#475569;">
                        Conf: <b style="color:#f8fafc;">{conf}</b>
                    </span>
                    <span style="font-family:'Space Grotesk';
                                 font-weight:800;color:{color};">
                        {comb}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            emotion_pie_chart(
                summary["avg_emotion_summary"],
                "Average Emotion Distribution"
            )
        with c2:
            # Emotion breakdown per question
            st.markdown("""
            <div style="font-weight:700;font-size:0.88rem;
                        color:#f8fafc;margin-bottom:0.8rem;">
                Emotions Per Question
            </div>
            """, unsafe_allow_html=True)

            emotion_colors = {
                "Happy"  : "#10b981",
                "Neutral": "#3b82f6",
                "Tired"  : "#f59e0b",
                "Nervous": "#ef4444",
                "No Face": "#475569",
            }

            for i, q in enumerate(summary["per_question"], 1):
                emo_sum = q.get("emotion_summary", {})
                top_emo = max(emo_sum, key=emo_sum.get) \
                          if emo_sum else "N/A"
                c       = emotion_colors.get(top_emo, "#94a3b8")

                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;
                            align-items:center;
                            padding:0.5rem 0.8rem;
                            border-bottom:1px solid rgba(255,255,255,0.05);">
                    <span style="font-size:0.83rem;color:#94a3b8;">
                        Q{i}
                    </span>
                    <span style="font-size:0.8rem;color:{c};
                                 font-weight:700;
                                 background:{c}22;
                                 padding:0.2rem 0.6rem;
                                 border-radius:999px;">
                        {top_emo}
                    </span>
                    <span style="font-size:0.8rem;color:#475569;">
                        {emo_sum.get(top_emo,0):.0f}%
                    </span>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # PER QUESTION DETAILED ANALYSIS
    # ══════════════════════════════════════
    labeled_divider("Detailed Question Analysis")

    for i, q in enumerate(summary["per_question"], 1):
        with st.expander(
            f"❓ Q{i}: {q['question'][:65]}...",
            expanded=(i == 1)
        ):
            # Question + Answer
            st.markdown(f"""
            <div class="question-card" style="margin-bottom:1rem;">
                <div class="question-number">Question {i}</div>
                <div class="question-text">{q['question']}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div style="font-weight:600;font-size:0.85rem;
                        color:#94a3b8;margin-bottom:0.3rem;">
                📝 Your Transcribed Answer:
            </div>
            """, unsafe_allow_html=True)

            answer = q.get("user_answer","No answer recorded")
            st.markdown(f"""
            <div class="transcript-box">{answer}</div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Scores
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                nlp = q["nlp_score"]
                c   = ("#10b981" if nlp>=70 else
                       "#f59e0b" if nlp>=50 else "#ef4444")
                st.markdown(f"""
                <div style="text-align:center;padding:0.8rem;
                            background:{c}11;border:1px solid {c}33;
                            border-radius:12px;">
                    <div style="font-size:0.72rem;color:#475569;
                                font-weight:600;">NLP SCORE</div>
                    <div style="font-family:'Space Grotesk';
                                font-size:1.6rem;font-weight:800;
                                color:{c};">{nlp}</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                emo = q["emotion_score"]
                c   = ("#10b981" if emo>=70 else
                       "#f59e0b" if emo>=50 else "#ef4444")
                st.markdown(f"""
                <div style="text-align:center;padding:0.8rem;
                            background:{c}11;border:1px solid {c}33;
                            border-radius:12px;">
                    <div style="font-size:0.72rem;color:#475569;
                                font-weight:600;">EMOTION</div>
                    <div style="font-family:'Space Grotesk';
                                font-size:1.6rem;font-weight:800;
                                color:{c};">{emo}</div>
                </div>
                """, unsafe_allow_html=True)
            with c3:
                conf = q["confidence"]["confidence_score"]
                c    = ("#10b981" if conf>=70 else
                        "#f59e0b" if conf>=50 else "#ef4444")
                st.markdown(f"""
                <div style="text-align:center;padding:0.8rem;
                            background:{c}11;border:1px solid {c}33;
                            border-radius:12px;">
                    <div style="font-size:0.72rem;color:#475569;
                                font-weight:600;">CONFIDENCE</div>
                    <div style="font-family:'Space Grotesk';
                                font-size:1.6rem;font-weight:800;
                                color:{c};">{conf}</div>
                </div>
                """, unsafe_allow_html=True)
            with c4:
                rel = q.get("relevance","N/A")
                st.markdown(f"""
                <div style="text-align:center;padding:0.8rem;
                            background:rgba(59,130,246,0.08);
                            border:1px solid rgba(59,130,246,0.2);
                            border-radius:12px;">
                    <div style="font-size:0.72rem;color:#475569;
                                font-weight:600;">RELEVANCE</div>
                    <div style="font-family:'Space Grotesk';
                                font-size:1.1rem;font-weight:800;
                                color:#3b82f6;">{rel}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Feedback
            feedback = q.get("feedback","")
            if feedback:
                st.info(f"💡 **AI Feedback:** {feedback}")

            # Strengths + Improvements
            strengths_improvements(
                q.get("strengths",[]),
                q.get("improvements",[])
            )

            # Confidence tip
            tip = q["confidence"].get("tip","")
            if tip:
                st.markdown(f"""
                <div style="background:rgba(245,158,11,0.06);
                            border:1px solid rgba(245,158,11,0.2);
                            border-radius:10px;
                            padding:0.7rem 1rem;
                            margin-top:0.7rem;
                            font-size:0.85rem;color:#94a3b8;">
                    💪 <b style="color:#f59e0b;">Confidence Tip:</b>
                    {tip}
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # AI COACHING FEEDBACK
    # ══════════════════════════════════════
    labeled_divider("AI Coaching Feedback")

    if st.button(
        "🤖 Generate Personalized Coaching Feedback",
        use_container_width=False
    ):
        with st.spinner(
            "🤖 AI is analyzing your performance..."
        ):
            feedback = generate_ai_feedback(summary, job_title)
            st.session_state.ai_feedback = feedback

    ai_feedback = st.session_state.get("ai_feedback")

    if ai_feedback:
        # Overall
        overall = ai_feedback.get("overall_feedback","")
        if overall:
            st.markdown(f"""
            <div class="glass-card"
                 style="border-color:rgba(59,130,246,0.2);
                        margin-bottom:1rem;">
                <div style="font-weight:700;font-size:0.88rem;
                            color:#3b82f6;margin-bottom:0.6rem;">
                    📋 Overall Performance
                </div>
                <div style="font-size:0.92rem;color:#94a3b8;
                            line-height:1.7;">
                    {overall}
                </div>
            </div>
            """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            tips_card(
                ai_feedback.get("top_strengths",[]),
                "Top Strengths", "✅", "#10b981"
            )
            tips_card(
                ai_feedback.get("communication_tips",[]),
                "Communication Tips", "🗣️", "#3b82f6"
            )
            tips_card(
                ai_feedback.get("confidence_tips",[]),
                "Confidence Tips", "💪", "#f59e0b"
            )

        with c2:
            tips_card(
                ai_feedback.get("top_improvements",[]),
                "Areas to Improve", "⚠️", "#ef4444"
            )
            tips_card(
                ai_feedback.get("technical_tips",[]),
                "Technical Tips", "💻", "#8b5cf6"
            )

            # Action plan
            action_plan = ai_feedback.get("action_plan",[])
            if action_plan:
                items = "".join([
                    f'<div style="display:flex;gap:0.7rem;'
                    f'padding:0.4rem 0;'
                    f'border-bottom:1px solid rgba(255,255,255,0.05);">'
                    f'<span style="color:#3b82f6;font-weight:700;'
                    f'min-width:20px;">{j}.</span>'
                    f'<span style="font-size:0.85rem;color:#94a3b8;">'
                    f'{a}</span></div>'
                    for j, a in enumerate(action_plan, 1)
                ])
                st.markdown(f"""
                <div class="glass-card">
                    <div style="font-weight:700;font-size:0.88rem;
                                color:#f8fafc;margin-bottom:0.8rem;">
                        📅 Action Plan
                    </div>
                    {items}
                </div>
                """, unsafe_allow_html=True)

        # Encouragement
        enc = ai_feedback.get("encouragement","")
        if enc:
            st.markdown(f"""
            <div style="text-align:center;
                        background:linear-gradient(135deg,
                            rgba(59,130,246,0.08),
                            rgba(139,92,246,0.08));
                        border:1px solid rgba(139,92,246,0.2);
                        border-radius:16px;
                        padding:1.5rem;
                        margin-top:1rem;">
                <div style="font-size:1.4rem;margin-bottom:0.5rem;">
                    🌟
                </div>
                <div style="font-family:'Space Grotesk',sans-serif;
                            font-size:1.05rem;font-weight:600;
                            color:#f8fafc;font-style:italic;
                            line-height:1.6;">
                    "{enc}"
                </div>
            </div>
            """, unsafe_allow_html=True)