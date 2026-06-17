# Tests: Phase 6 — Generation Router + SSE (T22–T23)

> Run these tests after Phase 6 changes. Report back results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Prerequisites

```bash
.venv\Scripts\activate
# Start Redis: docker run -d -p 6379:6379 redis:7-alpine
# Start API: .venv\Scripts\uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Test 1: POST /generate creates a job and returns job_id

**Steps:**
1. Create a source first:
```bash
curl -s -X POST http://localhost:8000/sources/text \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","content":"Test content for podcast generation."}'
```
2. Copy the `id` from response
3. Generate:
```bash
curl -s -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"source_id":"REPLACE_WITH_ID","style":"conversational","duration_min":5}'
```

**What should happen:**
- Source created with 201
- Generate returns 201 with `{"job_id": "uuid-string"}`

**Questions:**
- [ ] Did generate return 201 with a valid UUID job_id?

---

## Test 2: GET /jobs/{id} returns full job status

**Steps:**
```bash
curl -s http://localhost:8000/jobs/JOB_ID | python -m json.tool
```

**What should happen:**
- Returns full JobResponse with all fields: id, source_id, style, duration_min, status, progress, status_msg, created_at, script_path, audio_path, error_msg, completed_at

**Questions:**
- [ ] Do all job fields appear in the response?
- [ ] Is initial status "pending"?

---

## Test 3: GET /jobs/{id}/stream returns SSE

**Steps:**
```bash
curl -N http://localhost:8000/jobs/JOB_ID/stream
```
(Press Ctrl+C after a few seconds)

**What should happen:**
- Connection stays open, empty until Celery pushes events
- Events formatted as `data: {"status":"...","progress":...,"msg":"..."}`

**Questions:**
- [ ] Does the SSE endpoint connect without errors?
- [ ] Is the media type `text/event-stream`?

---

## Test 4: GET /audio/{id} returns 404 for unfinished job

**Steps:**
```bash
curl -s http://localhost:8000/audio/JOB_ID
```

**What should happen:**
- Returns 404 with `"code": "AUDIO_NOT_READY"` and current status

**Questions:**
- [ ] Does it return 404 with a helpful message?

---

## Test 5: GET /script/{id} returns 404 for unfinished job

**Steps:**
```bash
curl -s http://localhost:8000/script/JOB_ID
```

**What should happen:**
- Returns 404 with `"code": "SCRIPT_NOT_READY"`

**Questions:**
- [ ] Does it return 404 with a helpful message?

---

## Test 6: Input validation on POST /generate

**Steps:**
1. Invalid style:
```bash
curl -s -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"source_id":"abc","style":"invalid","duration_min":5}'
```
2. Invalid duration:
```bash
curl -s -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"source_id":"abc","style":"conversational","duration_min":3}'
```
3. Non-existent source:
```bash
curl -s -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"source_id":"nonexistent","style":"conversational","duration_min":5}'
```

**What should happen:**
- Invalid style → 400 `INVALID_STYLE`
- Invalid duration → 400 `INVALID_DURATION`
- Non-existent source → 404 `SOURCE_NOT_FOUND`

**Questions:**
- [ ] Are all validation errors returned correctly?

---

## Report back
Paste your answers. The AI will confirm everything is working.