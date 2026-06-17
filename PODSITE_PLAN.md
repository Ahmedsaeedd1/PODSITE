# Podsite — AI Podcast Generation Platform
## Complete Implementation Plan for Cline

---

## Project Overview

Podsite transforms web content and plain text into AI-generated podcasts with natural two-speaker dialogue. The user scrapes a URL or pastes text, picks a style and duration, and the app generates a full script via a local LLM then synthesises audio with Kokoro TTS — all free, all local.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Next.js 14 (App Router) | SPA with tabs, SSE client |
| Styling | Tailwind CSS + shadcn/ui | UI components |
| State | Zustand | Client-side source/job state |
| Audio player | WaveSurfer.js | Waveform + playback |
| Backend | FastAPI + Uvicorn | REST API + SSE streaming |
| Validation | Pydantic v2 | Request/response schemas |
| Database | SQLAlchemy + SQLite | Sources and job persistence |
| Job queue | Celery + Redis | Async task orchestration |
| Web scraper | Crawl4AI | JS-capable free scraper |
| HTML cleaner | BeautifulSoup4 | Content extraction |
| LLM inference | Ollama (local) | Script generation |
| LLM model | Llama 3.1 8B or Mistral 7B | Dialogue writing |
| TTS engine | Kokoro TTS (local) | Speech synthesis |
| Audio mixing | Pydub + ffmpeg | Segment concat + WAV export |
| Containerisation | Docker + docker-compose | Service orchestration |

---

## Repository Structure

```
podsite/
├── .env                          # Environment variables (see section below)
├── .env.example                  # Committed template with placeholders
├── docker-compose.yml            # Redis + app services
├── README.md
│
├── frontend/                     # Next.js 14 application
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── components.json           # shadcn/ui config
│   │
│   ├── app/
│   │   ├── layout.tsx            # Root layout, fonts, Toaster
│   │   ├── page.tsx              # Main page — renders <AppShell />
│   │   └── globals.css
│   │
│   ├── components/
│   │   ├── AppShell.tsx          # Tab container (Sources | Studio)
│   │   ├── SourceSidebar.tsx     # List of saved sources with delete
│   │   ├── AddSourceTabs.tsx     # "Website" / "Text" sub-tabs
│   │   ├── WebsiteForm.tsx       # URL input + "Add Website" button
│   │   ├── TextForm.tsx          # Name + textarea + "Add Text" button
│   │   ├── Studio.tsx            # Source picker, style, duration, generate
│   │   ├── GenerationProgress.tsx# SSE progress bar + status messages
│   │   ├── AudioPlayer.tsx       # WaveSurfer waveform + controls
│   │   └── DownloadPanel.tsx     # Download WAV + JSON buttons
│   │
│   ├── lib/
│   │   ├── api.ts                # Typed fetch wrappers for all endpoints
│   │   ├── store.ts              # Zustand store (sources, activeJob)
│   │   └── types.ts              # Shared TS interfaces
│   │
│   └── hooks/
│       └── useJobStream.ts       # SSE hook — subscribes to /jobs/{id}/stream
│
├── backend/                      # FastAPI application
│   ├── requirements.txt
│   ├── main.py                   # App factory, CORS, router registration
│   ├── config.py                 # Settings loaded from .env via pydantic-settings
│   ├── database.py               # SQLAlchemy engine + session factory
│   ├── models.py                 # ORM models: Source, Job
│   ├── schemas.py                # Pydantic request/response models
│   ├── celery_app.py             # Celery instance + config
│   │
│   ├── routers/
│   │   ├── sources.py            # CRUD for sources
│   │   ├── generate.py           # Trigger generation, SSE stream
│   │   └── audio.py              # Serve WAV and JSON artifacts
│   │
│   ├── tasks/
│   │   ├── scrape.py             # Crawl4AI scrape task
│   │   ├── script.py             # Ollama LLM script generation task
│   │   ├── tts.py                # Kokoro TTS synthesis task
│   │   └── mix.py                # Pydub mixing + final WAV task
│   │
│   ├── services/
│   │   ├── scraper.py            # Crawl4AI wrapper + BS4 cleaner
│   │   ├── llm.py                # Ollama client + prompt builder
│   │   ├── tts_service.py        # Kokoro TTS wrapper
│   │   └── audio_mixer.py        # Pydub concat logic
│   │
│   └── prompts/
│       ├── system_base.txt       # Shared system instructions
│       ├── conversational.txt    # Style: natural friendly chat
│       ├── interview.txt         # Style: Q&A format
│       ├── debate.txt            # Style: contrasting perspectives
│       └── educational.txt       # Style: explanatory with questions
│
└── artifacts/                    # Runtime output directory (git-ignored)
    ├── audio/                    # Generated WAV files
    └── scripts/                  # Generated JSON scripts
```

