# Progress Log

A running log of what has been completed. Update after every meaningful task.

## Format
- [date or session] — what was done, what files were changed, what is next

---

- 2026-06-15 — **Phase 1 completed**: Next.js frontend, FastAPI backend, docker-compose, .env.example, artifacts/, venv with pip deps. Firecrawl replaces Crawl4AI. Groq API replaces Ollama.

- 2026-06-15 — **Phase 2 completed (T06–T11)**: config.py, database.py, models.py, schemas.py, main.py (with lifespan), celery_app.py.

- 2026-06-15 — **Phase 3 completed (T12–T14)**: Firecrawl scraper service, sources router (4 endpoints), Celery scrape task with Redis SSE push.

- 2026-06-15 — **Phase 4 completed (T15–T17)**: 5 prompt files, Groq llm.py (loads from files, JSON response_format), Celery script task (saves JSON, SSE progress).

- 2026-06-15 — **Phase 5 completed (T18–T21)**: Kokoro TTS service, TTS Celery task, Pydub audio mixer, mix Celery task with final "done" SSE event.

- 2026-06-15 — **Phase 6 completed (T22–T23)**:
  - **T22** — `backend/routers/generate.py` with 3 endpoints:
    - `POST /generate` — validates source/style/duration, creates Job, enqueues Celery chain (scrape → script → tts → mix), returns `{ job_id }`
    - `GET /jobs/{id}` — returns full JobResponse from DB
    - `GET /jobs/{id}/stream` — SSE `StreamingResponse` polling Redis `job:{id}:events` with LPOP + asyncio.sleep(0.3)
  - **T23** — `backend/routers/audio.py` with 2 endpoints:
    - `GET /audio/{job_id}` — serves `audio/wav` FileResponse from artifacts or 404
    - `GET /script/{job_id}` — serves `application/json` FileResponse from artifacts or 404
  - All 3 routers (sources, generate, audio) mounted in `backend/main.py`
  - **Verification** — All imports pass
  - **Test file** at `ai/testing/phase6-generation-router.md`

- 2026-06-16 — **Phase 7 completed (T24–T35)**:
  - **T24** — `frontend/src/lib/types.ts` mirrors all backend schemas: Source, Job, JobStatus, StyleType, GenerateRequest/Response, etc.
  - **T25** — `frontend/src/lib/api.ts` typed fetch helpers for all 8 endpoints; BASE_URL from env `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`)
  - **T26** — `frontend/src/lib/store.ts` Zustand store with sources[], activeJob, activeTab + actions
  - **T27** — `frontend/src/hooks/useJobStream.ts` SSE hook with polling fallback; connects to `/jobs/{id}/stream`, parses events, updates store, auto-closes on done/error
  - **T28** — `frontend/src/components/AppShell.tsx` two-panel layout (sidebar + main) with Source/Studio tab bar, loads sources on mount
  - **T29** — `frontend/src/components/SourceSidebar.tsx` source cards with type badge, word count, delete button with confirmation
  - **T30** — `AddSourceTabs.tsx` + `WebsiteForm.tsx` + `TextForm.tsx` tabbed UI for adding website/text sources with loading state
  - **T31** — `frontend/src/components/Studio.tsx` source dropdown, 4 style cards, duration selector (5/10/15/20), Generate button calling POST /generate
  - **T32** — `frontend/src/components/GenerationProgress.tsx` animated progress bar + status message driven by activeJob
  - **T33** — `frontend/src/components/AudioPlayer.tsx` WaveSurfer.js waveform with play/pause + time display
  - **T34** — `frontend/src/components/DownloadPanel.tsx` Download WAV + Download JSON buttons (shown on "done" status)
  - **T35** — `frontend/src/app/layout.tsx` (title/description metadata), `frontend/src/app/page.tsx` (renders AppShell)
  - **.env** — Added `NEXT_PUBLIC_API_URL=http://localhost:8000`
  - **Dependencies** — Added zustand, sonner, wavesurfer.js
  - **Verification** — `npm run dev` starts on http://localhost:3000 with zero compilation errors
  - **Test file** at `ai/testing/phase7-frontend.md`

- 2026-06-16 — **Phase 8 completed (T36–T39)**:
  - **T36** — Implemented error handling. `useJobStream.ts` catches `error` status and shows Sonner toast. `GenerationProgress.tsx` shows red error state.
  - **T37** — Implemented loading skeletons via `shadcn/ui` Skeleton component in `SourceSidebar.tsx` and `Studio.tsx`, controlled by `isLoadingSources` in Zustand.
  - **T38** — Added responsive layout to `AppShell.tsx` and `SourceSidebar.tsx` (stacking sidebar on mobile via `flex-col md:flex-row`).
  - **T39** — Wrote comprehensive `README.md` with setup instructions.
  - **Test file** at `ai/testing/phase8-final.md`
  - **Next:** Project complete! Ready for user deployment.
