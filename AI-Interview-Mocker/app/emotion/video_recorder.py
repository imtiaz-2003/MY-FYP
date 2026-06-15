import cv2
import sounddevice as sd
from scipy.io.wavfile import write as wav_write
import numpy as np
import threading
import os
from datetime import datetime

# ─────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────
RATE      = 44100
CHANNELS  = 1

# ─────────────────────────────────────────
# EMOTION DETECTOR (pure OpenCV)
# ─────────────────────────────────────────
face_cascade  = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
eye_cascade   = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

def detect_emotion(frame):
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    emotion = "No Face"
    color   = (0, 0, 255)
    box     = None

    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        smiles   = smile_cascade.detectMultiScale(roi_gray, 1.8, 20)
        eyes     = eye_cascade.detectMultiScale(roi_gray, 1.1, 10)
        box      = (x, y, w, h)

        if len(smiles) > 0:
            emotion = "Happy"
            color   = (0, 255, 0)
        elif len(eyes) >= 2:
            emotion = "Neutral"
            color   = (200, 200, 200)
        elif len(eyes) == 1:
            emotion = "Tired"
            color   = (0, 165, 255)
        else:
            emotion = "Nervous"
            color   = (0, 0, 255)

        break   # only process first face

    return emotion, color, box

# ─────────────────────────────────────────
# RECORD AUDIO + VIDEO SIMULTANEOUSLY
# ─────────────────────────────────────────
def record_with_video(duration, question_num, audio_dir, video_dir):
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(video_dir, exist_ok=True)

    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    audio_path = os.path.join(audio_dir, f"q{question_num}_{timestamp}.wav")
    video_path = os.path.join(video_dir, f"q{question_num}_{timestamp}.avi")

    # ── Shared state ──
    audio_data    = []
    emotion_log   = []
    recording_done = threading.Event()

    # ── Audio thread ──
    def audio_thread():
        audio = sd.rec(
            int(duration * RATE),
            samplerate=RATE,
            channels=CHANNELS,
            dtype='int16'
        )
        sd.wait()
        audio_data.append(audio)
        wav_write(audio_path, RATE, audio)

    # Start audio in background thread
    t = threading.Thread(target=audio_thread)
    t.start()

    # ── Video + Emotion (main thread) ──
    cap    = cv2.VideoCapture(0)
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    fps    = 20
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out    = cv2.VideoWriter(video_path, fourcc, fps, (width, height))

    import time
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        elapsed   = time.time() - start_time
        remaining = int(duration - elapsed)

        if remaining < 0:
            break

        # Detect emotion
        emotion, color, box = detect_emotion(frame)
        emotion_log.append(emotion)

        # Draw face box
        if box:
            x, y, w, h = box
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

        # ── Overlays ──
        # Recording indicator
        cv2.circle(frame, (30, 30), 10, (0, 0, 255), -1)
        cv2.putText(frame, "REC", (45, 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Emotion label
        cv2.putText(frame, f"Emotion : {emotion}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # Timer
        cv2.putText(frame, f"Time Left: {remaining}s", (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Question number
        cv2.putText(frame, f"Question : {question_num}", (20, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Write frame to video
        out.write(frame)

        # Show window
        cv2.imshow("AI Mock Interview - Recording", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    cap.release()
    out.release()
    cv2.destroyAllWindows()
    t.join()

    # ── Emotion Summary ──
    emotion_summary = get_emotion_summary(emotion_log)

    print(f"\n✅ Audio saved : {audio_path}")
    print(f"✅ Video saved : {video_path}")
    print(f"😊 Emotions    : {emotion_summary}")

    return audio_path, video_path, emotion_summary

# ─────────────────────────────────────────
# EMOTION SUMMARY
# ─────────────────────────────────────────
def get_emotion_summary(emotion_log):
    if not emotion_log:
        return {}

    from collections import Counter
    counts  = Counter(emotion_log)
    total   = len(emotion_log)
    summary = {e: round((c/total)*100, 1) for e, c in counts.items()}
    return summary

# ─────────────────────────────────────────
# RUN TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("🎥 Testing Video + Audio Recording...")
    print("Press Q to stop early\n")

    audio_path, video_path, emotions = record_with_video(
        duration     = 10,
        question_num = 1,
        audio_dir    = "recordings/audios",
        video_dir    = "recordings/videos"
    )

    print(f"\n📊 Emotion Summary: {emotions}")