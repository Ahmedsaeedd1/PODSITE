# Project Overview

## What this project is
Podsite transforms web content and plain text into AI-generated podcasts with natural two-speaker dialogue. The user scrapes a URL or pastes text, picks a style and duration, and the app generates a full script via Groq API then synthesises audio with Kokoro TTS.

## Tech stack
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
| Web scraper | Firecrawl | JS-capable scraper (replaces Crawl4AI) |
| HTML cleaner | BeautifulSoup4 | Content extraction |
| LLM inference | Groq API | Script generation via cloud API |
| LLM model | llama-3.3-70b-versatile | Dialogue writing |
| TTS engine | Kokoro TTS (local) | Speech synthesis |
| Audio mixing | Pydub + ffmpeg | Segment concat + WAV export |
| Containerisation | Docker + docker-compose | Service orchestration |

## Key folders
| Directory | Purpose |
|---|---|
| `frontend/` | Next.js 14 React application |
| `backend/` | FastAPI Python application |
| `backend/routers/` | API route handlers |
| `backend/tasks/` | Celery async task definitions |
| `backend/services/` | Business logic wrappers (scraper, LLM, TTS, audio) |
| `backend/prompts/` | LLM prompt template files |
| `artifacts/audio/` | Generated WAV output files |
| `artifacts/scripts/` | Generated JSON script files |
| `ai/` | AI assistant working memory and plans |

## Package manager
- Frontend: npm
- Backend: pip (requirements.txt)

## Run commands
- Backend API: `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- Celery worker: `celery -A celery_app worker --loglevel=info --concurrency=2`
- Frontend dev: `cd frontend && npm run dev`
- Docker compose: `docker-compose up -d`

## Notes
- Phase 1 complete. Next: Phase 2 (Backend core: config, database, models, schemas, celery).
- Firecrawl replaces Crawl4AI; Groq API replaces local Ollama.