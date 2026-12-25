"""Speech to text with timestamps: Whisper for English, Sarvam for Hinglish."""

import io
import os
import wave
from functools import lru_cache
from pathlib import Path

import requests
from pydub import AudioSegment

SARVAM_URL = "https://api.sarvam.ai/speech-to-text"
# Short pieces give finer timestamps (the REST API accepts at most 30 seconds).
SARVAM_PIECE_SECONDS = 12
LANGUAGES = ("english", "hinglish")


def segment(start: float, end: float, text: str) -> dict:
    return {"start": round(start, 2), "end": round(end, 2), "text": text.strip()}


@lru_cache(maxsize=1)
def load_whisper():
    import whisper  # slow to import, so only when needed

    return whisper.load_model(os.getenv("WHISPER_MODEL", "small"))


def transcribe_whisper(path: Path, offset: float) -> list[dict]:
    model = load_whisper()
    result = model.transcribe(str(path), fp16=model.device.type != "cpu")
    return [
        segment(offset + s["start"], offset + s["end"], s["text"])
        for s in result["segments"]
        if s["text"].strip()
    ]


def quiet_cuts(audio: AudioSegment) -> list[tuple[int, int]]:
    """Split at the quietest point near each limit, so words are not cut in half."""
    limit, search, step = SARVAM_PIECE_SECONDS * 1000, 4000, 100
    pieces, start = [], 0
    while len(audio) - start > limit:
        options = range(start + limit - search, start + limit, step)
        end = min(options, key=lambda t: audio[t : t + 200].rms) + 100
        pieces.append((start, end))
        start = end
    pieces.append((start, len(audio)))
    return pieces


def transcribe_sarvam(path: Path, offset: float) -> list[dict]:
    """Translate to English. Timestamps mark each short piece."""
    key = os.getenv("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("SARVAM_API_KEY is not set in backend/.env")

    audio = AudioSegment.from_wav(path)
    segments = []
    for start_ms, end_ms in quiet_cuts(audio):
        piece = audio[start_ms:end_ms]
        buffer = io.BytesIO()
        piece.export(buffer, format="wav")

        response = requests.post(
            SARVAM_URL,
            headers={"api-subscription-key": key},
            files={"file": ("piece.wav", buffer.getvalue(), "audio/wav")},
            data={"model": os.getenv("SARVAM_TRANSLATE_MODEL", "saaras:v4"), "mode": "translate"},
            timeout=120,
        )
        if not response.ok:
            raise RuntimeError(f"Sarvam error {response.status_code}: {response.text[:300]}")

        text = response.json().get("transcript", "")
        if text.strip():
            start = offset + start_ms / 1000
            segments.append(segment(start, start + len(piece) / 1000, text))
    return segments


def duration_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()


def transcribe(chunks: list[Path], language: str = "english", on_chunk=None) -> list[dict]:
    language = language.lower()
    if language not in LANGUAGES:
        raise ValueError(f"Language must be one of: {', '.join(LANGUAGES)}")
    engine = transcribe_sarvam if language == "hinglish" else transcribe_whisper

    segments, offset = [], 0.0
    for number, chunk in enumerate(chunks, 1):
        print(f"Transcribing chunk {number}/{len(chunks)}...")
        if on_chunk:
            on_chunk(number, len(chunks))
        segments += engine(chunk, offset)
        offset += duration_seconds(chunk)

    if not segments:
        raise ValueError("No speech found in this audio.")
    return segments


def to_text(segments: list[dict]) -> str:
    return " ".join(s["text"] for s in segments)
