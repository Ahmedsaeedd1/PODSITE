# Phase 8: Final End-to-End Test

This test document covers the entire user journey through the Podsite application from adding a source to playing the generated audio.

## Prerequisites
- Redis is running via Docker on port 6379.
- Celery worker is running (`celery -A backend.celery_worker.celery_app worker --loglevel=info --pool=solo`).
- FastAPI backend is running (`uvicorn backend.main:app --reload`).
- Next.js frontend is running (`npm run dev`).
- Groq and Firecrawl API keys are configured in `.env`.

## Test Cases

### Test 1: Layout & Skeleton Rendering
**Action:** Open `http://localhost:3000` on a slow connection.
**Expected:** 
- The sidebar shows three pulsating Skeleton cards while sources are fetched.
- The Studio tab shows a Skeleton dropdown.
- On small screens, the sidebar stacks gracefully above the main tabs (`md:flex-row`).

### Test 2: Adding a Website Source
**Action:** Go to the "Sources" tab. Enter `https://example.com` and click "Add Source".
**Expected:** 
- The button changes to a loading state.
- After a moment, a new card appears in the sidebar titled "Example Domain" with the correct word count.

### Test 3: Podcast Generation
**Action:** Go to the "Studio" tab. Select "Example Domain", "Conversational" style, and "5 min" duration. Click "Generate Podcast".
**Expected:**
- The `GenerationProgress.tsx` component appears.
- It steps through `Queued` -> `Scraping...` -> `Writing script...` -> `Generating speech...` -> `Mixing audio...`
- The progress bar fills up smoothly.

### Test 4: Audio Playback & Download
**Action:** Wait for Generation to reach 100%.
**Expected:**
- The progress bar disappears and the `AudioPlayer` waveform appears.
- Play/Pause functionality works.
- Download buttons appear for WAV and JSON. Clicking them downloads valid files from the `/audio/` and `/script/` endpoints.

### Test 5: Error Handling
**Action:** Disconnect the internet or provide an invalid source that cannot be processed by the LLM. Click Generate.
**Expected:**
- Celery task fails.
- The `useJobStream` hook intercepts the error event.
- A red `sonner` toast appears in the top right.
- The progress bar turns red and displays "❌ Failed".
