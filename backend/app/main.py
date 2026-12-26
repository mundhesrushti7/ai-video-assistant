import logging
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app import db, pipeline
from app.auth import media_key, require_password
from app.services import chat
from app.services.transcriber import LANGUAGES

MAX_UPLOAD_MB = 500
MEDIA_TYPES = {".mp3", ".mp4", ".m4a", ".wav", ".webm", ".mov", ".mkv", ".ogg"}
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Jobs cannot survive a restart, so mark unfinished ones as failed.
    db.run("UPDATE meetings SET status = 'failed', error = 'The server restarted. Please try again.' "
           "WHERE status IN ('queued', 'processing')")
    yield


app = FastAPI(title="AI Video Assistant API", lifespan=lifespan)
app.middleware("http")(require_password)  # added first, so CORS still wraps its replies
ORIGINS = ["http://localhost:3000"] + [
    o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()
]
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])


def find(meeting_id: str) -> dict:
    meeting = db.get(meeting_id)
    if not meeting:
        raise HTTPException(404, "Meeting not found.")
    return meeting


def save_upload(upload: UploadFile, meeting_id: str) -> Path:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in MEDIA_TYPES:
        raise HTTPException(400, f"Unsupported file type. Use: {', '.join(sorted(MEDIA_TYPES))}")
    folder = db.DATA_DIR / "media"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{meeting_id}{suffix}"  # never trust the uploaded file name

    size = 0
    with path.open("wb") as out:
        while block := upload.file.read(1024 * 1024):
            size += len(block)
            if size > MAX_UPLOAD_MB * 1024 * 1024:
                out.close()
                path.unlink()
                raise HTTPException(413, f"Files can be at most {MAX_UPLOAD_MB} MB.")
            out.write(block)
    return path


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/meetings", status_code=202)
def create_meeting(url: str = Form(""), language: str = Form("english"),
                   file: UploadFile | None = File(None)):
    url, language = url.strip(), language.lower()
    if language not in LANGUAGES:
        raise HTTPException(400, "Language must be english or hinglish.")
    if bool(url) == bool(file):
        raise HTTPException(400, "Send either a YouTube link or a file.")

    meeting_id = uuid.uuid4().hex
    if url:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or parsed.hostname not in YOUTUBE_HOSTS:
            raise HTTPException(400, "Only YouTube links are supported.")
        source, title, media = url, "YouTube video", None
    else:
        path = save_upload(file, meeting_id)
        source, title, media = str(path), file.filename, path.name

    db.create(meeting_id, title=title, source=url or file.filename, language=language, media=media)
    pipeline.worker.submit(pipeline.process, meeting_id, source, language)
    return {"id": meeting_id}


@app.get("/api/meetings")
def list_meetings():
    return db.run("SELECT id, title, created, status, progress FROM meetings "
                  "ORDER BY created DESC LIMIT 50")


@app.get("/api/meetings/{meeting_id}")
def get_meeting(meeting_id: str):
    return {**find(meeting_id), "media_key": media_key(meeting_id)}


@app.get("/api/meetings/{meeting_id}/media")
def get_media(meeting_id: str):
    media = find(meeting_id)["media"]
    if not media:
        raise HTTPException(404, "This meeting has no uploaded file.")
    return FileResponse(db.DATA_DIR / "media" / media)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.post("/api/meetings/{meeting_id}/chat")
def chat_with_meeting(meeting_id: str, body: Question):
    meeting = find(meeting_id)
    if meeting["status"] != "done":
        raise HTTPException(409, "This meeting is not ready yet.")
    history = meeting["chat"] or []
    try:
        reply = chat.ask(meeting_id, body.question, history,
                         overview=" ".join(meeting["result"]["summary"]))
    except Exception:
        log.exception("Chat failed")
        raise HTTPException(502, "The chat service is unavailable. Try again shortly.")
    db.update(meeting_id, chat=[*history, [body.question, reply["answer"]]])
    return reply


@app.delete("/api/meetings/{meeting_id}", status_code=204)
def delete_meeting(meeting_id: str):
    meeting = find(meeting_id)
    if meeting["status"] in ("queued", "processing"):
        raise HTTPException(409, "Wait for the analysis to finish.")
    if meeting["status"] == "done":
        chat.delete_meeting(meeting_id)
    if meeting["media"]:
        (db.DATA_DIR / "media" / meeting["media"]).unlink(missing_ok=True)
    db.run("DELETE FROM meetings WHERE id = ?", (meeting_id,))
