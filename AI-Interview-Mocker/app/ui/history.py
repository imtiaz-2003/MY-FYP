# ═══════════════════════════════════════════════════════════
# history.py — Interview History Page
# ═══════════════════════════════════════════════════════════
import streamlit as st
import os
import sys
import json
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import (
    page_header, labeled_divider,
    emotion_pie_chart, scores_bar_chart,
    grade_badge, tips_card
)

# ══════════════════════════════════════
# LOAD ALL INTERVIEWS
# ══════════════════════════════════════
def load_all_interviews():
    reports_dir = "reports"
    interviews  = []

    if not os.path.exists(reports_dir):
        return interviews

    files = sorted([
        f for f in os.listdir(reports_dir)
        if f.startswith("interview_") and f.endswith(".json")
    ], reverse=True)

    for fname in files:
        path = os.path.join(reports_dir, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["_file"] = fname
                data["_path"] = path
                interviews.append(data)
        except Exception:
            continue

    return interviews

# ══════════════════════════════════════
# FORMAT DATE
# ══════════════════════════════════════
def format_date(timestamp):
    try:
        dt = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
        return dt.strftime("%b %d, %Y — %I:%M %p")
    except:
        return timestamp

# ══════════════════════════════════════
# GET GRADE
# ══════════════════════════════════════
def get_grade(score):
    if score >= 80:   return "A — Excellent"
    elif score >= 65: return "B — Good"
    elif score >= 50: return "C — Average"
    elif score >= 35: return "D — Below Average"
    else:             return "F — Needs Improvement"

# ══════════════════════════════════════
# RENDER HISTORY PAGE
# ══════════════════════════════════════
def render_history():

    page_header(
        "Interview History",
        "Review your past interview sessions, scores and feedback.",
        "📋"
    )

    interviews = load_all_interviews()

    if not interviews:
        # ── Empty state ──
        st.markdown("""
        <div style="text-align:center; padding:4rem 1rem;">
            <div style="font-size:3.5rem; margin-bottom:1rem;">📭</div>
            <div style="font-family:'Space Grotesk',sans-serif;
                        font-size:1.4rem; font-weight:700;
                        color:#f8fafc; margin-bottom:0.5rem;">
                No interviews yet
            </div>
            <div style="font-size:0.95rem; color:#475569;
                        margin-bottom:1.5rem;">
                Complete your first interview to see history here.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🎤 Start First Interview",
                     use_container_width=False):
            st.session_state.page = "setup"
            st.rerun()
        return

    # ══════════════════════════════════════
    # STATS OVERVIEW
    # ══════════════════════════════════════
    total     = len(interviews)
    scores    = [
        i.get("final_score", 0) for i in interviews
        if i.get("final_score")
    ]
    avg_score = round(sum(scores)/len(scores), 1) if scores else 0
    best      = max(scores) if scores else 0
    total_q   = sum(
        len(i.get("results", [])) for i in interviews
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("📋 Total Interviews", total)
    with c2:
        st.metric("📈 Average Score", f"{avg_score}/100")
    with c3:
        st.metric("🏆 Best Score", f"{best}/100")
    with c4:
        st.metric("❓ Total Questions", total_q)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # SEARCH + FILTER
    # ══════════════════════════════════════
    labeled_divider("Filter & Search")

    col_search, col_sort, col_filter = st.columns([3,2,2])

    with col_search:
        search = st.text_input(
            "🔍 Search by job title",
            placeholder="e.g. Backend Engineer...",
            label_visibility="collapsed"
        )

    with col_sort:
        sort_by = st.selectbox(
            "Sort by",
            ["Newest First", "Oldest First",
             "Highest Score", "Lowest Score"],
            label_visibility="collapsed"
        )

    with col_filter:
        grade_filter = st.selectbox(
            "Filter by grade",
            ["All Grades", "A", "B", "C", "D", "F"],
            label_visibility="collapsed"
        )

    # ── Apply filters ──
    filtered = interviews.copy()

    if search:
        filtered = [
            i for i in filtered
            if search.lower() in
               i.get("job_title","").lower()
        ]

    if grade_filter != "All Grades":
        filtered = [
            i for i in filtered
            if get_grade(
                i.get("final_score",0)
            ).startswith(grade_filter)
        ]

    # ── Apply sort ──
    if sort_by == "Newest First":
        filtered = sorted(
            filtered,
            key=lambda x: x.get("timestamp",""),
            reverse=True
        )
    elif sort_by == "Oldest First":
        filtered = sorted(
            filtered,
            key=lambda x: x.get("timestamp","")
        )
    elif sort_by == "Highest Score":
        filtered = sorted(
            filtered,
            key=lambda x: x.get("final_score", 0),
            reverse=True
        )
    elif sort_by == "Lowest Score":
        filtered = sorted(
            filtered,
            key=lambda x: x.get("final_score", 0)
        )

    st.markdown(f"""
    <div style="font-size:0.8rem; color:#475569;
                margin:0.5rem 0 1rem;">
        Showing {len(filtered)} of {total} interviews
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════
    # INTERVIEW CARDS
    # ══════════════════════════════════════
    if not filtered:
        st.info("No interviews match your search.")
        return

    for interview in filtered:
        job_title   = interview.get("job_title",   "Unknown")
        timestamp   = interview.get("timestamp",   "")
        final_score = interview.get("final_score", 0)
        results     = interview.get("results",     [])
        grade       = get_grade(final_score)
        date_str    = format_date(timestamp)
        num_q       = len(results)

        grade_letter = grade[0]
        grade_colors = {
            "A": "#10b981", "B": "#3b82f6",
            "C": "#f59e0b", "D": "#f97316",
            "F": "#ef4444"
        }
        color = grade_colors.get(grade_letter, "#ef4444")

        # ── Card ──
        with st.expander(
            f"💼 {job_title}  |  "
            f"Score: {final_score}/100  |  "
            f"Grade: {grade_letter}  |  "
            f"{date_str}",
            expanded=False
        ):
            col_info, col_chart = st.columns([1, 1])

            with col_info:
                # ── Header ──
                st.markdown(f"""
                <div style="margin-bottom:1rem;">
                    <div style="font-family:'Space Grotesk',sans-serif;
                                font-size:1.2rem; font-weight:800;
                                color:#f8fafc; margin-bottom:0.3rem;">
                        💼 {job_title}
                    </div>
                    <div style="font-size:0.82rem; color:#475569;">
                        📅 {date_str}
                        &nbsp;|&nbsp;
                        ❓ {num_q} Questions
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # ── Score cards ──
                avg_nlp = interview.get("avg_nlp_score", 0)
                avg_emo = interview.get("avg_emotion_score", 0)

                sc1, sc2, sc3 = st.columns(3)
                with sc1:
                    st.markdown(f"""
                    <div style="text-align:center;padding:0.7rem;
                                background:{color}11;
                                border:1px solid {color}33;
                                border-radius:12px;">
                        <div style="font-size:0.68rem;color:#475569;
                                    font-weight:600;">FINAL</div>
                        <div style="font-family:'Space Grotesk';
                                    font-size:1.5rem;font-weight:800;
                                    color:{color};">{final_score}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with sc2:
                    st.markdown(f"""
                    <div style="text-align:center;padding:0.7rem;
                                background:rgba(59,130,246,0.08);
                                border:1px solid rgba(59,130,246,0.2);
                                border-radius:12px;">
                        <div style="font-size:0.68rem;color:#475569;
                                    font-weight:600;">NLP</div>
                        <div style="font-family:'Space Grotesk';
                                    font-size:1.5rem;font-weight:800;
                                    color:#3b82f6;">{avg_nlp}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with sc3:
                    st.markdown(f"""
                    <div style="text-align:center;padding:0.7rem;
                                background:rgba(16,185,129,0.08);
                                border:1px solid rgba(16,185,129,0.2);
                                border-radius:12px;">
                        <div style="font-size:0.68rem;color:#475569;
                                    font-weight:600;">EMOTION</div>
                        <div style="font-family:'Space Grotesk';
                                    font-size:1.5rem;font-weight:800;
                                    color:#10b981;">{avg_emo}</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # ── Per question scores ──
                st.markdown("""
                <div style="font-weight:700;font-size:0.83rem;
                            color:#94a3b8;margin-bottom:0.5rem;">
                    Question Scores
                </div>
                """, unsafe_allow_html=True)

                for j, r in enumerate(results, 1):
                    q_score = r.get(
                        "evaluation",{}
                    ).get("score", 0)
                    q_color = (
                        "#10b981" if q_score >= 70 else
                        "#f59e0b" if q_score >= 50 else
                        "#ef4444"
                    )
                    q_text = r.get("question","")[:50]

                    st.markdown(f"""
                    <div style="display:flex;
                                justify-content:space-between;
                                align-items:center;
                                padding:0.35rem 0;
                                border-bottom:1px solid
                                rgba(255,255,255,0.04);">
                        <span style="font-size:0.8rem;
                                     color:#475569;">
                            Q{j}. {q_text}...
                        </span>
                        <span style="font-weight:700;
                                     font-size:0.85rem;
                                     color:{q_color};">
                            {q_score}/100
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

            with col_chart:
                # ── Emotion pie ──
                all_emotions = {}
                for r in results:
                    for emo, pct in r.get(
                        "emotion_summary",{}
                    ).items():
                        all_emotions[emo] = (
                            all_emotions.get(emo,0) + pct
                        )

                n = max(len(results), 1)
                avg_emotions = {
                    k: round(v/n,1)
                    for k,v in all_emotions.items()
                }

                if avg_emotions:
                    emotion_pie_chart(
                        avg_emotions,
                        "Emotion Distribution"
                    )

            # ── Actions ──
            st.markdown("<br>", unsafe_allow_html=True)
            act1, act2, act3 = st.columns(3)

            with act1:
                # Check for PDF
                pdf_file = os.path.join(
                    "reports",
                    f"report_{timestamp}.pdf"
                )
                if os.path.exists(pdf_file):
                    with open(pdf_file, "rb") as f:
                        st.download_button(
                            "⬇️ Download PDF",
                            f,
                            file_name=f"report_{job_title.replace(' ','_')}.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                            key=f"dl_{timestamp}"
                        )
                else:
                    if st.button(
                        "📄 Generate PDF",
                        use_container_width=True,
                        key=f"gen_{timestamp}"
                    ):
                        # Load this interview into session
                        st.session_state.results    = results
                        st.session_state.job_title  = job_title
                        with st.spinner("Generating PDF..."):
                            from app.feedback.pdf_report \
                                import generate_pdf_report
                            pdf_path = generate_pdf_report(
                                interview_path=interview["_path"]
                            )
                        if pdf_path:
                            st.success("✅ PDF ready!")
                            st.rerun()

            with act2:
                if st.button(
                    "📊 View Full Results",
                    use_container_width=True,
                    key=f"view_{timestamp}"
                ):
                    # Load into session and go to results
                    st.session_state.results   = results
                    st.session_state.job_title = job_title
                    st.session_state.candidate_name = \
                        interview.get("candidate_name","Candidate")
                    st.session_state.interview_complete = True
                    st.session_state.page = "results"
                    st.rerun()

            with act3:
                if st.button(
                    "🔁 Retry Interview",
                    use_container_width=True,
                    key=f"retry_{timestamp}"
                ):
                    st.session_state.job_title       = job_title
                    st.session_state.job_description = \
                        interview.get("job_description","")
                    st.session_state.page = "setup"
                    st.rerun()

            st.markdown(f"""
            <div style="font-size:0.72rem;color:#1e293b;
                        margin-top:0.5rem;text-align:right;">
                File: {interview.get('_file','')}
            </div>
            """, unsafe_allow_html=True)