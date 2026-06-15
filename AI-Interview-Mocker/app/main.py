# ═══════════════════════════════════════════════════════════
# main.py — Streamlit Entry Point
# ═══════════════════════════════════════════════════════════
import streamlit as st
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# ══════════════════════════════════════
# PAGE CONFIG — MUST BE FIRST
# ══════════════════════════════════════
st.set_page_config(
    page_title            = "AI Mock Interviewer",
    page_icon             = "🤖",
    layout                = "wide",
    initial_sidebar_state = "expanded",
    menu_items={
        "Get Help"    : None,
        "Report a bug": None,
        "About"       : "AI Mock Interview Simulator"
    }
)

# ══════════════════════════════════════
# IMPORTS
# ══════════════════════════════════════
from app.ui.styles     import inject_css
from app.ui.components import render_sidebar
from app.ui.home       import render_home
from app.ui.setup      import render_setup
from app.ui.interview  import render_interview
from app.ui.results    import render_results
from app.ui.history    import render_history
from app.ui.about      import render_about
from app.ui.settings   import render_settings

# ══════════════════════════════════════
# INJECT GLOBAL CSS
# ══════════════════════════════════════
inject_css(st)

# ══════════════════════════════════════
# INITIALIZE SESSION STATE
# ══════════════════════════════════════
defaults = {
    "page"                   : "home",
    "candidate_name"         : "",
    "email"                  : "",
    "experience"             : "Fresh Graduate",
    "job_title"              : "",
    "job_description"        : "",
    "domain"                 : "Mixed (HR + Technical)",
    "num_questions"          : 3,
    "answer_duration"        : 30,
    "questions"              : [],
    "current_question_index" : 0,
    "results"                : [],
    "interview_complete"     : False,
    "pdf_path"               : None,
    "recording_state"        : "idle",
    "current_transcript"     : "",
    "current_evaluation"     : {},
    "ai_feedback"            : None,
    "interview_timestamp"    : "",
    "interview_json_path"    : "",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ══════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════
render_sidebar()

# ══════════════════════════════════════
# PAGE ROUTER
# ══════════════════════════════════════
page = st.session_state.get("page", "home")

if page == "home":
    render_home()

elif page == "setup":
    render_setup()

elif page == "interview":
    render_interview()

elif page == "results":
    render_results()

elif page == "history":
    render_history()

elif page == "about":
    render_about()

elif page == "settings":
    render_settings()

else:
    render_home()