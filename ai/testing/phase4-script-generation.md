# Tests: Phase 4 — Script Generation (T15–T17)

> Run these tests after Phase 4 changes. Report back results.
> For each test: follow the steps, note what happens, and answer the questions.

---

## Prerequisites

```bash
.venv\Scripts\activate
```

---

## Test 1: All prompt files exist and load correctly

**Steps:**
1. Run:
```python
from pathlib import Path
prompts_dir = Path("backend/prompts")
files = ["system_base.txt", "conversational.txt", "interview.txt", "debate.txt", "educational.txt"]
for f in files:
    content = (prompts_dir / f).read_text().strip()
    print(f"{f}: {len(content)} chars, first line: {content.split(chr(10))[0]}")
```

**What should happen:**
- All 5 files are found and read without errors
- Each file has meaningful content (not empty)

**Questions:**
- [ ] Do all 5 prompt files exist and load?
- [ ] Is the system_base prompt clearly instructing JSON output?
- [ ] Are the 4 style prompts distinct from each other?

---

## Test 2: LLM service builds prompts correctly from files

**Steps:**
1. Run:
```python
from backend.services.llm import _build_system_prompt, _build_user_prompt

system = _build_system_prompt("interview", target_lines=60, duration_min=10)
print(f"System prompt ({len(system)} chars):")
print(system[:300])
print("...")

user = _build_user_prompt("Test content here.", "interview", 60)
print(f"\nUser prompt ({len(user)} chars):")
print(user[:200])
```

**What should happen:**
- System prompt includes base rules + interview style text
- `{target_lines}` and `{duration_min}` are replaced with actual values (60 and 10)
- User prompt contains the source content and style name

**Questions:**
- [ ] Does the system prompt contain both base rules and style instructions?
- [ ] Are the template variables properly replaced (no literal `{target_lines}` text)?
- [ ] Does the user prompt include the content and style?

---

## Test 3: Script parsing handles clean JSON

**Steps:**
1. Run:
```python
from backend.services.llm import _parse_script_response
import json

# Test with clean JSON
clean = json.dumps([{"speaker": 1, "text": "Hello"}, {"speaker": 2, "text": "Hi there"}])
result = _parse_script_response(clean)
print(f"Parsed {len(result)} lines: {result}")

# Test with markdown code fences
fenced = "```json\n" + clean + "\n```"
result2 = _parse_script_response(fenced)
print(f"Fenced parse: {len(result2)} lines")

print("Parsing tests PASSED")
```

**What should happen:**
- Clean JSON parses to a list of dicts
- Markdown-fenced JSON also parses correctly
- Both return the same result

**Questions:**
- [ ] Does clean JSON parse correctly?
- [ ] Does markdown-fenced JSON parse correctly?
- [ ] Are `speaker` values integers (1 or 2)?

---

## Test 4: Script parsing raises on invalid input

**Steps:**
1. Run:
```python
from backend.services.llm import _parse_script_response

try:
    _parse_script_response("This is not JSON at all")
    print("ERROR: Should have raised ValueError")
except ValueError as e:
    print(f"Correctly raised ValueError: {str(e)[:60]}...")

print("Error handling PASSED")
```

**What should happen:**
- `ValueError` is raised with a helpful error message

**Questions:**
- [ ] Does invalid JSON raise ValueError?
- [ ] Is the error message useful?

---

## Test 5: Celery script task imports and calculates target lines

**Steps:**
1. Run:
```python
from backend.tasks.script import generate_script_task, _calculate_target_lines

print(f"Task name: {generate_script_task.name}")
print(f"Max retries: {generate_script_task.max_retries}")

# Test line calculations
for mins in [5, 10, 15, 20]:
    lines = _calculate_target_lines(mins)
    print(f"  {mins} min: {lines} target lines")

print("Task config PASSED")
```

**What should happen:**
- Task name is printed (e.g., `backend.tasks.script.generate_script_task`)
- Max retries is 2
- 5 min → 30 lines, 10 min → 60 lines, 15 min → 90 lines, 20 min → 120 lines

**Questions:**
- [ ] Are target line calculations correct?
- [ ] Is the Celery task properly decorated?

---

## Report back

Once done, paste your answers to the questions above and describe anything unexpected.
The AI will review your answers and confirm whether everything is working correctly.