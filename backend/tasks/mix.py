"""
Celery task for audio mixing.
Loads all TTS segments, mixes them into a single WAV, updates Job,
and fires the final "done" SSE event.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.config import settings
from backend.models import Job

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from backend.celery_app import celery_app
from backend.services.audio_mixer import mix_segments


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


def _push_done(job_id: str, audio_url: str, script_url: str):
    """Push the final 'done' SSE event with download URLs."""
    import redis as redis_lib
    try:
        r = redis_lib.from_url(settings.redis_url)
        event = json.dumps({
            "status": "done",
            "progress": 100,
            "msg": "Podcast generated successfully!",
            "audio_url": audio_url,
            "script_url": script_url,
        })
        r.rpush(f"job:{job_id}:events", event)
        r.expire(f"job:{job_id}:events", 3600)
    except Exception:
        pass


@celery_app.task(bind=True, max_retries=2, default_retry_delay=10)
def mix_audio_task(self, job_id: str):
    """
    Celery task: mix all TTS segments into a final WAV.

    - Loads the count of segments from the saved script JSON
    - Calls mix_segments() to concatenate with silence gaps
    - Saves final WAV to artifacts/audio/{job_id}/final.wav
    - Updates Job.audio_path, status to "done", progress to 100
    - Pushes a final "done" SSE event with download URLs
    """
    db = SessionLocal()
    try:
        # Load job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")

        # Update status
        job.status = "mixing"
        job.progress = 96
        job.status_msg = "Mixing audio segments..."
        db.commit()
        _push_progress(job_id, 96, "Mixing audio segments...", "mixing")

        # Determine paths
        artifacts_dir = Path(settings.artifacts_dir)
        segments_dir = artifacts_dir / "audio" / job_id

        # Load the script to get number of dialogue lines = segments
        script_path = artifacts_dir / "scripts" / f"{job_id}.json"
        if not script_path.exists():
            raise FileNotFoundError(f"Script file not found: {script_path}")

        with open(script_path, "r", encoding="utf-8") as f:
            script_data = json.load(f)

        dialogue = script_data.get("dialogue", [])
        if not dialogue:
            raise ValueError(f"No dialogue lines found in {script_path}")

        num_segments = len(dialogue)

        # Mix segments
        output_path = artifacts_dir / "audio" / job_id / "final.wav"
        mix_segments(segments_dir, output_path)

        # Update job
        job.audio_path = f"audio/{job_id}/final.wav"
        job.status = "done"
        job.progress = 100
        job.status_msg = "Podcast generated successfully!"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()

        # Push final "done" SSE event with download URLs
        audio_url = f"/audio/{job_id}"
        script_url = f"/script/{job_id}"
        _push_done(job_id, audio_url, script_url)

        return {
            "job_id": job_id,
            "status": "done",
            "audio_path": job.audio_path,
            "audio_url": audio_url,
            "script_url": script_url,
        }

    except Exception as exc:
        if job:
            job.status = "error"
            job.error_msg = str(exc)
            job.status_msg = f"Audio mix failed: {str(exc)}"
            db.commit()
            _push_progress(job_id, 0, f"Audio mix failed: {str(exc)}", "error")

        raise self.retry(exc=exc)

    finally:
        db.close()