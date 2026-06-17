# Tests: Phase 2 — Backend Core (T06–T11)

> Run these tests after Phase 2 changes. Report back results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Prerequisites

```bash
# Activate venv
.venv\Scripts\activate

# Ensure .env file exists with at least DATABASE_URL and dummy API keys
```

---

## Test 1: Configuration loads correctly

**Steps:**
1. Open `backend/config.py` and verify the `Settings` class matches `.env.example`
2. Run: `.venv\Scripts\python -c "from backend.config import settings; print(settings.database_url); print(settings.groq_model); print(settings.firecrawl_api_key)"`

**What should happen:**
- `database_url` prints `sqlite:///./podsite.db`
- `groq_model` prints `llama-3.3-70b-versatile`
- `firecrawl_api_key` prints an empty string (or your key if set)

**What should NOT happen:**
- Any import errors or crashes
- Missing attribute errors

**Questions:**
- [ ] Did the config import and print correctly?
- [ ] Are all env var names matching between `.env.example` and `config.py`?

---

## Test 2: Database engine creates tables

**Steps:**
1. Run: `.venv\Scripts\python -c "from backend.database import init_db, engine; init_db(); print('Tables created')"`
2. Check that a file `podsite.db` was created in the project root
3. Run: `.venv\Scripts\python -c "from sqlalchemy import inspect; from backend.database import engine; inspector = inspect(engine); print(inspector.get_table_names())"`

**What should happen:**
- `podsite.db` file appears in the project root
- `inspector.get_table_names()` returns `['sources', 'jobs']`

**What should NOT happen:**
- SQLAlchemy errors about missing tables
- The script crashes

**Questions:**
- [ ] Did `init_db()` run without errors?
- [ ] Does `podsite.db` exist?
- [ ] Are both `sources` and `jobs` tables listed?

---

## Test 3: ORM models can create and query records

**Steps:**
1. Run:
```python
from backend.database import SessionLocal, init_db
from backend.models import Source, Job

init_db()
db = SessionLocal()

# Create a source
source = Source(title="Test Article", type="text", content="Hello world", word_count=2)
db.add(source)
db.commit()
print(f"Source created: {source.id}")

# Create a job for that source
job = Job(source_id=source.id, style="conversational", duration_min=5)
db.add(job)
db.commit()
print(f"Job created: {job.id}")

# Query
sources = db.query(Source).all()
jobs = db.query(Job).all()
print(f"Sources count: {len(sources)}")
print(f"Jobs count: {len(jobs)}")
print(f"Job source title: {jobs[0].source.title}")

# Cleanup
db.delete(job)
db.delete(source)
db.commit()
db.close()
print("Cleanup complete")
```

**What should happen:**
- Source and Job are created with UUIDs
- The job correctly references the source via `job.source.title`
- Cleanup succeeds

**What should NOT happen:**
- Foreign key violations
- UUID generation fails
- Relationship queries fail

**Questions:**
- [ ] Did the ORM create and query records successfully?
- [ ] Is the relationship between Job and Source working?
- [ ] Did cleanup succeed?

---

## Test 4: Pydantic schemas validate correctly

**Steps:**
1. Run: `.venv\Scripts\python -c "
from backend.schemas import WebsiteSourceRequest, TextSourceRequest, GenerateRequest, SourceResponse, JobResponse
from datetime import datetime

# Test request schemas
ws = WebsiteSourceRequest(url='https://example.com')
print(f'Website source: {ws.url}')

ts = TextSourceRequest(title='Test', content='Some content')
print(f'Text source: {ts.title}')

gen = GenerateRequest(source_id='abc-123', style='interview', duration_min=10)
print(f'Generate: {gen.model_dump()}')

# Test response schemas
sr = SourceResponse(id='abc', title='Test', type='text', content='Hi', word_count=1, created_at=datetime.now())
print(f'Source response: {sr.id}')

jr = JobResponse(id='def', source_id='abc', style='conversational', duration_min=10, status='pending', progress=0, status_msg='Queued', created_at=datetime.now())
print(f'Job response: {jr.id}')

print('All schema validations PASSED')
"`

**What should happen:**
- All schema creations succeed
- No validation errors

**Questions:**
- [ ] Did all schemas validate without errors?
- [ ] Are optional fields (url, script_path, audio_path) truly optional?

---

## Test 5: Celery app initializes

**Steps:**
1. Run: `.venv\Scripts\python -c "from backend.celery_app import celery_app; print(f'Celery app: {celery_app.main}'); print(f'Broker: {celery_app.conf.broker_url}'); print(f'Backend: {celery_app.conf.result_backend}'); print('Celery OK')"`

**What should happen:**
- Celery app name is `podsite`
- Broker and backend URLs are printed

**Questions:**
- [ ] Did Celery initialize correctly?
- [ ] Are broker/backend URLs pointing to Redis?

---

## Report back

Once done, paste your answers to the questions above and describe anything unexpected.
The AI will review your answers and confirm whether everything is working correctly.