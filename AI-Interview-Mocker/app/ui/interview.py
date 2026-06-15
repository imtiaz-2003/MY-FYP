# ═══════════════════════════════════════════════════════════
# interview.py — Live Interview Session Page
# ═══════════════════════════════════════════════════════════
import streamlit as st
import cv2
import time
import os
import sys
import threading
import math
import json
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.ui.components import (
    page_header, question_card, ai_avatar,
    recording_indicator, transcript_box,
    emotion_badge, timer_display, labeled_divider,
    strengths_improvements, step_tracker
)

# ══════════════════════════════════════
# EMOTION DETECTOR (pure OpenCV)
# ══════════════════════════════════════
face_cascade  = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
smile_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_smile.xml'
)
eye_cascade   = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_eye.xml'
)

def detect_emotion_frame(frame):
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    emotion = "No Face"
    color   = (100, 100, 100)
    box     = None

    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        smiles   = smile_cascade.detectMultiScale(roi_gray, 1.8, 20)
        eyes     = eye_cascade.detectMultiScale(roi_gray, 1.1, 10)
        box      = (x, y, w, h)

        if len(smiles) > 0:
            emotion, color = "Happy",   (0, 200, 100)
        elif len(eyes) >= 2:
            emotion, color = "Neutral", (100, 180, 255)
        elif len(eyes) == 1:
            emotion, color = "Tired",   (0, 165, 255)
        else:
            emotion, color = "Nervous", (0, 80, 255)
        break

    return emotion, color, box

