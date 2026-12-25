"""Runs one analysis in the background and records its progress."""

import logging
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app import db
from app.services import audio, chat, insights, transcriber

log = logging.getLogger(__name__)
# One job at a time: Whisper needs a lot of memory.
worker = ThreadPoolExecutor(max_workers=1)


def process(meeting_id: str, source: str, language: str) -> None:
    def stage(step: str, progress: int) -> None:
        db.update(meeting_id, status="processing", step=step, progress=progress)

    try:
        with tempfile.TemporaryDirectory() as folder:
            stage("Extracting audio", 5)
            chunks = audio.process_input(source, Path(folder))
            segments = transcriber.transcribe(
                chunks,
                language,
                on_chunk=lambda n, total: stage(
                    f"Transcribing part {n} of {total}", 20 + 45 * (n - 1) // total
                ),
            )
        db.update(meeting_id, segments=segments)

        stage("Writing summary and actions", 70)
        result = insights.analyse(transcriber.to_text(segments))

        stage("Preparing chat", 90)
        chat.index_meeting(segments, meeting_id)

        db.update(meeting_id, status="done", step="Ready", progress=100,
                  result=result, title=result["title"])
    except Exception as error:
        log.exception("Analysis %s failed", meeting_id)
        known = isinstance(error, (ValueError, RuntimeError, FileNotFoundError))
        message = str(error)[:300] if known else "Something went wrong. Check the server log."
        db.update(meeting_id, status="failed", step="Failed", error=message)
