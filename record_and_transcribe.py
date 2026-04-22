import subprocess
import sys
from pathlib import Path

DURATION = 10
OUTPUT = Path(__file__).parent / "my_voice.wav"

print(f"[qsub] Recording {DURATION} seconds from your mic... Speak now!")
print("Press Ctrl+C to stop early.\n")

try:
    subprocess.run(
        [
            "ffmpeg",
            "-f",
            "avfoundation",
            "-i",
            ":0",
            "-t",
            str(DURATION),
            "-ar",
            "16000",
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            "-y",
            str(OUTPUT),
        ],
        stderr=subprocess.DEVNULL,
    )
except KeyboardInterrupt:
    pass

if not OUTPUT.exists() or OUTPUT.stat().st_size < 1000:
    print("[qsub] No audio recorded. Make sure your mic is enabled.")
    sys.exit(1)

print(f"\n[qsub] Saved: {OUTPUT}")
print("[qsub] Transcribing with whisper-timestamped...\n")

subprocess.run(
    [
        sys.executable,
        "main.py",
        str(OUTPUT),
        "-m",
        "tiny",
        "-f",
        "srt",
        "-o",
        str(OUTPUT.with_suffix(".srt")),
    ],
    cwd=str(Path(__file__).parent),
)

subprocess.run(
    [
        sys.executable,
        "main.py",
        str(OUTPUT),
        "-m",
        "tiny",
        "-f",
        "json",
        "-o",
        str(OUTPUT.with_suffix(".json")),
    ],
    cwd=str(Path(__file__).parent),
)

print("\n--- SRT Output ---")
print(OUTPUT.with_suffix(".srt").read_text())

print("\n--- JSON Output ---")
print(OUTPUT.with_suffix(".json").read_text())