---

## Environment Variables (.env)

Create a `.env` file in the project root. Below are all required and optional variables.

```env
# ─── Application ──────────────────────────────────────────────
APP_ENV=development               # development | production
SECRET_KEY=replace-with-random-32-char-string
ALLOWED_ORIGINS=http://localhost:3000

# ─── Database ─────────────────────────────────────────────────
DATABASE_URL=sqlite:///./podsite.db

# ─── Redis (Celery broker + result backend) ───────────────────
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# ─── Ollama (local LLM) ───────────────────────────────────────
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b           # or mistral:7b

# ─── Kokoro TTS ───────────────────────────────────────────────
KOKORO_VOICE_SPEAKER1=af_heart     # Voice for Speaker 1
KOKORO_VOICE_SPEAKER2=am_liam      # Voice for Speaker 2
KOKORO_SAMPLE_RATE=24000

# ─── Audio settings ───────────────────────────────────────────
AUDIO_PAUSE_BETWEEN_SEGMENTS_MS=200   # ms of silence between turns
ARTIFACTS_DIR=./artifacts             # Where WAV/JSON outputs are saved

# ─── Scraper ──────────────────────────────────────────────────
SCRAPER_TIMEOUT_SECONDS=30
SCRAPER_MAX_CONTENT_WORDS=8000        # Trim long pages before LLM

# ─── Podcast generation limits ────────────────────────────────
MAX_DURATION_MINUTES=20
WORDS_PER_MINUTE=150                  # Used to calculate target script length
```

**No paid API keys required.** Everything runs locally.

---

## Data Models

### Source
```
id            UUID, primary key
title         string — user-provided name or scraped page title
type          enum: "website" | "text"
url           string | null — only for website sources
content       text — cleaned extracted content
word_count    integer
created_at    datetime
```

### Job
```
id            UUID, primary key
source_id     UUID, foreign key → Source
style         enum: "conversational" | "interview" | "debate" | "educational"
duration_min  integer — 5 | 10 | 15 | 20
status        enum: "pending" | "scraping" | "generating" | "synthesising" | "mixing" | "done" | "error"
progress      integer — 0–100
status_msg    string — human-readable current step
script_path   string | null — relative path to JSON artifact
audio_path    string | null — relative path to WAV artifact
error_msg     string | null
created_at    datetime
completed_at  datetime | null
```

---

## API Endpoints

### Sources

| Method | Path | Body / Params | Response |
|---|---|---|---|
| GET | `/sources` | — | `Source[]` |
| POST | `/sources/website` | `{ url: string }` | `Source` |
| POST | `/sources/text` | `{ title: string, content: string }` | `Source` |
| DELETE | `/sources/{id}` | — | `204` |

### Generation

| Method | Path | Body / Params | Response |
|---|---|---|---|
| POST | `/generate` | `{ source_id, style, duration_min }` | `{ job_id }` |
| GET | `/jobs/{id}` | — | `Job` |
| GET | `/jobs/{id}/stream` | — | SSE stream (text/event-stream) |

### Artifacts

| Method | Path | Response |
|---|---|---|
| GET | `/audio/{job_id}` | WAV file (audio/wav) |
| GET | `/script/{job_id}` | JSON file (application/json) |

