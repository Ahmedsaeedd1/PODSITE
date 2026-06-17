"""
Celery task for LLM script generation.
Chains after the scrape task. Generates podcast script via Groq API,
saves to artifacts, updates Job, and pushes SSE progress events.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.config import settings
from backend.models import Job, Source
from backend.services.llm import generate_script

# Standalone engine for Celery workers
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from backend.celery_app import celery_app


def _push_progress(job_id: str, progress: int, msg: str, status: str):
    """Push a progress event to Redis for the SSE endpoint to pick up."""
    import redis as redis_lib
    try:
        r = redis_lib.from_url(settings.redis_url)
        event = json.dumps({
            "status": status,
            "progress": progress,
            "msg": msg,
        })
        r.rpush(f"job:{job_id}:events", event)
        r.expire(f"job:{job_id}:events", 3600)
    except Exception:
        pass


def _calculate_target_lines(duration_min: int) -> int:
    """Calculate target dialogue lines from duration."""
    target_words = duration_min * settings.words_per_minute
    avg_words_per_line = 25
    return max(10, round(target_words / avg_words_per_line))


@celery_app.task(bind=True, max_retries=2, default_retry_delay=10)
def generate_script_task(self, job_id: str):
    """
    Celery task: generate a podcast script using Groq LLM.

    - Loads the Job and Source from DB
    - Calls generate_script() with the source content, style, and duration
    - Saves the response JSON to artifacts/scripts/{job_id}.json
    - Updates Job.script_path with the relative path
    - Pushes progress events to Redis for SSE streaming
    """
    db = SessionLocal()
    try:
        # Load job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")

        # Update job status to generating
        job.status = "generating"
        job.progress = 60
        job.status_msg = "Starting script generation..."
        db.commit()
        _push_progress(job_id, 60, "Starting script generation...", "generating")

        # Load source
        source = db.query(Source).filter(Source.id == job.source_id).first()
        if not source:
            raise ValueError(f"Source {job.source_id} not found for job {job_id}")

        if not source.content:
            raise ValueError(f"Source {source.id} has no content")

        # Truncate content if needed
        content = source.content
        words = content.split()
        max_words = settings.scraper_max_content_words
        if len(words) > max_words:
            content = " ".join(words[:max_words])

        # Calculate target lines
        target_lines = _calculate_target_lines(job.duration_min)

        job.status_msg = f"Generating {job.style} script ({target_lines} lines)..."
        db.commit()
        _push_progress(job_id, 65, f"Generating {job.style} script...", "generating")

        # Call the LLM service
        dialogue = generate_script(
            content=content,
            style=job.style,
            duration_min=job.duration_min,
            target_lines=target_lines,
        )

        job.progress = 85
        job.status_msg = f"Generated {len(dialogue)} dialogue lines"
        db.commit()
        _push_progress(job_id, 85, f"Generated {len(dialogue)} dialogue lines", "generating")

        # Build the full script JSON
        script_data = {
            "meta": {
                "source_title": source.title,
                "style": job.style,
                "duration_min": job.duration_min,
                "line_count": len(dialogue),
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            "dialogue": dialogue,
        }

        # Save to artifacts
        artifacts_dir = Path(settings.artifacts_dir)
        scripts_dir = artifacts_dir / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

        script_filename = f"{job_id}.json"
        script_path = scripts_dir / script_filename
        with open(script_path, "w", encoding="utf-8") as f:
            json.dump(script_data, f, indent=2, ensure_ascii=False)

        # Update job with script path (store relative to artifacts dir)
        job.script_path = f"scripts/{script_filename}"
        job.progress = 90
        job.status_msg = "Script saved, proceeding to TTS..."
        db.commit()
        _push_progress(job_id, 90, "Script saved, proceeding to TTS...", "generating")

        return {
            "job_id": job_id,
            "status": "script_generated",
            "line_count": len(dialogue),
            "script_path": job.script_path,
        }

    except Exception as exc:
        if job:
            job.status = "error"
            job.error_msg = str(exc)
            job.status_msg = f"Script generation failed: {str(exc)}"
            db.commit()
            _push_progress(job_id, 0, f"Script generation failed: {str(exc)}", "error")

        raise self.retry(exc=exc)

    finally:
        db.close()