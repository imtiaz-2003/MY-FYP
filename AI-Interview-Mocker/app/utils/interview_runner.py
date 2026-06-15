from groq import Groq
import speech_recognition as sr
import json
import os
import sys
import math
from datetime import datetime
from pydub import AudioSegment

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config import GROQ_API_KEY, GROQ_MODEL
from nlp.evaluator import evaluate_answer
from emotion.video_recorder import record_with_video

# ─────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────
DURATION  = 30
AUDIO_DIR = "recordings/audios"
VIDEO_DIR = "recordings/videos"
client    = Groq(api_key=GROQ_API_KEY)

# ─────────────────────────────────────────
# STEP 1 — GENERATE QUESTIONS VIA GROQ
# ─────────────────────────────────────────
def generate_questions(job_title, job_description, num_questions=3):
    print(f"\n{'=' * 50}")
    print(f"   🤖 Generating Interview Questions")
    print(f"   💼 Job Title : {job_title}")
    print(f"{'=' * 50}")

    prompt = f"""
You are a professional interviewer.
Generate exactly {num_questions} interview questions for:
Job Title: {job_title}
Job Description: {job_description}

Return ONLY a JSON array like this:
["Question 1", "Question 2", "Question 3"]
No extra text, just the JSON array.
"""
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300
        )

        content = response.choices[0].message.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        questions = json.loads(content)
        print(f"\n   ✅ {len(questions)} questions generated successfully!\n")
        return questions

    except Exception as e:
        print(f"   ❌ Question generation failed: {e}")
        return [
            "Tell me about yourself and your experience.",
            "What are your strongest technical skills?",
            "Describe a challenging project you worked on."
        ]

# ─────────────────────────────────────────
# STEP 2 — TRANSCRIBE AUDIO IN CHUNKS
# ─────────────────────────────────────────
def transcribe_answer(audio_path):
    print(f"\n⏳ Transcribing your answer...")

    recognizer = sr.Recognizer()
    full_text  = ""

    try:
        audio      = AudioSegment.from_wav(audio_path)
        chunk_ms   = 8000
        total_ms   = len(audio)
        num_chunks = math.ceil(total_ms / chunk_ms)

        print(f"   📊 Audio Length  : {total_ms/1000:.1f} seconds")
        print(f"   📦 Total Chunks  : {num_chunks}")
        print(f"   {'─' * 40}")

        for i in range(num_chunks):
            start      = i * chunk_ms
            end        = min((i + 1) * chunk_ms, total_ms)
            chunk      = audio[start:end]
            chunk_path = f"recordings/audios/temp_chunk_{i}.wav"
            chunk.export(chunk_path, format="wav")

            try:
                with sr.AudioFile(chunk_path) as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio_data = recognizer.record(source)
                    text       = recognizer.recognize_google(
                                    audio_data, language="en-US"
                                 )
                    full_text += " " + text
                    print(f"   ✅ Chunk {i+1}/{num_chunks} : {text[:60]}...")

            except sr.UnknownValueError:
                print(f"   ⚠️  Chunk {i+1}/{num_chunks} : silence or unclear")
            except Exception as e:
                print(f"   ❌ Chunk {i+1}/{num_chunks} error : {e}")
            finally:
                if os.path.exists(chunk_path):
                    os.remove(chunk_path)

        full_text = full_text.strip()

        if not full_text:
            print("\n   ⚠️  No speech detected. Speak clearly next time.")
            return "No answer detected"

        print(f"\n   📝 Full Transcription:")
        print(f"   {full_text}")
        return full_text

    except Exception as e:
        print(f"   ❌ Transcription error: {e}")
        return "Transcription failed"

# ─────────────────────────────────────────
# STEP 3 — CALCULATE EMOTION SCORE
# ─────────────────────────────────────────
def get_emotion_score(emotion_summary):
    score  = 50  # base
    score += emotion_summary.get("Happy",   0) * 0.5
    score += emotion_summary.get("Neutral", 0) * 0.3
    score -= emotion_summary.get("Nervous", 0) * 0.4
    score -= emotion_summary.get("Tired",   0) * 0.2
    score -= emotion_summary.get("No Face", 0) * 0.3
    return round(max(0, min(100, score)), 1)

# ─────────────────────────────────────────
# STEP 4 — PRINT QUESTION RESULT
# ─────────────────────────────────────────
def print_question_result(i, question, user_answer,
                           evaluation, emotion_summary, emotion_score):
    nlp_score = evaluation.get("score", 0)
    combined  = round((nlp_score * 0.7) + (emotion_score * 0.3), 1)

    print(f"\n{'=' * 50}")
    print(f"   📊 RESULT — Question {i}")
    print(f"{'=' * 50}")
    print(f"   ❓ Question      : {question[:70]}...")
    print(f"   📝 Your Answer   : {user_answer[:100]}...")
    print(f"{'─' * 50}")
    print(f"   ⭐ NLP Score     : {nlp_score}/100")
    print(f"   📈 Relevance     : {evaluation.get('relevance', 'N/A')}")
    print(f"   💡 Feedback      : {evaluation.get('feedback', 'N/A')}")
    print(f"{'─' * 50}")
    print(f"   😊 Emotions      : {emotion_summary}")
    print(f"   😊 Emotion Score : {emotion_score}/100")
    print(f"{'─' * 50}")
    print(f"   🎯 Combined Score: {combined}/100")

    strengths = evaluation.get("strengths", [])
    improvements = evaluation.get("missing_points", [])

    if strengths:
        print(f"\n   ✅ Strengths:")
        for s in strengths:
            print(f"      • {s}")

    if improvements:
        print(f"\n   ⚠️  Improve:")
        for m in improvements:
            print(f"      • {m}")