### SSE Event Shape
Each SSE event has `event: progress` and a JSON data payload:
```json
{ "status": "generating", "progress": 45, "msg": "Writing line 34 of 80..." }
```
Final event: `event: done` with `{ "audio_url": "...", "script_url": "..." }`
Error event: `event: error` with `{ "msg": "..." }`

---

## Celery Task Chain

When `POST /generate` is called, FastAPI enqueues this chain:

```
scrape_task(job_id)           # only if source is a website; skipped for text
  → generate_script_task(job_id)
  → synthesise_tts_task(job_id)
  → mix_audio_task(job_id)
```

Each task updates `Job.status`, `Job.progress`, and `Job.status_msg` in SQLite and sends an SSE event to any connected client.

---

## LLM Prompt Design

### System prompt (all styles share this base)
```
You are a professional podcast scriptwriter. You write natural, engaging dialogue 
between two hosts: Speaker 1 and Speaker 2. Rules:
- Output ONLY valid JSON: an array of objects with keys "speaker" (1 or 2) and "text"
- No markdown, no preamble, no explanation outside the JSON array
- Each turn should be 1–4 sentences — natural spoken length
- Aim for exactly {target_lines} lines total to fill {duration_min} minutes at 150 wpm
- Do not invent facts not present in the source content
```

### Style additions (appended to system prompt)
- **Conversational**: "Tone is warm, curious, and informal. Hosts agree and build on each other's points."
- **Interview**: "Speaker 1 is the interviewer asking focused questions. Speaker 2 is the expert giving detailed answers."
- **Debate**: "Hosts respectfully disagree. Each presents a different perspective on the topic."
- **Educational**: "Speaker 1 explains concepts clearly. Speaker 2 asks clarifying questions a curious non-expert would ask."

### User prompt
```
Here is the source content to base the podcast on:

---
{content}
---

Write a {style} podcast script of approximately {target_lines} lines.
```

### Target lines calculation
```
target_words = duration_min × 150
avg_words_per_line = 25
target_lines = target_words / avg_words_per_line
# e.g. 10 min → 1500 words → 60 lines
```

---

## Script JSON Format

```json
{
  "meta": {
    "source_title": "Article title",
    "style": "conversational",
    "duration_min": 10,
    "line_count": 62,
    "generated_at": "2025-06-15T10:30:00Z"
  },
  "dialogue": [
    { "speaker": 1, "text": "Welcome back! Today we're diving into..." },
    { "speaker": 2, "text": "I've been looking forward to this one." }
  ]
}
```

---

## Audio Pipeline Detail

```
For each dialogue line:
  1. Call Kokoro TTS with speaker voice (af_heart or am_liam)
  2. Save to artifacts/audio/{job_id}/segment_{n:04d}.wav
  3. Emit SSE progress event

After all segments:
  4. Load all segments with Pydub
  5. Insert 200ms silence AudioSegment between each
  6. Concatenate into one AudioSegment
  7. Export to artifacts/audio/{job_id}/final.wav at 24000 Hz
  8. Update Job record with audio_path
  9. Emit SSE done event
```

---

## Frontend State (Zustand Store)

```typescript
interface AppStore {
  // Sources
  sources: Source[]
  fetchSources: () => Promise<void>
  addSource: (s: Source) => void
  removeSource: (id: string) => void

  // Active generation job
  activeJob: Job | null
  setActiveJob: (j: Job | null) => void
  updateJobProgress: (progress: number, msg: string, status: string) => void

  // UI
  activeTab: 'sources' | 'studio'
  setActiveTab: (t: 'sources' | 'studio') => void
}
```

---

## Implementation Tasks

Work through these in order. Each is a self-contained unit Cline can implement.

### Phase 1 — Project scaffolding
- [ ] **T01** Initialise Next.js 14 app in `frontend/` with TypeScript, Tailwind, shadcn/ui
- [ ] **T02** Initialise FastAPI app in `backend/` with Uvicorn, folder structure, `requirements.txt`
- [ ] **T03** Create `docker-compose.yml` with Redis service and `podsite-backend` service
- [ ] **T04** Create `.env.example` with all variables listed above
- [ ] **T05** Create `artifacts/audio/` and `artifacts/scripts/` directories with `.gitkeep`

