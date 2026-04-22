import json
import wave
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
import pytest

sys.modules.setdefault("whisper_timestamped", MagicMock())

from main import (
    format_srt_time,
    format_vtt_time,
    write_srt,
    write_vtt,
    write_json,
    main,
)


SAMPLE_SEGMENTS = [
    {
        "start": 0.0,
        "end": 2.5,
        "text": "Hello world",
        "words": [
            {"start": 0.0, "end": 0.5, "text": "Hello"},
            {"start": 0.6, "end": 1.2, "text": "world"},
        ],
    },
    {
        "start": 2.5,
        "end": 5.0,
        "text": "This is a test",
        "words": [
            {"start": 2.5, "end": 2.8, "text": "This"},
            {"start": 2.9, "end": 3.1, "text": "is"},
            {"start": 3.2, "end": 3.4, "text": "a"},
            {"start": 3.5, "end": 4.0, "text": "test"},
        ],
    },
]


def test_format_srt_time():
    assert format_srt_time(0.0) == "00:00:00,000"
    assert format_srt_time(61.5) == "00:01:01,500"
    assert format_srt_time(3661.123) == "01:01:01,123"


def test_format_vtt_time():
    assert format_vtt_time(0.0) == "00:00:00.000"
    assert format_vtt_time(61.5) == "00:01:01.500"
    assert format_vtt_time(3661.123) == "01:01:01.123"


def test_write_srt(tmp_path):
    output = tmp_path / "out.srt"
    write_srt(SAMPLE_SEGMENTS, output)
    content = output.read_text()
    assert "1\n" in content
    assert "00:00:00,000 --> 00:00:00,500\n" in content
    assert "Hello\n" in content
    assert "6\n" in content
    assert "test\n" in content


def test_write_vtt(tmp_path):
    output = tmp_path / "out.vtt"
    write_vtt(SAMPLE_SEGMENTS, output)
    content = output.read_text()
    assert content.startswith("WEBVTT\n\n")
    assert "00:00:00.000 --> 00:00:00.500\n" in content
    assert "Hello\n" in content


def test_write_json(tmp_path):
    output = tmp_path / "out.json"
    write_json(SAMPLE_SEGMENTS, output)
    data = json.loads(output.read_text())
    assert "words" in data
    assert len(data["words"]) == 6
    assert data["words"][0]["text"] == "Hello"
    assert data["words"][0]["start"] == 0.0


def test_cli_missing_file(capsys):
    sys.argv = ["main.py", "nonexistent.wav"]
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "file not found" in captured.err


def test_e2e_mocked(tmp_path):
    wav_path = tmp_path / "test.wav"
    _create_silent_wav(wav_path, duration_ms=500)
    json_out = wav_path.with_suffix(".json")

    fake_result = {
        "segments": [
            {
                "start": 0.0,
                "end": 0.5,
                "text": "Test",
                "words": [{"start": 0.0, "end": 0.5, "text": "Test"}],
            }
        ]
    }

    mock_model = MagicMock()

    with (
        patch("main.load_model", return_value=mock_model),
        patch("main.transcribe_timestamped", return_value=fake_result),
    ):
        sys.argv = [
            "main.py",
            str(wav_path),
            "-m",
            "tiny",
            "-f",
            "json",
            "-o",
            str(json_out),
        ]
        main()

    assert json_out.exists()
    data = json.loads(json_out.read_text())
    assert data["words"][0]["text"] == "Test"
    assert data["words"][0]["start"] == 0.0
    assert data["words"][0]["end"] == 0.5


def test_e2e_srt_mocked(tmp_path):
    wav_path = tmp_path / "test.wav"
    _create_silent_wav(wav_path, duration_ms=500)
    srt_out = wav_path.with_suffix(".srt")

    fake_result = {
        "segments": [
            {
                "start": 0.0,
                "end": 1.0,
                "text": "Hello",
                "words": [
                    {"start": 0.0, "end": 0.5, "text": "Hello"},
                ],
            }
        ]
    }

    mock_model = MagicMock()

    with (
        patch("main.load_model", return_value=mock_model),
        patch("main.transcribe_timestamped", return_value=fake_result),
    ):
        sys.argv = [
            "main.py",
            str(wav_path),
            "-m",
            "tiny",
            "-f",
            "srt",
            "-o",
            str(srt_out),
        ]
        main()

    assert srt_out.exists()
    content = srt_out.read_text()
    assert "1\n" in content
    assert "00:00:00,000 --> 00:00:00,500\n" in content
    assert "Hello\n" in content


def _create_silent_wav(path: Path, duration_ms: int = 500, sample_rate: int = 16000):
    n_frames = int(sample_rate * duration_ms / 1000)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(b"\x00\x00" * n_frames)
