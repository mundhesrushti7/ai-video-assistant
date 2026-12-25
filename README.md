# AI Video Assistant

Turn a meeting video or YouTube link into a transcript, summary, action items and a chat.

**Status:** in development (stage 1: project setup).

## Run the backend

Needs Python 3.10+ and FFmpeg.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

Open http://localhost:8000/api/health