### Phase 2 — Backend core
- [ ] **T06** `backend/config.py` — pydantic-settings class loading all env vars
- [ ] **T07** `backend/database.py` — SQLAlchemy async engine, session dependency
- [ ] **T08** `backend/models.py` — Source and Job ORM models with enums
- [ ] **T09** `backend/schemas.py` — Pydantic request/response schemas for all endpoints
- [ ] **T10** `backend/main.py` — FastAPI app factory, CORS middleware, router mounts, lifespan (creates DB tables)
- [ ] **T11** `backend/celery_app.py` — Celery instance pointed at Redis

### Phase 3 — Source management
- [ ] **T12** `backend/services/scraper.py` — Crawl4AI async scrape + BS4 clean, returns `{ title, content, word_count }`
- [ ] **T13** `backend/routers/sources.py` — GET `/sources`, POST `/sources/website`, POST `/sources/text`, DELETE `/sources/{id}`
- [ ] **T14** `backend/tasks/scrape.py` — Celery task wrapping the scraper service, updates Job status

### Phase 4 — Script generation
- [ ] **T15** `backend/prompts/` — Write all five prompt files (base + 4 styles)
- [ ] **T16** `backend/services/llm.py` — Ollama client using `ollama` Python library; builds prompt, streams response, parses JSON array
- [ ] **T17** `backend/tasks/script.py` — Celery task; calls LLM service, saves JSON to `artifacts/scripts/`, updates Job, fires SSE progress

### Phase 5 — TTS and audio
- [ ] **T18** `backend/services/tts_service.py` — Kokoro TTS wrapper; takes text + voice, returns numpy audio array, saves WAV via soundfile
- [ ] **T19** `backend/tasks/tts.py` — Celery task; iterates dialogue lines, calls TTS service per line, fires SSE progress per segment
- [ ] **T20** `backend/services/audio_mixer.py` — Pydub: loads all segments, inserts silence, concatenates, exports final WAV
- [ ] **T21** `backend/tasks/mix.py` — Celery task wrapping mixer, updates Job with `audio_path`, fires `done` SSE

### Phase 6 — Generation router + SSE
- [ ] **T22** `backend/routers/generate.py` — POST `/generate` (enqueues chain, returns job_id); GET `/jobs/{id}` (polls Job); GET `/jobs/{id}/stream` (SSE — polls Redis for progress events, streams to client)
- [ ] **T23** `backend/routers/audio.py` — GET `/audio/{job_id}` and GET `/script/{job_id}` serving files from artifacts dir

### Phase 7 — Frontend
- [ ] **T24** `frontend/lib/types.ts` — TypeScript interfaces mirroring backend schemas
- [ ] **T25** `frontend/lib/api.ts` — Typed fetch helpers for all endpoints
- [ ] **T26** `frontend/lib/store.ts` — Zustand store
- [ ] **T27** `frontend/hooks/useJobStream.ts` — SSE hook with auto-reconnect and cleanup
- [ ] **T28** `frontend/components/AppShell.tsx` — Two-panel layout: sidebar (sources) + main (tabs)
- [ ] **T29** `frontend/components/SourceSidebar.tsx` — Renders source cards with word count and delete button
- [ ] **T30** `frontend/components/AddSourceTabs.tsx` + `WebsiteForm.tsx` + `TextForm.tsx`
- [ ] **T31** `frontend/components/Studio.tsx` — Source dropdown, style selector (4 cards), duration selector, Generate button
- [ ] **T32** `frontend/components/GenerationProgress.tsx` — Progress bar + animated status message driven by SSE
- [ ] **T33** `frontend/components/AudioPlayer.tsx` — WaveSurfer.js waveform, play/pause, scrub
- [ ] **T34** `frontend/components/DownloadPanel.tsx` — Download WAV + Download JSON buttons
- [ ] **T35** `frontend/app/page.tsx` and `layout.tsx` — Wire everything together

