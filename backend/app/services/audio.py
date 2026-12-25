"""Turn a YouTube link or local file into short WAV chunks ready for transcription."""

from pathlib import Path

import yt_dlp
from pydub import AudioSegment

CHUNK_MINUTES = 10
MAX_HOURS = 2


def is_url(source: str) -> bool:
    return source.startswith(("http://", "https://"))


def download_audio(url: str, job_dir: Path) -> Path:
    """Download the audio of one video (never a whole playlist)."""
    options = {
        "format": "bestaudio/best",
        "outtmpl": str(job_dir / "source.%(ext)s"),
        "noplaylist": True,
        "match_filter": yt_dlp.utils.match_filter_func(f"!is_live & duration <= {MAX_HOURS * 3600}"),
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "wav"}],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])

    wav_path = job_dir / "source.wav"
    if not wav_path.exists():
        raise RuntimeError("Could not download audio. Use a link to a single video (not live, up to 2 hours).")
    return wav_path


def split_audio(path: Path, job_dir: Path, chunk_minutes: int = CHUNK_MINUTES) -> list[Path]:
    """Convert to 16 kHz mono and cut into chunks."""
    audio = AudioSegment.from_file(path).set_channels(1).set_frame_rate(16000)
    chunk_ms = chunk_minutes * 60 * 1000

    if len(audio) > MAX_HOURS * 3600 * 1000:
        raise ValueError(f"Recordings can be at most {MAX_HOURS} hours long.")

    chunks = []
    for index, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk_path = job_dir / f"chunk_{index}.wav"
        audio[start : start + chunk_ms].export(chunk_path, format="wav")
        chunks.append(chunk_path)

    if not chunks:
        raise ValueError("No audio found in this file.")
    return chunks


def process_input(source: str, job_dir: Path) -> list[Path]:
    """The caller owns job_dir and deletes it when the job is finished."""
    source = source.strip().strip('"')

    if is_url(source):
        path = download_audio(source, job_dir)
    else:
        path = Path(source)
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {source}")

    return split_audio(path, job_dir)
