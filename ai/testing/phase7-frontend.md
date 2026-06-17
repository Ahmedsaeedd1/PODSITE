# Phase 7 — Frontend (T24–T35) Verification

## Structure

```
frontend/src/
├── lib/
│   ├── types.ts          # T24 — Mirrors backend schemas
│   ├── api.ts            # T25 — Typed fetch helpers
│   ├── store.ts          # T26 — Zustand store
│   └── utils.ts          # (shadcn utility, pre-existing)
├── hooks/
│   └── useJobStream.ts   # T27 — SSE hook with polling fallback
├── components/
│   ├── AppShell.tsx       # T28 — Two-panel layout + tab routing
│   ├── SourceSidebar.tsx  # T29 — Source cards + delete
│   ├── AddSourceTabs.tsx  # T30 — Tab switcher
│   ├── WebsiteForm.tsx    # T30 — Website URL input
│   ├── TextForm.tsx       # T30 — Title + content textarea
│   ├── Studio.tsx         # T31 — Generation controls
│   ├── GenerationProgress.tsx  # T32 — Progress bar + SSE
│   ├── AudioPlayer.tsx    # T33 — WaveSurfer waveform player
│   └── DownloadPanel.tsx  # T34 — Download WAV + JSON buttons
└── app/
    ├── layout.tsx         # T35 — Metadata, fonts, Toaster
    └── page.tsx           # T35 — Renders AppShell
```

## Verification Checklist

### T24 — types.ts
- [ ] `Source` interface with id, title, type, url?, content, word_count, created_at
- [ ] `Job` interface with id, source_id, style, duration_min, status, progress, status_msg, script_path?, audio_path?, error_msg?, created_at, completed_at?
- [ ] `JobStatus` type: pending | scraping | generating | synthesising | mixing | done | error
- [ ] `StyleType` type: conversational | interview | debate | educational
- [ ] `GenerateRequest` with source_id, style, duration_min
- [ ] `GenerateResponse` with job_id
- [ ] `WebsiteSourceRequest` with url
- [ ] `TextSourceRequest` with title, content
- [ ] `ActiveTab` type: sources | studio

### T25 — api.ts
- [ ] `getSources()` — GET /sources → Source[]
- [ ] `addWebsiteSource(req)` — POST /sources/website → Source
- [ ] `addTextSource(req)` — POST /sources/text → Source
- [ ] `deleteSource(id)` — DELETE /sources/{id}
- [ ] `generatePodcast(req)` — POST /generate → GenerateResponse
- [ ] `getJob(id)` — GET /jobs/{id} → Job
- [ ] `getAudioUrl(jobId)` → string URL
- [ ] `getScriptUrl(jobId)` → string URL
- [ ] Base URL from env `NEXT_PUBLIC_API_URL`, default `http://localhost:8000`
- [ ] Error handling: throws on non-ok responses

### T26 — store.ts (Zustand)
- [ ] `sources` state array
- [ ] `activeJob` state (Job | null)
- [ ] `activeTab` state ("sources" | "studio")
- [ ] `setSources(sources)` action
- [ ] `addSource(source)` action
- [ ] `removeSource(id)` action
- [ ] `setActiveJob(job)` action
- [ ] `setActiveTab(tab)` action

### T27 — useJobStream.ts
- [ ] Connects to `GET /jobs/{id}/stream` via EventSource
- [ ] Parses JSON from each `onmessage` event
- [ ] Updates Zustand activeJob with parsed data
- [ ] Closes SSE on "done" or "error" status
- [ ] Falls back to polling (1000ms) if SSE errors out
- [ ] Cleanup on unmount

### T28 — AppShell.tsx
- [ ] Two-panel layout: sidebar + main
- [ ] Toaster (sonner) for notifications
- [ ] Sources/Studio tab bar at top
- [ ] Loads sources on mount via `getSources()`
- [ ] Shows Sources tab with source cards or empty state
- [ ] Shows Studio tab with: Studio, GenerationProgress, AudioPlayer, DownloadPanel as applicable
- [ ] Shows error banner when job status is "error"

### T29 — SourceSidebar.tsx
- [ ] Lists source cards with title, word count, type badge
- [ ] Delete button with confirmation dialog
- [ ] Calls `deleteSource()` API and removes from store on success
- [ ] Shows toast for success/failure
- [ ] Contains AddSourceTabs at top

### T30 — AddSourceTabs / WebsiteForm / TextForm
- [ ] Tab switcher between Website and Text
- [ ] WebsiteForm: URL input + "Add Website" button, loading state while scraping
- [ ] TextForm: title input + content textarea + "Add Text" button, loading state
- [ ] On success: adds source to store, clears form, shows toast
- [ ] On error: shows error toast

### T31 — Studio.tsx
- [ ] Source dropdown populated from store
- [ ] 4 style cards (conversational/interview/debate/educational)
- [ ] Duration selector: 5/10/15/20 min buttons
- [ ] Generate button calls POST /generate
- [ ] Sets activeJob placeholder immediately
- [ ] Disables button while job is in progress
- [ ] Connects useJobStream for active job

### T32 — GenerationProgress.tsx
- [ ] Shows progress percentage
- [ ] Animated progress bar
- [ ] Status message with emoji per state
- [ ] Null-safe — returns null if no activeJob

### T33 — AudioPlayer.tsx
- [ ] Renders WaveSurfer.js waveform
- [ ] Play/pause button
- [ ] Current time / duration display
- [ ] Loads audio from `/audio/{job_id}`
- [ ] Properly cleans up WaveSurfer instance on unmount or job change

### T34 — DownloadPanel.tsx
- [ ] "Download WAV" link → `/audio/{job_id}`
- [ ] "Download JSON" link → `/script/{job_id}`
- [ ] Only rendered when job status is "done"

### T35 — page.tsx / layout.tsx
- [ ] `layout.tsx`: title "PODSITE — AI Podcast Studio", proper description
- [ ] `page.tsx`: renders AppShell
- [ ] Root `.env` has `NEXT_PUBLIC_API_URL=http://localhost:8000`

## Manual Test Steps

1. Start backend: `cd backend && uvicorn backend.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Open http://localhost:3000
4. Add a website source via sidebar form
5. Add a text source
6. Verify sources appear in sidebar and in Sources tab
7. Delete a source — confirm dialog works
8. Switch to Studio tab
9. Select a source, style, duration
10. Click Generate — progress bar should appear
11. When done — audio player with waveform should show, download buttons visible
12. Verify error state shows error banner