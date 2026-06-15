from groq import Groq
import json
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config import GROQ_API_KEY, GROQ_MODEL

# ─────────────────────────────────────────
# SETUP
# ─────────────────────────────────────────
client = Groq(api_key=GROQ_API_KEY)

# ─────────────────────────────────────────
# GENERATE DETAILED FEEDBACK VIA GROQ
# ─────────────────────────────────────────
def generate_feedback(job_title, summary):
    print(f"\n🤖 Generating personalized feedback...")

    prompt = f"""
You are a professional interview coach.

Candidate interviewed for: {job_title}
Final Score: {summary['final_score']}/100
Average NLP Score: {summary['avg_nlp']}/100
Average Emotion Score: {summary['avg_emotion']}/100

Per Question Performance:
{json.dumps([
    {
        "question"    : q['question'],
        "nlp_score"   : q['nlp_score'],
        "feedback"    : q['feedback'],
        "strengths"   : q['strengths'],
        "improvements": q['improvements']
    }
    for q in summary['per_question']
], indent=2)}

Based on this performance, provide detailed coaching feedback.
Return ONLY a JSON object like this:
{{
    "overall_feedback"   : "2-3 sentence overall performance summary",
    "top_strengths"      : ["strength 1", "strength 2", "strength 3"],
    "top_improvements"   : ["improvement 1", "improvement 2", "improvement 3"],
    "communication_tips" : ["tip 1", "tip 2"],
    "technical_tips"     : ["tip 1", "tip 2"],
    "confidence_tips"    : ["tip 1", "tip 2"],
    "action_plan"        : ["action 1", "action 2", "action 3"],
    "encouragement"      : "one motivational sentence for the candidate"
}}
Return ONLY the JSON object, nothing else.
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=800
        )

        content = response.choices[0].message.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        feedback = json.loads(content)
        return feedback

    except Exception as e:
        print(f"❌ Feedback generation failed: {e}")
        return get_default_feedback(summary['final_score'])

# ─────────────────────────────────────────
# DEFAULT FEEDBACK (if API fails)
# ─────────────────────────────────────────
def get_default_feedback(final_score):
    if final_score >= 70:
        overall = "You performed well overall. Keep practicing to reach excellence."
    elif final_score >= 50:
        overall = "Decent performance. Focus on providing more detailed answers."
    else:
        overall = "Keep practicing. Focus on clarity and confidence."

    return {
        "overall_feedback"  : overall,
        "top_strengths"     : ["Attempted all questions", "Showed effort"],
        "top_improvements"  : ["Add more examples", "Speak more clearly", "Maintain eye contact"],
        "communication_tips": ["Speak slowly and clearly", "Structure your answers"],
        "technical_tips"    : ["Study core concepts", "Practice with real examples"],
        "confidence_tips"   : ["Maintain eye contact", "Take a breath before answering"],
        "action_plan"       : ["Practice daily", "Record yourself", "Study job requirements"],
        "encouragement"     : "Every interview is a learning experience — keep going!"
    }

# ─────────────────────────────────────────
# PRINT FEEDBACK REPORT
# ─────────────────────────────────────────
def print_feedback(feedback, job_title, final_score):
    print(f"\n{'=' * 50}")
    print(f"   💬 PERSONALIZED FEEDBACK REPORT")
    print(f"   💼 Job    : {job_title}")
    print(f"   🎯 Score  : {final_score}/100")
    print(f"{'=' * 50}")

    print(f"\n📋 Overall Performance:")
    print(f"   {feedback['overall_feedback']}")

    print(f"\n✅ Top Strengths:")
    for s in feedback['top_strengths']:
        print(f"   • {s}")

    print(f"\n⚠️  Top Areas to Improve:")
    for i in feedback['top_improvements']:
        print(f"   • {i}")

    print(f"\n🗣️  Communication Tips:")
    for t in feedback['communication_tips']:
        print(f"   • {t}")

    print(f"\n💻 Technical Tips:")
    for t in feedback['technical_tips']:
        print(f"   • {t}")

    print(f"\n💪 Confidence Tips:")
    for t in feedback['confidence_tips']:
        print(f"   • {t}")

    print(f"\n📅 Your Action Plan:")
    for i, a in enumerate(feedback['action_plan'], 1):
        print(f"   {i}. {a}")

    print(f"\n🌟 {feedback['encouragement']}")
    print(f"\n{'=' * 50}\n")

    return feedback

# ─────────────────────────────────────────
# LOAD LATEST INTERVIEW + GENERATE FEEDBACK
# ─────────────────────────────────────────
def run_feedback_from_latest():
    import json
    reports_dir = "reports"

    # Find latest interview JSON
    files = [
        f for f in os.listdir(reports_dir)
        if f.startswith("interview_") and f.endswith(".json")
    ]

    if not files:
        print("❌ No interview found. Run interview_runner.py first.")
        return

    latest = sorted(files)[-1]
    path   = os.path.join(reports_dir, latest)

    print(f"📂 Loading : {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Build summary from real data
    results   = data["results"]
    job_title = data["job_title"]
    n         = len(results)

    per_question = []
    for r in results:
        per_question.append({
            "question"   : r["question"],
            "nlp_score"  : r["evaluation"]["score"],
            "feedback"   : r["evaluation"].get("feedback", ""),
            "strengths"  : r["evaluation"].get("strengths", []),
            "improvements": r["evaluation"].get("missing_points", [])
        })

    avg_nlp     = round(sum(r["evaluation"]["score"] for r in results) / n, 1)
    avg_emotion = round(sum(r["emotion_score"] for r in results) / n, 1)
    final_score = round((avg_nlp * 0.7) + (avg_emotion * 0.3), 1)

    summary = {
        "final_score"  : final_score,
        "avg_nlp"      : avg_nlp,
        "avg_emotion"  : avg_emotion,
        "per_question" : per_question
    }

    # Generate and print feedback
    feedback = generate_feedback(job_title, summary)
    print_feedback(feedback, job_title, final_score)

    # Save feedback to JSON
    feedback_path = os.path.join(
        reports_dir,
        latest.replace("interview_", "feedback_")
    )
    with open(feedback_path, "w", encoding="utf-8") as f:
        json.dump({
            "job_title"   : job_title,
            "final_score" : final_score,
            "feedback"    : feedback
        }, f, indent=4, ensure_ascii=False)

    print(f"   💾 Feedback saved : {feedback_path}")
    return feedback, summary

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    run_feedback_from_latest()