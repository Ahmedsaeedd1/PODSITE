# Tests: Phase 5 — TTS and Audio (T18–T21)

> Run these tests after Phase 5 changes. Report back results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Prerequisites

```bash
.venv\Scripts\activate
```

---

## Test 1: TTS service maps voices correctly

**Steps:**
1. Run:
```python
from backend.services.tts_service import get_voice_for_speaker

voice1 = get_voice_for_speaker(1)
voice2 = get_voice_for_speaker(2)
print(f"Speaker 1 voice: {voice1}")
print(f"Speaker 2 voice: {voice2}")

try:
    get_voice_for_speaker(3)
    print("ERROR: Should have raised ValueError")
except ValueError as e:
    print(f"Invalid speaker correctly raises: {e}")
```

**What should happen:**
- Speaker 1 voice matches `KOKORO_VOICE_SPEAKER1` from env (default: `af_heart`)
- Speaker 2 voice matches `KOKORO_VOICE_SPEAKER2` from env (default: `am_liam`)
- Invalid speaker number raises ValueError

**Questions:**
- [ ] Do the voices match your env config?
- [ ] Does invalid speaker raise ValueError?

---

## Test 2: Audio mixer imports and configures correctly

**Steps:**
1. Run:
```python
from backend.services.audio_mixer import mix_segments
from pathlib import Path

# Can't test full mix without segments, but verify import works
print(f"mix_segments function: {mix_segments}")
print("Audio mixer OK")
```

**What should happen:**
- Import succeeds without errors
- Function reference is printed

**What should NOT happen:**
- Any import errors

**Questions:**
- [ ] Did the mixer import without errors?
- [ ] Is ffmpeg installed? (warning about ffmpeg may appear but is OK)

---

## Test 3: TTS Celery task imports and configures

**Steps:**
1. Run:
```python
from backend.tasks.tts import synthesise_tts_task
print(f"Task name: {synthesise_tts_task.name}")
print(f"Max retries: {synthesise_tts_task.max_retries}")
from backend.services.tts_service import synthesize_to_file, get_voice_for_speaker
print(f"Speaker 1: {get_voice_for_speaker(1)}")
print(f"Speaker 2: {get_voice_for_speaker(2)}")
```

**What should happen:**
- Task name is printed (e.g., `backend.tasks.tts.synthesise_tts_task`)
- Max retries is 2
- Voices match env vars

**Questions:**
- [ ] Is the Celery task properly decorated?
- [ ] Does it have the correct max_retries?

---

## Test 4: Mix Celery task imports and configures

**Steps:**
1. Run:
```python
from backend.tasks.mix import mix_audio_task
print(f"Task name: {mix_audio_task.name}")
print(f"Max retries: {mix_audio_task.max_retries}")
```

**What should happen:**
- Task name is printed
- Max retries is 2

**Questions:**
- [ ] Is the Celery task properly decorated?
- [ ] Are the retry settings correct?

---

## Test 5: Full Celery chain module scan

**Steps:**
1. Run:
```python
from backend.celery_app import celery_app

# List all registered tasks
registered = list(celery_app.tasks.keys())
relevant = [t for t in registered if 'backend.tasks' in t]
print("Registered backend tasks:")
for t in sorted(relevant):
    print(f"  - {t}")
```

**What should happen:**
- 4 tasks are registered from `backend.tasks`:
  - `backend.tasks.scrape.scrape_source_task`
  - `backend.tasks.script.generate_script_task`
  - `backend.tasks.tts.synthesise_tts_task`
  - `backend.tasks.mix.mix_audio_task`

**Questions:**
- [ ] Are all 4 Celery tasks registered?

---

## Report back

Once done, paste your answers to the questions above and describe anything unexpected.
The AI will review your answers and confirm whether everything is working correctly.