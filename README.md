# Podsite 🎙️

**AI-Powered Podcast Generation Platform**

Podsite is a full-stack web application that automatically generates high-quality podcast audio from website URLs or plain text. It uses the **Groq LLM API** for intelligent script generation and the **Kokoro TTS engine** for realistic voice synthesis. The entire pipeline — scraping, script writing, voice synthesis, and audio mixing — runs asynchronously via Celery, with real-time progress streamed to the UI.

---

## Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **Python 3.10+** | Runtime |
| **FastAPI** | REST API framework (async, auto-docs via Swagger) |
| **SQLite + SQLAlchemy** | Database and ORM |
| **Celery + Redis** | Async task queue (scraping, generation, TTS, mixing) |
| **Groq API (LLaMA)** | AI script generation |
| **Firecrawl API** | Website scraping (extracts clean content from URLs) |
| **Kokoro TTS** | Local text-to-speech pipeline |
| **Pydub + FFmpeg** | Audio mixing and segment assembly |
| **Redis** | Broker for Celery + SSE progress streaming |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **Next.js 14 (App Router)** | React framework |
| **TypeScript** | Type-safe code |
| **Tailwind CSS + shadcn/ui** | Styling and component library |
| **Zustand** | State management |
| **Wavesurfer.js** | Audio waveform visualization |
| **Sonner** | Toast notifications |

### Infrastructure
| Technology | Purpose |
|-----------|---------|
| **Docker Compose** | Redis service containerization |
| **Uvicorn** | ASGI server for FastAPI |

---

## Features

- **🌐 Website Import** — Paste any URL; Firecrawl extracts clean, readable content
- **📝 Text Import** — Write or paste your own text directly
- **🎭 4 Podcast Styles** — Conversational, Interview, Debate, Educational
- **⏱️ Custom Duration** — Choose podcast length (5–30 minutes)
- **🎙️ Natural Voice Synthesis** — Kokoro TTS with realistic multi-speaker dialogue
- **🎚️ Audio Mixing** — Automatic segment assembly with intro/outro
- **📊 Real-time Progress** — Live status streaming via SSE (scraping → generating → TTS → mixing)
- **▶️ Built-in Player** — Waveform audio player with seek, play, pause
- **📥 Download** — Export final audio (`.wav`) and script (`.json`)
- **📜 History** — View all generated podcasts with status and playback

---

## Project Structure

```
podsite/
│
├── backend/                          # FastAPI backend (Python)
│   ├── main.py                       # App entry, CORS, router mounts
│   ├── config.py                     # Pydantic Settings (env vars)
│   ├── database.py                   # SQLAlchemy engine + session
│   ├── models.py                     # SQLAlchemy ORM models (Source, Job)
│   ├── schemas.py                    # Pydantic request/response schemas
│   ├── celery_app.py                 # Celery app + autodiscover
│   ├── Dockerfile                    # Container image definition
│   │
│   ├── routers/                      # API route handlers
│   │   ├── sources.py                # POST/GET/DELETE sources
│   │   ├── generate.py               # POST start generation, GET job status + SSE
│   │   └── audio.py                  # GET audio/script downloads + history
│   │
│   ├── services/                     # Business logic & external integrations
│   │   ├── scraper.py                # Firecrawl website scraping
│   │   ├── llm.py                    # Groq API + prompt dispatch
│   │   ├── tts_service.py            # Kokoro TTS pipeline
│   │   └── audio_mixer.py            # Pydub segment assembly + mixing
│   │
│   ├── tasks/                        # Celery async tasks (pipeline stages)
│   │   ├── __init__.py               # Import all tasks for registration
│   │   ├── scrape.py                 # scrape_source_task (Firecrawl)
│   │   ├── script.py                 # generate_script_task (Groq LLM)
│   │   ├── tts.py                    # synthesise_tts_task (Kokoro)
│   │   └── mix.py                    # mix_audio_task (Pydub)
│   │
│   └── prompts/                      # LLM system prompt templates
│       ├── system_base.txt           # Base system instruction
│       ├── conversational.txt        # Conversational style prompt
│       ├── interview.txt             # Interview style prompt
│       ├── debate.txt                # Debate style prompt
│       └── educational.txt           # Educational style prompt
│
├── frontend/                         # Next.js frontend (TypeScript)
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx            # Root layout + providers
│   │   │   ├── page.tsx              # Main page (mounts AppShell)
│   │   │   └── globals.css           # Global Tailwind styles
│   │   │
│   │   ├── components/               # React UI components
│   │   │   ├── AppShell.tsx          # Main layout shell (sidebar + content)
│   │   │   ├── SourceSidebar.tsx     # Source list sidebar
│   │   │   ├── AddSourceTabs.tsx     # Tab switcher (website / text)
│   │   │   ├── WebsiteForm.tsx       # URL input form
│   │   │   ├── TextForm.tsx          # Text input form
│   │   │   ├── Studio.tsx            # Podcast generation form
│   │   │   ├── GenerationProgress.tsx # Live pipeline progress display
│   │   │   ├── AudioPlayer.tsx       # Waveform player
│   │   │   ├── DownloadPanel.tsx     # Audio + script download buttons
│   │   │   ├── PodcastHistory.tsx    # Past podcasts list
│   │   │   └── ui/skeleton.tsx       # Loading skeleton
│   │   │
│   │   ├── hooks/
│   │   │   └── useJobStream.ts       # SSE streaming hook
│   │   │
│   │   └── lib/
│   │       ├── types.ts              # TypeScript type definitions
│   │       ├── api.ts                # API client functions
│   │       ├── store.ts              # Zustand global state
│   │       └── utils.ts              # Utility helpers
│   │
│   ├── tailwind.config.ts            # Tailwind CSS configuration
│   └── components.json               # shadcn/ui configuration
│
├── artifacts/                        # Generated output files
│   ├── audio/                        # Per-job WAV segments + final mix
│   └── scripts/                      # Per-job JSON script files
│
├── ai/                               # AI-assisted development docs
│   └── testing/                      # Test plans by phase
│
├── docker-compose.yml                # Redis container definition
├── .env.example                      # Environment variable template
├── .env                              # Environment variables (API keys)
└── README.md                         # This file
```