### Phase 8 — Polish and docs
- [ ] **T36** Error handling — surface Celery task errors back through SSE `error` event and show in UI toast
- [ ] **T37** Loading skeletons for source list and studio panel
- [ ] **T38** Responsive layout (mobile-friendly)
- [ ] **T39** `README.md` with setup instructions (install Ollama, pull model, run docker-compose, run frontend)

---

## Docker Compose

```yaml
version: "3.9"
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    restart: unless-stopped

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    env_file: .env
    volumes:
      - ./artifacts:/app/artifacts
      - ./podsite.db:/app/podsite.db
    depends_on:
      - redis
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  celery_worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    env_file: .env
    volumes:
      - ./artifacts:/app/artifacts
      - ./podsite.db:/app/podsite.db
    depends_on:
      - redis
    command: celery -A celery_app worker --loglevel=info --concurrency=2
```

> **Note:** Ollama and Kokoro TTS run on the host machine (not in Docker) and are accessed via `OLLAMA_BASE_URL=http://host.docker.internal:11434` on Mac/Windows or the host IP on Linux.

---

## Backend requirements.txt

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
pydantic==2.7.1
pydantic-settings==2.2.1
sqlalchemy==2.0.30
aiosqlite==0.20.0
celery==5.4.0
redis==5.0.4
crawl4ai==0.3.74
beautifulsoup4==4.12.3
ollama==0.2.1
kokoro==0.9.2
soundfile==0.12.1
numpy==1.26.4
pydub==0.25.1
python-multipart==0.0.9
httpx==0.27.0
```

---

## Frontend package.json (key deps)

```json
{
  "dependencies": {
    "next": "14.2.3",
    "react": "^18",
    "react-dom": "^18",
    "zustand": "^4.5.2",
    "wavesurfer.js": "^7.7.15",
    "@radix-ui/react-tabs": "^1.0.4",
    "@radix-ui/react-select": "^2.0.0",
    "@radix-ui/react-progress": "^1.0.3",
    "class-variance-authority": "^0.7.0",
    "clsx": "^2.1.1",
    "tailwind-merge": "^2.3.0",
    "lucide-react": "^0.378.0",
    "sonner": "^1.4.41"
  }
}
```

---

## Local Setup (for README)

```bash
# 1. Install and start Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.1:8b

# 2. Install Kokoro TTS
pip install kokoro soundfile

# 3. Install ffmpeg (required by pydub)
# macOS:  brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg

# 4. Copy env and fill in any overrides
cp .env.example .env

# 5. Start Redis + backend
docker-compose up -d

# 6. Start frontend
cd frontend && npm install && npm run dev

# App available at http://localhost:3000
# API available at http://localhost:8000/docs
```

---

## Key Implementation Notes for Cline

1. **SSE streaming**: FastAPI's `StreamingResponse` with `media_type="text/event-stream"` and `Cache-Control: no-cache`. The endpoint should poll a Redis list (keyed by job_id) that Celery tasks push progress events onto.

2. **Ollama JSON output**: Use `format="json"` in the Ollama API call and validate the response as a list of `{speaker, text}` objects. If parsing fails, retry once with an explicit repair prompt.

3. **Kokoro voice mapping**: Speaker 1 always uses `KOKORO_VOICE_SPEAKER1`, Speaker 2 uses `KOKORO_VOICE_SPEAKER2`. Both come from env vars.

4. **Content truncation**: Before sending to Ollama, truncate content to `SCRAPER_MAX_CONTENT_WORDS` (default 8000) to stay within context window.

5. **SQLite concurrency**: Use `check_same_thread=False` and a single `StaticPool` in development, or `aiosqlite` for async access. Celery workers should open their own sessions.

6. **CORS**: Allow `ALLOWED_ORIGINS` (from env) in FastAPI middleware. In development this is `http://localhost:3000`.

7. **Artifact paths**: Always store relative paths in the DB (`audio/{job_id}/final.wav`), resolve to absolute using `ARTIFACTS_DIR` at runtime.

8. **shadcn/ui init**: Run `npx shadcn-ui@latest init` in `frontend/` and add components: button, card, tabs, select, progress, input, textarea, badge, toast.
```
