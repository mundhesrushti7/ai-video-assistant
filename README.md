# MinuteMind

Turn meeting recordings and YouTube videos into transcripts, summaries, action items and answers.

**Live demo:** https://ai-video-assistant-jet.vercel.app

The password is available on request. The backend runs on my own computer, so the demo works only while it is online.

## Try it

1. Open the live demo and enter the password.
2. Upload a recording or paste a YouTube link, and choose the spoken language.
3. Click **Analyse meeting** and wait for the results.
4. Read the summary and action items, click timestamps, or ask a question under **Ask AI**.

## Features

- Upload audio or video (up to 500 MB and 2 hours), or paste a YouTube link
- English transcription with Whisper; Hindi + English speech translated to English with Sarvam
- Summary, action items, decisions and open questions
- Chat about a recording, with clickable timestamps
- Searchable transcript, saved history, notes download, light and dark mode

## How it works

```mermaid
flowchart LR
  A[File or YouTube link] --> B[FFmpeg / yt-dlp]
  B --> C{Language}
  C -->|English| D[Whisper, local]
  C -->|Hindi + English| E[Sarvam API]
  D --> F[Timestamped transcript]
  E --> F
  F --> G[Groq LLM: summary and actions]
  F --> H[MiniLM embeddings + ChromaDB]
  H --> I[Chat with citations]
```

**Stack:** Next.js, React, FastAPI, SQLite, LangChain, ChromaDB, Whisper, Sarvam, Groq

## Run it locally

Needs Python 3.12, Node.js 20.9+, FFmpeg and Deno (for YouTube).

Backend (Windows PowerShell):

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env    # add GROQ_API_KEY and SARVAM_API_KEY
uvicorn app.main:app --reload
```

Frontend (second terminal):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Run backend tests with `pytest` inside `backend`.

## Going live

The frontend is hosted on Vercel and reaches the local backend through ngrok.

1. In `backend/.env`, set `APP_PASSWORD` and `ALLOWED_ORIGINS` (the Vercel address).
2. In Vercel, set the root directory to `frontend` and `NEXT_PUBLIC_API_URL` to the ngrok domain, then deploy.
3. Start the backend: `uvicorn app.main:app`
4. Start the tunnel: `ngrok http 8000`

## Limitations

- One shared password, no individual user accounts
- The live demo depends on a personal computer being online
- Transcription is slow on a CPU
- Hindi + English timestamps are approximate
- AI output can be wrong; check important points against the recording
- Audio is sent to Sarvam (Hindi + English only) and transcript text to Groq

## Future improvements

A public sample demo, in-browser meeting recording, speaker names and live captions.