---

## Prerequisites

1. **Python 3.10+**
2. **Node.js 18+**
3. **Docker Desktop** (for Redis)
4. **FFmpeg** (for audio mixing) — [Download from gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
5. **API Keys**:
   - [Groq API Key](https://console.groq.com) — for LLM script generation
   - [Firecrawl API Key](https://www.firecrawl.dev) — for website scraping

---

## Setup

### 1. Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

```
GROQ_API_KEY=gsk_your_key_here
FIRECRAWL_API_KEY=fc_your_key_here
```

### 2. Install FFmpeg

Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) (**release essentials** build), extract to `C:\ffmpeg`, and add the `bin` folder to your **User PATH** environment variable.

Verify:
```cmd
ffmpeg -version
```

---

## How to Run

You need **4 terminals** for the full application stack.

### Terminal 1 — Redis Database

```bash
docker compose up -d redis
```

### Terminal 2 — Backend (FastAPI)

```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
uvicorn backend.main:app --reload
```

The API will be available at **http://localhost:8000** with auto-generated Swagger docs at **http://localhost:8000/docs**.

### Terminal 3 — Celery Worker

```bash
venv\Scripts\activate
celery -A backend.celery_app worker --loglevel=info --pool=solo
```

### Terminal 4 — Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

The UI will be available at **http://localhost:3000**.

---

## Usage

1. Open **http://localhost:3000** in your browser
2. Go to the **Sources** tab and either:
   - Paste a website URL → click **Add Source**
   - Write/paste text → click **Add Source**
3. Switch to the **Studio** tab, select your source, choose a podcast style and duration
4. Click **Generate Podcast** — the pipeline will run:
   - 🔍 **Scraping** — extracts content from the source
   - ✍️ **Generating** — LLM writes a natural script in the chosen style
   - 🗣️ **Synthesising** — Kokoro TTS generates multi-speaker audio segments
   - 🎚️ **Mixing** — segments are assembled into the final audio file
5. Once done, listen to the podcast in the built-in player and download the audio or script

---

## Pipeline Details

| Stage | Task | Service | Description |
|-------|------|---------|-------------|
| 1. Scrape | `scrape_source_task` | Firecrawl API | Extracts clean text from website URL |
| 2. Generate | `generate_script_task` | Groq API (LLaMA) | Writes a podcast script in the selected style |
| 3. Synthesise | `synthesise_tts_task` | Kokoro TTS | Converts script lines to natural-sounding speech |
| 4. Mix | `mix_audio_task` | Pydub + FFmpeg | Assembles segments into final audio with transitions |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/sources/website` | Create a source from a URL (triggers scraping) |
| `POST` | `/api/sources/text` | Create a source from manual text input |
| `GET` | `/api/sources` | List all sources |
| `GET` | `/api/sources/{id}` | Get a single source |
| `DELETE` | `/api/sources/{id}` | Delete a source |
| `POST` | `/api/generate` | Start a podcast generation job |
| `GET` | `/api/generate/{job_id}` | Get job status |
| `GET` | `/api/generate/{job_id}/stream` | SSE endpoint for live progress |
| `GET` | `/api/audio/{job_id}` | Stream/download final audio file |
| `GET` | `/api/audio/{job_id}/script` | Download script JSON |
| `GET` | `/api/audio/history` | List all generated podcasts |

---

## Running with Docker (all services)

If you prefer to run everything in Docker:

```bash
docker compose up -d
```

This starts all 3 services defined in `docker-compose.yml`:
- **Redis** on port 6379
- **Backend (FastAPI)** on port 8000
- **Celery Worker** (no exposed port, processes tasks)

**Note:** The frontend currently requires a separate `npm run dev` outside Docker.