# ─────────────────────────────────────────
# STEP 5 — SAVE INTERVIEW TO JSON
# ─────────────────────────────────────────
def save_interview_report(job_title, job_description,
                           results, final_score, avg_nlp, avg_emotion):
    os.makedirs("reports", exist_ok=True)
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join("reports", f"interview_{timestamp}.json")

    data = {
        "job_title"      : job_title,
        "job_description": job_description,
        "timestamp"      : timestamp,
        "final_score"    : final_score,
        "avg_nlp_score"  : avg_nlp,
        "avg_emotion_score": avg_emotion,
        "results": [
            {
                "question"       : r["question"],
                "user_answer"    : r["user_answer"],
                "audio_path"     : r["audio_path"],
                "video_path"     : r["video_path"],
                "emotion_summary": r["emotion_summary"],
                "emotion_score"  : r["emotion_score"],
                "evaluation"     : r["evaluation"]
            }
            for r in results
        ]
    }

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"\n   💾 Interview report saved : {report_path}")
    return report_path

# ─────────────────────────────────────────
# STEP 6 — PRINT FINAL SUMMARY
# ─────────────────────────────────────────
def print_final_summary(job_title, results,
                          avg_nlp, avg_emotion, final_score):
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

    print(f"\n{'=' * 50}")
    print(f"   🏆 INTERVIEW COMPLETE — FINAL REPORT")
    print(f"   💼 Job Title : {job_title}")
    print(f"{'=' * 50}")

    for i, r in enumerate(results, 1):
        nlp_score     = r['evaluation']['score']
        emotion_score = r['emotion_score']
        combined      = round((nlp_score * 0.7) + (emotion_score * 0.3), 1)
        print(f"   Q{i}: {r['question'][:55]}...")
        print(f"        NLP: {nlp_score}/100 | "
              f"Emotion: {emotion_score}/100 | "
              f"Combined: {combined}/100")

    print(f"{'─' * 50}")
    print(f"   📈 Avg NLP Score     : {avg_nlp}/100")
    print(f"   😊 Avg Emotion Score : {avg_emotion}/100")
    print(f"   🎯 FINAL SCORE       : {final_score}/100")
    print(f"   📊 GRADE             : {grade}")
    print(f"{'=' * 50}\n")

# ─────────────────────────────────────────
# MAIN INTERVIEW RUNNER
# ─────────────────────────────────────────
def run_interview(job_title, job_description):
    print(f"\n{'=' * 50}")
    print(f"   🎤 AI MOCK INTERVIEW STARTED")
    print(f"   💼 Position : {job_title}")
    print(f"   📅 Date     : {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'=' * 50}")

    results   = []
    questions = generate_questions(job_title, job_description, num_questions=3)

    for i, question in enumerate(questions, 1):
        print(f"\n{'=' * 50}")
        print(f"   ❓ Question {i} of {len(questions)}")
        print(f"{'=' * 50}")
        print(f"   {question}")
        print(f"{'─' * 50}")
        print(f"   💡 Tips:")
        print(f"      • Speak clearly and confidently")
        print(f"      • Look directly at the camera")
        print(f"      • You have {DURATION} seconds to answer")

        input(f"\n   ⏎  Press ENTER when ready...")
        print(f"\n   🎥 Webcam opening — look at camera and speak!\n")

        # Record audio + video + emotions simultaneously
        audio_path, video_path, emotion_summary = record_with_video(
            duration     = DURATION,
            question_num = i,
            audio_dir    = AUDIO_DIR,
            video_dir    = VIDEO_DIR
        )

        # Transcribe audio
        user_answer = transcribe_answer(audio_path)

        # Evaluate with Groq AI
        print(f"\n   🤖 Evaluating answer with AI...")
        evaluation = evaluate_answer(question, user_answer, job_title)

        # Calculate emotion score
        emotion_score = get_emotion_score(emotion_summary)

        # Print result for this question
        print_question_result(
            i, question, user_answer,
            evaluation, emotion_summary, emotion_score
        )

        # Store result
        results.append({
            "question"       : question,
            "user_answer"    : user_answer,
            "audio_path"     : audio_path,
            "video_path"     : video_path,
            "evaluation"     : evaluation,
            "emotion_summary": emotion_summary,
            "emotion_score"  : emotion_score
        })

    # Calculate final scores
    total_nlp     = sum(r['evaluation']['score'] for r in results)
    total_emotion = sum(r['emotion_score'] for r in results)
    n             = len(results)
    avg_nlp       = round(total_nlp / n, 1)
    avg_emotion   = round(total_emotion / n, 1)
    final_score   = round((avg_nlp * 0.7) + (avg_emotion * 0.3), 1)

    # Print final summary
    print_final_summary(job_title, results,
                        avg_nlp, avg_emotion, final_score)

    # Save to JSON
    report_path = save_interview_report(
        job_title, job_description,
        results, final_score, avg_nlp, avg_emotion
    )

    return results, report_path

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    print(f"{'=' * 50}")
    print(f"   🎤 AI MOCK INTERVIEW SYSTEM")
    print(f"{'=' * 50}")

    job_title = input("\n   Enter Job Title       : ")
    print("\n   Enter Job Description")
    print("   (Paste it, then press ENTER twice when done):")

    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    job_description = " ".join(lines)
    run_interview(job_title, job_description)