def draw_overlays(frame, emotion, color, box,
                  remaining, question_num, is_recording):
    h, w = frame.shape[:2]

    # Face box
    if box:
        x, y, bw, bh = box
        cv2.rectangle(frame, (x, y), (x+bw, y+bh), color, 2)
        cv2.putText(frame, emotion, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Top bar background
    cv2.rectangle(frame, (0, 0), (w, 48), (15, 17, 32), -1)

    # REC indicator
    if is_recording:
        cv2.circle(frame, (20, 24), 8, (0, 60, 220), -1)
        cv2.putText(frame, "REC", (34, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (0, 60, 220), 2)

    # Timer
    timer_color = (0, 80, 220) if remaining > 10 else (0, 60, 220)
    cv2.putText(frame, f"{remaining:02d}s", (w-80, 32),
                cv2.FONT_HERSHEY_SIMPLEX, 0.85, timer_color, 2)

    # Question number
    cv2.putText(frame, f"Q{question_num}", (w//2 - 20, 32),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (180, 180, 180), 2)

    # Bottom emotion bar
    cv2.rectangle(frame, (0, h-36), (w, h), (15, 17, 32), -1)
    cv2.putText(frame, f"Emotion: {emotion}",
                (12, h-12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return frame

# ══════════════════════════════════════
# RECORD AUDIO + VIDEO + EMOTIONS
# ══════════════════════════════════════
def record_answer_streamlit(duration, question_num,
                             frame_placeholder,
                             emotion_placeholder,
                             timer_placeholder,
                             status_placeholder):
    import sounddevice as sd
    from scipy.io.wavfile import write as wav_write
    import numpy as np

    RATE      = 44100
    AUDIO_DIR = "recordings/audios"
    VIDEO_DIR = "recordings/videos"
    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(VIDEO_DIR, exist_ok=True)

    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    audio_path = os.path.join(AUDIO_DIR, f"q{question_num}_{timestamp}.wav")
    video_path = os.path.join(VIDEO_DIR, f"q{question_num}_{timestamp}.avi")

    emotion_log = []
    audio_data  = []

    # ── Start audio recording in thread ──
    def audio_thread_fn():
        audio = sd.rec(
            int(duration * RATE),
            samplerate=RATE,
            channels=1,
            dtype='int16'
        )
        sd.wait()
        audio_data.append(audio)
        wav_write(audio_path, RATE, audio)

    audio_thread = threading.Thread(target=audio_thread_fn)
    audio_thread.start()

    # ── Video recording + live display ──
    cap    = cv2.VideoCapture(0)
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    fps    = 15
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out    = cv2.VideoWriter(video_path, fourcc, fps, (width, height))

    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        elapsed   = time.time() - start_time
        remaining = max(0, int(duration - elapsed))

        if elapsed >= duration:
            break

        # Detect emotion
        emotion, color, box = detect_emotion_frame(frame)
        emotion_log.append(emotion)

        # Draw overlays on frame
        frame = draw_overlays(
            frame, emotion, color, box,
            remaining, question_num, True
        )

        # Write to video file
        out.write(frame)

        # Show in Streamlit
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(
            frame_rgb, channels="RGB",
            use_container_width=True
        )

        # Update emotion badge
        with emotion_placeholder:
            emotion_badge(emotion)

        # Update timer
        with timer_placeholder:
            timer_display(remaining, duration)

        # Update status
        with status_placeholder:
            recording_indicator(True)

    # Cleanup
    cap.release()
    out.release()
    audio_thread.join()

    # Emotion summary
    from collections import Counter
    counts  = Counter(emotion_log)
    total   = max(len(emotion_log), 1)
    emotion_summary = {
        e: round((c/total)*100, 1)
        for e, c in counts.items()
    }

    return audio_path, video_path, emotion_summary

# ══════════════════════════════════════
# TRANSCRIBE AUDIO
# ══════════════════════════════════════
def transcribe_audio_chunks(audio_path):
    import speech_recognition as sr
    from pydub import AudioSegment

    recognizer = sr.Recognizer()
    full_text  = ""

    try:
        audio      = AudioSegment.from_wav(audio_path)
        chunk_ms   = 8000
        total_ms   = len(audio)
        num_chunks = math.ceil(total_ms / chunk_ms)

        for i in range(num_chunks):
            start      = i * chunk_ms
            end        = min((i+1)*chunk_ms, total_ms)
            chunk      = audio[start:end]
            chunk_path = f"recordings/audios/temp_{i}.wav"
            chunk.export(chunk_path, format="wav")

            try:
                with sr.AudioFile(chunk_path) as source:
                    recognizer.adjust_for_ambient_noise(source, 0.5)
                    data = recognizer.record(source)
                    text = recognizer.recognize_google(
                        data, language="en-US"
                    )
                    full_text += " " + text
            except sr.UnknownValueError:
                pass
            except Exception:
                pass
            finally:
                if os.path.exists(chunk_path):
                    os.remove(chunk_path)

        return full_text.strip()

    except Exception as e:
        return "Transcription failed"

# ══════════════════════════════════════
# EVALUATE ANSWER
# ══════════════════════════════════════
def evaluate_answer_groq(question, user_answer, job_title):
    try:
        from groq import Groq
        from app.config import GROQ_API_KEY, GROQ_MODEL

        client = Groq(api_key=GROQ_API_KEY)
        prompt = f"""
You are a professional interview evaluator.
Job Title: {job_title}
Interview Question: {question}
Candidate's Answer: {user_answer}

Return ONLY a JSON object:
{{
    "score": 75,
    "relevance": "Good",
    "feedback": "One helpful sentence.",
    "missing_points": ["point 1", "point 2"],
    "strengths": ["strength 1", "strength 2"]
}}
"""
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=300
        )
        content = response.choices[0].message.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        return json.loads(content)

    except Exception as e:
        return {
            "score": 50,
            "relevance": "Average",
            "feedback": "Could not evaluate answer.",
            "missing_points": ["Speak more clearly"],
            "strengths": ["Attempted the question"]
        }

# ══════════════════════════════════════
# EMOTION SCORE
# ══════════════════════════════════════
def calc_emotion_score(emotion_summary):
    score  = 50
    score += emotion_summary.get("Happy",   0) * 0.5
    score += emotion_summary.get("Neutral", 0) * 0.3
    score -= emotion_summary.get("Nervous", 0) * 0.4
    score -= emotion_summary.get("Tired",   0) * 0.2
    score -= emotion_summary.get("No Face", 0) * 0.3
    return round(max(0, min(100, score)), 1)

# ══════════════════════════════════════
# SAVE INTERVIEW JSON
# ══════════════════════════════════════
def save_interview_json(results, job_title,
                         job_description, timestamp):
    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", f"interview_{timestamp}.json")

    n           = len(results)
    avg_nlp     = round(sum(r["evaluation"]["score"]
                            for r in results) / n, 1)
    avg_emotion = round(sum(r["emotion_score"]
                            for r in results) / n, 1)
    final_score = round((avg_nlp*0.7)+(avg_emotion*0.3), 1)

    data = {
        "job_title"        : job_title,
        "job_description"  : job_description,
        "timestamp"        : timestamp,
        "final_score"      : final_score,
        "avg_nlp_score"    : avg_nlp,
        "avg_emotion_score": avg_emotion,
        "results"          : [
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

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return path

# ══════════════════════════════════════
# MAIN RENDER
# ══════════════════════════════════════
def render_interview():

    # Guard — must have questions
    if not st.session_state.get("questions"):
        st.warning("⚠️ No questions found. Please complete setup first.")
        if st.button("← Go to Setup"):
            st.session_state.page = "setup"
            st.rerun()
        return

    questions    = st.session_state.questions
    current_idx  = st.session_state.get("current_question_index", 0)
    duration     = st.session_state.get("answer_duration", 30)
    job_title    = st.session_state.get("job_title", "")
    job_desc     = st.session_state.get("job_description", "")
    results      = st.session_state.get("results", [])

    # ── Interview complete ──
    if st.session_state.get("interview_complete"):
        st.markdown("""
        <div style="text-align:center; padding:3rem 1rem;">
            <div style="font-size:3rem; margin-bottom:1rem;">🎉</div>
            <h2 style="font-family:'Space Grotesk',sans-serif;
                       font-size:1.8rem; font-weight:800;
                       color:#10b981; margin-bottom:0.5rem;">
                Interview Complete!
            </h2>
            <p style="color:#94a3b8; font-size:1rem;">
                All questions answered. Your results are ready.
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1,1,1])
        with col2:
            if st.button(
                "📊 View Results Dashboard",
                use_container_width=True
            ):
                st.session_state.page = "results"
                st.rerun()
        return

    # ── Header ──
    page_header(
        "Live Interview Session",
        f"Question {current_idx+1} of {len(questions)} — Speak clearly and confidently.",
        "🎤"
    )

    # ── Progress bar ──
    progress = current_idx / len(questions)
    st.progress(progress)
    st.markdown(
        f'<div style="font-size:0.78rem;color:#475569;'
        f'text-align:right;margin-top:-0.5rem;'
        f'margin-bottom:1rem;">'
        f'{current_idx} of {len(questions)} completed</div>',
        unsafe_allow_html=True
    )

    # ── Current question ──
    current_question = questions[current_idx]
    question_card(current_idx+1, len(questions), current_question)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════
    # MAIN LAYOUT — LEFT | RIGHT
    # ══════════════════════════════════════
    col_left, col_right = st.columns([1, 1], gap="large")

    # ── LEFT — AI Avatar + Controls ──
    with col_left:
        st.markdown("""
        <div class="glass-card" style="text-align:center;
             padding:1.5rem; margin-bottom:1rem;">
        """, unsafe_allow_html=True)

        ai_avatar(speaking=False, thinking=False)

        st.markdown("""
        <div style="margin:0.8rem 0 0.5rem;
                    font-size:0.82rem; color:#475569;
                    text-align:center;">
            Click the button below when ready to answer
        </div>
        """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # ── Instructions ──
        st.markdown(f"""
        <div class="glass-card"
             style="border-color:rgba(59,130,246,0.15);">
            <div style="font-weight:700; font-size:0.88rem;
                        color:#3b82f6; margin-bottom:0.8rem;">
                📋 Instructions
            </div>
            <div style="font-size:0.83rem; color:#94a3b8;
                        line-height:1.7;">
                ● Press <b style="color:#f8fafc;">
                  Start Recording</b> below<br>
                ● Webcam opens automatically<br>
                ● Speak your answer clearly<br>
                ● You have <b style="color:#3b82f6;">
                  {duration} seconds</b> to answer<br>
                ● Recording stops automatically<br>
                ● AI will evaluate your response
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Recording state ──
        recording_state = st.session_state.get(
            "recording_state", "idle"
        )

        if recording_state == "idle":
            recording_indicator(False)
            st.markdown("<br>", unsafe_allow_html=True)

            if st.button(
                "🎙️ Start Recording",
                use_container_width=True
            ):
                st.session_state.recording_state = "recording"
                st.rerun()

        elif recording_state == "done":
            recording_indicator(False)

            # Show transcription
            transcript = st.session_state.get(
                "current_transcript", ""
            )
            if transcript:
                st.markdown("""
                <div style="font-weight:600;font-size:0.85rem;
                            color:#f8fafc;margin-bottom:0.4rem;">
                    📝 Your Answer (Transcribed):
                </div>
                """, unsafe_allow_html=True)
                transcript_box(transcript)

            # Show quick result
            evaluation = st.session_state.get(
                "current_evaluation", {}
            )
            if evaluation:
                score = evaluation.get("score", 0)
                color = (
                    "#10b981" if score >= 70 else
                    "#f59e0b" if score >= 50 else
                    "#ef4444"
                )
                st.markdown(f"""
                <div style="text-align:center;padding:0.8rem;
                            background:rgba(59,130,246,0.06);
                            border:1px solid rgba(59,130,246,0.15);
                            border-radius:12px;margin:0.7rem 0;">
                    <div style="font-size:0.75rem;color:#475569;
                                font-weight:600;margin-bottom:0.3rem;">
                        AI SCORE
                    </div>
                    <div style="font-family:'Space Grotesk',sans-serif;
                                font-size:2rem;font-weight:800;
                                color:{color};">
                        {score}/100
                    </div>
                    <div style="font-size:0.82rem;color:#94a3b8;
                                margin-top:0.2rem;">
                        {evaluation.get('relevance','N/A')}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Feedback
                feedback = evaluation.get("feedback","")
                if feedback:
                    st.info(f"💡 {feedback}")

                # Strengths + Improvements
                strengths_improvements(
                    evaluation.get("strengths", []),
                    evaluation.get("missing_points", [])
                )

            st.markdown("<br>", unsafe_allow_html=True)

            # Next question / finish
            is_last = current_idx >= len(questions) - 1

            if is_last:
                if st.button(
                    "🏁 Finish Interview & View Results",
                    use_container_width=True
                ):
                    # Save JSON
                    timestamp = datetime.now().strftime(
                        "%Y%m%d_%H%M%S"
                    )
                    json_path = save_interview_json(
                        results, job_title,
                        job_desc, timestamp
                    )
                    st.session_state.interview_timestamp = timestamp
                    st.session_state.interview_json_path = json_path
                    st.session_state.interview_complete  = True
                    st.session_state.recording_state     = "idle"
                    st.rerun()
            else:
                if st.button(
                    f"➡️ Next Question ({current_idx+2}/{len(questions)})",
                    use_container_width=True
                ):
                    st.session_state.current_question_index += 1
                    st.session_state.recording_state  = "idle"
                    st.session_state.current_transcript  = ""
                    st.session_state.current_evaluation  = {}
                    st.rerun()

    # ── RIGHT — Webcam + Emotion ──
    with col_right:
        st.markdown("""
        <div class="glass-card"
             style="padding:1rem; margin-bottom:1rem;">
            <div style="font-weight:700; font-size:0.85rem;
                        color:#f8fafc; margin-bottom:0.8rem;
                        text-align:center;">
                📹 Live Camera Feed
            </div>
        """, unsafe_allow_html=True)

        frame_placeholder  = st.empty()
        st.markdown("</div>", unsafe_allow_html=True)

        emotion_placeholder = st.empty()
        timer_placeholder   = st.empty()
        status_placeholder  = st.empty()

        # Default camera preview
        if st.session_state.get("recording_state") != "recording":
            st.markdown("""
            <div style="
                background:rgba(15,52,96,0.3);
                border:2px dashed rgba(59,130,246,0.25);
                border-radius:16px;
                height:220px;
                display:flex;
                flex-direction:column;
                align-items:center;
                justify-content:center;
                text-align:center;
                padding:1rem;">
                <div style="font-size:2.5rem;
                            margin-bottom:0.7rem;">📷</div>
                <div style="font-size:0.85rem;color:#475569;">
                    Camera will activate<br>when recording starts
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── RECORDING MODE ──
        if st.session_state.get("recording_state") == "recording":

            with col_left:
                ai_placeholder = st.empty()
                with ai_placeholder:
                    ai_avatar(speaking=True)

            # Record
            audio_path, video_path, emotion_summary = \
                record_answer_streamlit(
                    duration,
                    current_idx + 1,
                    frame_placeholder,
                    emotion_placeholder,
                    timer_placeholder,
                    status_placeholder
                )

            # Show done frame
            frame_placeholder.markdown("""
            <div style="text-align:center;padding:2rem;
                        background:rgba(16,185,129,0.06);
                        border:1px solid rgba(16,185,129,0.2);
                        border-radius:16px;">
                <div style="font-size:2rem;margin-bottom:0.5rem;">
                    ✅
                </div>
                <div style="font-size:0.9rem;color:#10b981;
                            font-weight:600;">
                    Recording Complete
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Transcribe
            with st.spinner("📝 Transcribing your answer..."):
                transcript = transcribe_audio_chunks(audio_path)
            st.session_state.current_transcript = transcript

            # Evaluate
            with st.spinner("🤖 AI is evaluating your answer..."):
                evaluation = evaluate_answer_groq(
                    current_question,
                    transcript,
                    job_title
                )
            st.session_state.current_evaluation = evaluation

            # Emotion score
            emotion_score = calc_emotion_score(emotion_summary)

            # Save result
            results.append({
                "question"       : current_question,
                "user_answer"    : transcript,
                "audio_path"     : audio_path,
                "video_path"     : video_path,
                "evaluation"     : evaluation,
                "emotion_summary": emotion_summary,
                "emotion_score"  : emotion_score,
            })
            st.session_state.results        = results
            st.session_state.recording_state = "done"
            st.rerun()

        # ── Emotion summary (after recording) ──
        if st.session_state.get("recording_state") == "done":
            current_result = results[-1] if results else {}
            emotion_sum    = current_result.get("emotion_summary", {})

            if emotion_sum:
                labeled_divider("Emotion Analysis")
                cols = st.columns(len(emotion_sum))
                for col, (emo, pct) in zip(
                    cols, emotion_sum.items()
                ):
                    with col:
                        emo_colors = {
                            "Happy"  : "#10b981",
                            "Neutral": "#3b82f6",
                            "Tired"  : "#f59e0b",
                            "Nervous": "#ef4444",
                            "No Face": "#475569",
                        }
                        c = emo_colors.get(emo, "#94a3b8")
                        st.markdown(f"""
                        <div style="text-align:center;
                                    padding:0.6rem 0.3rem;
                                    background:rgba(255,255,255,0.03);
                                    border:1px solid {c}33;
                                    border-radius:10px;">
                            <div style="font-size:0.72rem;
                                        color:{c};font-weight:700;">
                                {emo}
                            </div>
                            <div style="font-family:'Space Grotesk';
                                        font-size:1.1rem;
                                        font-weight:800;color:{c};">
                                {pct:.0f}%
                            </div>
                        </div>
                        """, unsafe_allow_html=True)