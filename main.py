import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

if not hasattr(np, "_ARRAY_API"):
    np._ARRAY_API = np

from whisper_timestamped import load_model, transcribe_timestamped


def format_srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_vtt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def write_srt(segments: list, output_path: Path):
    with open(output_path, "w", encoding="utf-8") as f:
        idx = 1
        for seg in segments:
            for word_info in seg.get("words", []):
                start = word_info.get("start", seg["start"])
                end = word_info.get("end", seg["end"])
                text = word_info.get("text", "").strip()
                if not text:
                    continue
                f.write(f"{idx}\n")
                f.write(f"{format_srt_time(start)} --> {format_srt_time(end)}\n")
                f.write(f"{text}\n\n")
                idx += 1


def write_vtt(segments: list, output_path: Path):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for seg in segments:
            for word_info in seg.get("words", []):
                start = word_info.get("start", seg["start"])
                end = word_info.get("end", seg["end"])
                text = word_info.get("text", "").strip()
                if not text:
                    continue
                f.write(f"{format_vtt_time(start)} --> {format_vtt_time(end)}\n")
                f.write(f"{text}\n\n")


def write_json(segments: list, output_path: Path):
    words = []
    for seg in segments:
        for word_info in seg.get("words", []):
            words.append(
                {
                    "start": round(word_info.get("start", seg["start"]), 3),
                    "end": round(word_info.get("end", seg["end"]), 3),
                    "text": word_info.get("text", "").strip(),
                }
            )
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"words": words}, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(
        prog="qsub",
        description="qsub — Quick word-level timestamped subtitles from audio",
    )
    parser.add_argument("audio", help="Path to audio file (mp3, wav, etc.)")
    parser.add_argument(
        "-m",
        "--model",
        default="medium",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: medium)",
    )
    parser.add_argument(
        "-l",
        "--language",
        default=None,
        help="Language code (e.g. en, es, fr). Auto-detected if not set",
    )
    parser.add_argument(
        "-f",
        "--format",
        default="srt",
        choices=["srt", "vtt", "json"],
        help="Output format (default: srt)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output file path (default: same as input with new ext)",
    )
    args = parser.parse_args()

    audio_path = Path(args.audio)
    if not audio_path.exists():
        print(f"Error: file not found: {audio_path}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = audio_path.with_suffix(f".{args.format}")

    print(f"Loading model '{args.model}'...")
    model = load_model(args.model)

    print(f"Transcribing '{audio_path.name}' (word-level timestamps)...")
    result = transcribe_timestamped(
        model,
        str(audio_path),
        language=args.language,
    )

    segments = result.get("segments", [])

    if args.format == "srt":
        write_srt(segments, output_path)
    elif args.format == "vtt":
        write_vtt(segments, output_path)
    elif args.format == "json":
        write_json(segments, output_path)

    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
