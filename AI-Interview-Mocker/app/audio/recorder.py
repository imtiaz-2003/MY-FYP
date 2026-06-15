import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
import os
from datetime import datetime

# ─────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────
DURATION   = 10           # seconds to record
RATE       = 44100        # audio quality (Hz)
CHANNELS   = 1            # mono recording
OUTPUT_DIR = "recordings/audios"

# ─────────────────────────────────────────
# ENSURE OUTPUT FOLDER EXISTS
# ─────────────────────────────────────────
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────
# GENERATE UNIQUE FILENAME WITH TIMESTAMP
# ─────────────────────────────────────────
def get_output_path():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(OUTPUT_DIR, f"answer_{timestamp}.wav")

# ─────────────────────────────────────────
# COUNTDOWN BEFORE RECORDING
# ─────────────────────────────────────────
def countdown():
    import time
    print("\nGet ready...")
    for i in range(3, 0, -1):
        print(f"  Starting in {i}...")
        time.sleep(1)

# ─────────────────────────────────────────
# RECORD AUDIO
# ─────────────────────────────────────────
def record_audio():
    countdown()

    print(f"\n🎙  Recording for {DURATION} seconds... Speak now!")
    print("=" * 40)

    audio = sd.rec(
        int(DURATION * RATE),
        samplerate=RATE,
        channels=CHANNELS,
        dtype='int16'
    )

    # Live countdown while recording
    import time
    for remaining in range(DURATION, 0, -1):
        print(f"  ⏱  {remaining} seconds remaining...", end="\r")
        time.sleep(1)

    sd.wait()  # Wait until recording finishes

    # Save file
    output_path = get_output_path()
    write(output_path, RATE, audio)

    print(f"\n{'=' * 40}")
    print(f"✅ Recording complete!")
    print(f"📁 Saved to : {output_path}")
    print(f"⏱  Duration : {DURATION} seconds")
    print(f"🎚  Sample Rate : {RATE} Hz")
    print(f"{'=' * 40}\n")

    return output_path

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    record_audio()