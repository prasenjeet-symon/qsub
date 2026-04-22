# qsub

Quick subtitles with word-level timestamps. Powered by [whisper-timestamped](https://github.com/linto-ai/whisper-timestamped) — an enhanced version of OpenAI's Whisper with accurate per-word alignment.

## Features

- **Word-level timestamps** — each word gets its own start/end time
- **3 output formats** — SRT, WebVTT, and JSON
- **5 model sizes** — tiny → large-v3, trade speed for accuracy
- **Multilingual** — auto-detects language or specify manually
- **CLI interface** — simple one-liner to transcribe any audio file

## Installation

Requires Python 3.11 (torch doesn't support 3.13 yet). We recommend using conda:

```bash
conda create -n subtitle python=3.11 -y
conda activate subtitle

# Install PyTorch (CPU)
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Install whisper-timestamped and dependencies
pip install whisper-timestamped
conda install -c conda-forge numba llvmlite -y
pip install openai-whisper --no-deps
pip install dtw-python --no-deps
pip install more-itertools tiktoken soundfile librosa tqdm pytest "numpy<2"
```

<details>
<summary><strong>Alternative: one-liner install</strong></summary>

```bash
conda create -n subtitle python=3.11 -y && conda activate subtitle && \
  pip install torch --index-url https://download.pytorch.org/whl/cpu && \
  pip install whisper-timestamped && \
  conda install -c conda-forge numba llvmlite -y && \
  pip install openai-whisper --no-deps dtw-python --no-deps && \
  pip install more-itertools tiktoken soundfile librosa tqdm pytest "numpy<2"
```

</details>

## Usage

### Basic transcription

```bash
# Default: medium model, SRT output
python main.py audio.mp3

# Specify model and format
python main.py audio.mp3 -m small -f vtt

# JSON output with language hint
python main.py audio.mp3 -m large-v3 -f json -l en

# Custom output path
python main.py audio.mp3 -o subtitles/my_video.srt
```

> **Tip:** Add an alias for quick access: `alias qsub="python /path/to/qsub/main.py"`

### All options

| Flag | Default | Description |
|------|---------|-------------|
| `-m` / `--model` | `medium` | Model size: `tiny`, `base`, `small`, `medium`, `large-v3` |
| `-f` / `--format` | `srt` | Output format: `srt`, `vtt`, `json` |
| `-l` / `--language` | auto | Language code (`en`, `es`, `fr`, etc.) |
| `-o` / `--output` | auto | Output file path (default: input name + format extension) |

### Record & transcribe from mic (macOS)

```bash
python record_and_transcribe.py
```

Records 10 seconds from your default mic, then generates both SRT and JSON. Edit `DURATION` in the script to change recording length.

## Output Examples

### SRT

```srt
1
00:00:01,230 --> 00:00:01,890
Hello

2
00:00:02,100 --> 00:00:02,750
world
```

### WebVTT

```vtt
WEBVTT

00:00:01.230 --> 00:00:01.890
Hello

00:00:02.100 --> 00:00:02.750
world
```

### JSON

```json
{
  "words": [
    {"start": 1.23, "end": 1.89, "text": "Hello"},
    {"start": 2.1, "end": 2.75, "text": "world"}
  ]
}
```

## Model Size Guide

| Model | VRAM | Relative Speed | Best For |
|-------|------|---------------|----------|
| `tiny` | ~1 GB | 32× realtime | Quick tests |
| `base` | ~1 GB | 15× realtime | General use |
| `small` | ~2 GB | 6× realtime | Good balance |
| `medium` | ~5 GB | 2× realtime | High accuracy (default) |
| `large-v3` | ~10 GB | 1× realtime | Best accuracy, multilingual |

## Testing

```bash
pytest test_e2e.py -v
```

Runs 8 tests covering:

- SRT/VTT/JSON timestamp formatting
- File output for all 3 formats
- CLI error handling (missing file)
- End-to-end transcription with mocked Whisper model

## Project Structure

```
qsub/
├── main.py                  # CLI entry point and subtitle writers
├── record_and_transcribe.py # Record from mic and transcribe
├── test_e2e.py              # Unit + e2e tests (mocked Whisper)
├── requirements.txt         # Python dependencies
└── README.md
```

## Requirements

- Python 3.11
- PyTorch ≥ 2.0
- whisper-timestamped ≥ 1.15.0
- ffmpeg (for audio decoding)