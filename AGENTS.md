# QSUB — AI Agent Skills

## Project Overview

**qsub** is a Python CLI tool that generates word-level timestamped subtitles (SRT, VTT, JSON) from audio files using `whisper-timestamped`.

## Tech Stack

- Python 3.11 (required — torch doesn't support 3.13+)
- PyTorch ≥ 2.0 (CPU)
- whisper-timestamped ≥ 1.15.0
- ffmpeg (external dependency for audio decoding)

## Commands

### Setup

```bash
conda activate subtitle   # Python 3.11 conda env
```

### Run

```bash
python main.py <audio_file> -m <model> -f <format> -l <lang> -o <output>
```

### Test

```bash
pytest test_e2e.py -v
```

### Lint / Typecheck

No linter configured yet. Use standard Python conventions.

## Architecture

- `main.py` — CLI entry point, all subtitle formatting + file writing logic
  - `format_srt_time()` / `format_vtt_time()` — timestamp converters
  - `write_srt()` / `write_vtt()` / `write_json()` — output writers
  - `main()` — argparse CLI + orchestration
- `record_and_transcribe.py` — macOS mic recording via ffmpeg + transcription
- `test_e2e.py` — 8 tests (unit + mocked e2e), uses `unittest.mock` to bypass Whisper model

## Key Conventions

- Word-level timestamps are default — `whisper-timestamped` does this automatically (no `word_timestamps=True` flag needed)
- numpy < 2 required — torch 2.2.2 is incompatible with numpy 2.x. The `_ARRAY_API` compat patch in `main.py` must stay.
- Output defaults: model=medium, format=srt, language=auto-detect
- Each word in output gets its own timestamp line (not per-sentence)

## Common Tasks

### Add a new output format

1. Add `format_<format>_time()` function in `main.py`
2. Add `write_<format>()` function in `main.py`
3. Add format choice to argparse `--format` argument
4. Add format branch in `main()` dispatch
5. Add test in `test_e2e.py`

### Change default model

Edit the `default="medium"` in the argparse definition in `main.py:84`.

### Support a new audio source

Create a new script like `record_and_transcribe.py` or add an input adapter pattern in `main.py`.

## Gotchas

- `whisper-timestamped` `transcribe_timestamped()` does NOT accept `word_timestamps` kwarg — it's word-level by default
- Running without GPU is fine but slow for `medium`/`large-v3` models
- First run downloads the model (~72MB for tiny, ~1.5GB for medium)
- `record_and_transcribe.py` uses `avfoundation` (macOS only) — needs platform check for Linux/Windows support