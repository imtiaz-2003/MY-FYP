import cv2
import numpy as np
from collections import deque

# ─── Load Cascades ───────────────────────────────────────────
face_cascade  = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
eye_cascade   = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# ─── Emotion History (smoothing) ─────────────────────────────
HISTORY_SIZE = 10
emotion_history = deque(maxlen=HISTORY_SIZE)

# ─── Emotion Config ──────────────────────────────────────────
EMOTIONS = {
    "Happy":      (0,   220,  0),
    "Neutral":    (200, 200, 200),
    "Surprised":  (0,   255, 255),
    "Tired":      (255, 165,  0),
    "Nervous":    (0,   140, 255),
    "Sad":        (255,  50,  50),
    "No Face":    (80,   80,  80),
}

def analyze_emotion(roi_gray, eyes, smiles):
    """Rule-based emotion analysis using facial features."""
    eye_count   = len(eyes)
    smile_count = len(smiles)

    # Eye openness
    eye_heights = []
    for (ex, ey, ew, eh) in eyes:
        eye_heights.append(eh)
    avg_eye_h = np.mean(eye_heights) if eye_heights else 0

    # Mouth region (bottom half of face)
    h, w = roi_gray.shape
    mouth_roi = roi_gray[h//2:, :]
    mouth_var = np.var(mouth_roi)  # high variance = open mouth

    # ── Decision Logic ──
    if smile_count > 0 and eye_count >= 1:
        return "Happy", 90

    elif mouth_var > 1800 and eye_count >= 1:
        return "Surprised", 80

    elif eye_count >= 2 and avg_eye_h > 12:
        return "Neutral", 85

    elif eye_count == 1:
        return "Tired", 70

    elif eye_count >= 2 and avg_eye_h <= 12:
        return "Nervous", 75

    else:
        return "Sad", 65

def smooth_emotion(new_emotion):
    """Smooth emotion over last N frames to avoid flickering."""
    emotion_history.append(new_emotion)
    return max(set(emotion_history), key=emotion_history.count)

def draw_ui(frame, x, y, w, h, emotion, confidence, eye_count, smile_count):
    """Draw professional UI on frame."""
    color = EMOTIONS.get(emotion, (255, 255, 255))

    # ── Face Box ──
    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

    # ── Top Label Bar ──
    cv2.rectangle(frame, (x, y-35), (x+w, y), color, -1)
    cv2.putText(frame, f"{emotion}  {confidence}%",
                (x+5, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 2)

    # ── Info Panel (bottom left) ──
    panel_x, panel_y = 10, frame.shape[0] - 110
    cv2.rectangle(frame, (panel_x, panel_y),
                  (panel_x+220, panel_y+100), (30, 30, 30), -1)
    cv2.rectangle(frame, (panel_x, panel_y),
                  (panel_x+220, panel_y+100), color, 1)

    cv2.putText(frame, "ANALYSIS",
                (panel_x+10, panel_y+20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    cv2.putText(frame, f"Eyes Detected : {eye_count}",
                (panel_x+10, panel_y+45),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 220, 220), 1)

    cv2.putText(frame, f"Smile Detected: {'Yes' if smile_count > 0 else 'No'}",
                (panel_x+10, panel_y+65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 220, 220), 1)

    cv2.putText(frame, f"Emotion       : {emotion}",
                (panel_x+10, panel_y+85),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 220, 220), 1)

    # ── Confidence Bar ──
    bar_x, bar_y = x, y+h+8
    bar_w = int((confidence / 100) * w)
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x+w, bar_y+8), (50, 50, 50), -1)
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x+bar_w, bar_y+8), color, -1)

# ─── Main Loop ───────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 800)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)

print("Emotion Detection started... Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray  = cv2.equalizeHist(gray)  # improve detection in low light

    faces = face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(80, 80))

    if len(faces) == 0:
        smoothed = smooth_emotion("No Face")
        cv2.putText(frame, "No Face Detected", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (80, 80, 80), 2)
    else:
        for (x, y, w, h) in faces:
            roi_gray  = gray[y:y+h, x:x+w]

            smiles = smile_cascade.detectMultiScale(roi_gray, 1.7, 20,
                                                    minSize=(25, 25))
            eyes   = eye_cascade.detectMultiScale(roi_gray,  1.1, 10,
                                                  minSize=(20, 20))

            emotion, confidence = analyze_emotion(roi_gray, eyes, smiles)
            smoothed            = smooth_emotion(emotion)
            final_confidence    = confidence if smoothed == emotion else confidence - 10

            draw_ui(frame, x, y, w, h, smoothed,
                    final_confidence, len(eyes), len(smiles))

    # ── Top Right: Title ──
    cv2.putText(frame, "AI Interview Analyzer",
                (frame.shape[1]-230, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)

    cv2.imshow("Emotion Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Done.")