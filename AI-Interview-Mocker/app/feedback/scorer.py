import json
import os
import sys

# ─────────────────────────────────────────
# CONFIDENCE SCORER
# ─────────────────────────────────────────
def calculate_confidence_score(emotion_summary, evaluation):
    happy   = emotion_summary.get("Happy",   0)
    neutral = emotion_summary.get("Neutral", 0)
    nervous = emotion_summary.get("Nervous", 0)
    tired   = emotion_summary.get("Tired",   0)
    no_face = emotion_summary.get("No Face", 0)

    emotion_score = (
        (happy   * 1.0) +
        (neutral * 0.8) +
        (nervous * 0.2) +
        (tired   * 0.3) +
        (no_face * 0.0)
    )
    emotion_score = min(100, emotion_score)
    nlp_score     = evaluation.get("score", 0)
    face_score    = max(0, 100 - no_face)

    confidence = round(min(100, max(0,
        (emotion_score * 0.40) +
        (nlp_score     * 0.40) +
        (face_score    * 0.20)
    )), 1)

    if confidence >= 80:
        level = "High"
        tip   = "Excellent confidence! Keep it up."
    elif confidence >= 60:
        level = "Medium"
        tip   = "Good effort. Work on staying calm and structured."
    elif confidence >= 40:
        level = "Low"
        tip   = "Practice more. Focus on eye contact and clarity."
    else:
        level = "Very Low"
        tip   = "Keep practicing. Confidence grows with preparation."

    return {
        "confidence_score": confidence,
        "confidence_level": level,
        "tip"             : tip,
        "breakdown"       : {
            "emotion_score": round(emotion_score, 1),
            "nlp_score"    : nlp_score,
            "face_score"   : round(face_score, 1)
        }
    }

# ─────────────────────────────────────────
# FINAL INTERVIEW SCORE
# ─────────────────────────────────────────
def calculate_final_score(results):
    total_nlp        = 0
    total_confidence = 0
    total_emotion    = 0
    all_feedback     = []

    for r in results:
        nlp_score   = r['evaluation']['score']
        emotion_sum = r['emotion_summary']
        confidence  = calculate_confidence_score(emotion_sum, r['evaluation'])

        total_nlp        += nlp_score
        total_confidence += confidence['confidence_score']
        total_emotion    += r.get('emotion_score', 0)

        all_feedback.append({
            "question"       : r['question'],
            "user_answer"    : r['user_answer'],
            "audio_path"     : r.get('audio_path', ''),
            "video_path"     : r.get('video_path', ''),
            "nlp_score"      : nlp_score,
            "confidence"     : confidence,
            "emotion_summary": emotion_sum,
            "feedback"       : r['evaluation'].get('feedback', ''),
            "strengths"      : r['evaluation'].get('strengths', []),
            "improvements"   : r['evaluation'].get('missing_points', [])
        })

    n              = len(results)
    avg_nlp        = round(total_nlp / n, 1)
    avg_confidence = round(total_confidence / n, 1)
    avg_emotion    = round(total_emotion / n, 1)
    final_score    = round(
        (avg_nlp        * 0.50) +
        (avg_confidence * 0.30) +
        (avg_emotion    * 0.20), 1
    )

    if final_score >= 80:
        grade = "A — Excellent"
    elif final_score >= 65:
        grade = "B — Good"
    elif final_score >= 50:
        grade = "C — Average"
    elif final_score >= 35:
        grade = "D — Below Average"
    else:
        grade = "F — Needs Improvement"

    return {
        "final_score"   : final_score,
        "grade"         : grade,
        "avg_nlp"       : avg_nlp,
        "avg_confidence": avg_confidence,
        "avg_emotion"   : avg_emotion,
        "per_question"  : all_feedback
    }

# ─────────────────────────────────────────
# PRINT REPORT
# ─────────────────────────────────────────
def print_final_report(summary, job_title):
    print(f"\n{'=' * 50}")
    print(f"   🏆 FINAL INTERVIEW REPORT")
    print(f"   💼 Job : {job_title}")
    print(f"{'=' * 50}")
    print(f"   📈 NLP Score        : {summary['avg_nlp']}/100")
    print(f"   😊 Emotion Score    : {summary['avg_emotion']}/100")
    print(f"   💪 Confidence Score : {summary['avg_confidence']}/100")
    print(f"{'=' * 50}")
    print(f"   🎯 FINAL SCORE      : {summary['final_score']}/100")
    print(f"   📊 GRADE            : {summary['grade']}")
    print(f"{'=' * 50}")

    print(f"\n📋 PER QUESTION BREAKDOWN:")
    for i, q in enumerate(summary['per_question'], 1):
        print(f"\n   Q{i}: {q['question'][:55]}...")
        print(f"        📝 Your Answer  : {q['user_answer'][:80]}...")
        print(f"        🎵 Audio        : {q['audio_path']}")
        print(f"        🎥 Video        : {q['video_path']}")
        print(f"        📈 NLP Score    : {q['nlp_score']}/100")
        print(f"        💪 Confidence   : {q['confidence']['confidence_score']}/100")
        print(f"        📊 Level        : {q['confidence']['confidence_level']}")
        print(f"        😊 Emotions     : {q['emotion_summary']}")
        print(f"        💡 Feedback     : {q['feedback']}")
        print(f"        ✅ Strength     : {q['strengths'][0] if q['strengths'] else 'N/A'}")
        print(f"        ⚠️  Improve     : {q['improvements'][0] if q['improvements'] else 'N/A'}")

    print(f"\n{'=' * 50}\n")

# ─────────────────────────────────────────
# LOAD LATEST REAL INTERVIEW JSON
# ─────────────────────────────────────────
def load_latest_interview():
    reports_dir = "reports"
    files = [
        f for f in os.listdir(reports_dir)
        if f.startswith("interview_") and f.endswith(".json")
    ]

    if not files:
        print("❌ No interview reports found.")
        print("💡 Run interview_runner.py first.")
        return None, None

    # Pick latest
    latest    = sorted(files)[-1]
    path      = os.path.join(reports_dir, latest)

    print(f"📂 Loading interview report: {path}")

    with open(path, "r") as f:
        data = json.load(f)

    return data["results"], data["job_title"]

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    results, job_title = load_latest_interview()

    if results:
        summary = calculate_final_score(results)
        print_final_report(summary, job_title)