# Tests: Phase 3 — Source Management (T12–T14)

> Run these tests after Phase 3 changes. Report back results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Prerequisites

```bash
.venv\Scripts\activate
```

---

## Test 1: API starts and sources endpoint is reachable

**Steps:**
1. Start the API: `.venv\Scripts\uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload`
2. In another terminal, run: `curl http://localhost:8000/health`
3. Run: `curl http://localhost:8000/sources`

**What should happen:**
- Health check returns `{"status":"ok","service":"podsite-api"}`
- Sources endpoint returns `{"sources":[]}` (empty list)

**What should NOT happen:**
- 404 errors
- Server crashes on startup

**Questions:**
- [ ] Did the API start without errors?
- [ ] Did `/sources` return an empty array?

---

## Test 2: Create a text source

**Steps:**
1. Run:
```bash
curl -X POST http://localhost:8000/sources/text \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"Test Article\", \"content\": \"This is some test content for the podcast.\"}"
```

**What should happen:**
- Returns `201 Created` with a JSON object containing:
  - `id` (UUID string)
  - `title`: "Test Article"
  - `type`: "text"
  - `content`: "This is some test content for the podcast."
  - `word_count`: 8
  - `created_at` (ISO datetime)

**Questions:**
- [ ] Did the source get created with HTTP 201?
- [ ] Is the `word_count` correct (8 words)?
- [ ] Is the `id` a valid UUID?

---

## Test 3: List sources shows the created source

**Steps:**
1. Run: `curl http://localhost:8000/sources`

**What should happen:**
- Returns `{"sources": [...]}` with at least one source
- The source from Test 2 appears in the list

**Questions:**
- [ ] Does the list include the source you just created?
- [ ] Are all fields (id, title, type, word_count, created_at) present?

---

## Test 4: Delete a source

**Steps:**
1. Get a source ID from the list: `curl http://localhost:8000/sources`
2. Copy the `id` of the source you created
3. Delete it: `curl -X DELETE http://localhost:8000/sources/{id}`
4. Verify it's gone: `curl http://localhost:8000/sources`

**What should happen:**
- Delete returns `204 No Content`
- After deletion, the source no longer appears in the list

**What should NOT happen:**
- 404 when deleting
- 500 errors

**Questions:**
- [ ] Did the delete return 204?
- [ ] Is the source absent from the subsequent list?

---

## Test 5: Delete a non-existent source returns 404

**Steps:**
1. Run: `curl -X DELETE http://localhost:8000/sources/nonexistent-id`

**What should happen:**
- Returns `404 Not Found` with a JSON error detail

**Questions:**
- [ ] Did the API return 404?
- [ ] Is the error message clear?

---

## Test 6: Celery scrape task imports and configures correctly

**Steps:**
1. Run: `.venv\Scripts\python -c "from backend.tasks.scrape import scrape_source_task; print(f'Task name: {scrape_source_task.name}'); print(f'Max retries: {scrape_source_task.max_retries}')"`

**What should happen:**
- Task name is printed (e.g., `backend.tasks.scrape.scrape_source_task`)
- Max retries is 2

**Questions:**
- [ ] Did the task import without errors?
- [ ] Is the Celery task properly decorated?

---

## Report back

Once done, paste your answers to the questions above and describe anything unexpected.
The AI will review your answers and confirm whether everything is working correctly.