import speech_recognition as sr
import os
from datetime import datetime

# ─────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────
AUDIO_DIR = os.path.join("recordings", "audios")

# ─────────────────────────────────────────
# GET LATEST AUDIO FILE
# ─────────────────────────────────────────
def get_latest_audio():
    files = [f for f in os.listdir(AUDIO_DIR) if f.endswith(".wav")]
    if not files:
        return None
    files = sorted(files)
    return os.path.join(AUDIO_DIR, files[-1])

# ─────────────────────────────────────────
# TRANSCRIBE AUDIO FILE
# ─────────────────────────────────────────
def transcribe_audio(audio_path):
    recognizer = sr.Recognizer()

    print(f"\n📁 Transcribing: {audio_path}")
    print("=" * 40)

    try:
        with sr.AudioFile(audio_path) as source:
            # Adjust for background noise
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio_data = recognizer.record(source)

        # Convert speech to text (uses Google free API)
        print("⏳ Processing speech...")
        text = recognizer.recognize_google(audio_data, language="en-US")

        print(f"\n📝 Transcription:\n")
        print(f"   {text}")
        print(f"\n{'=' * 40}")
        print(f"✅ Transcription complete!")
        return text

    except sr.UnknownValueError:
        print("⚠️  Could not understand audio. Speak clearly and try again.")
        return None
    except sr.RequestError as e:
        print(f"❌ Network error: {e}")
        print("💡 Make sure you are connected to internet.")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("🎙  Speech To Text Module")
    print("=" * 40)

    audio_path = get_latest_audio()

    if not audio_path:
        print("❌ No audio files found.")
        print("💡 Run recorder.py first to record your answer.")
    else:
        print(f"🎯 Found audio: {audio_path}")
        result = transcribe_audio(audio_path)

        if result:
            # Save transcription to file
            os.makedirs("reports", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_file  = os.path.join("reports", f"transcription_{timestamp}.txt")

            with open(out_file, "w") as f:
                f.write(result)

            print(f"📄 Saved to: {out_file}")