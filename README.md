# MinuteMind

Turn meeting recordings and YouTube videos into transcripts, summaries, action items and answers.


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

## Limitations

- No user accounts: run it locally, not as a public service
- Transcription is slow on a CPU
- Hindi + English timestamps are approximate
- AI output can be wrong; check important points against the recording
- Audio is sent to Sarvam (Hindi + English only) and transcript text to Groq

## Future improvements

In-browser meeting recording, speaker names and live captions.
