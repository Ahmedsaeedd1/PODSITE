"""
Celery task for TTS synthesis.
Iterates dialogue lines from the saved script, synthesises each segment,
saves individual WAV files, and pushes SSE progress events.
"""

import json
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
from backend.services.tts_service import synthesize_to_file, get_voice_for_speaker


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


@celery_app.task(bind=True, max_retries=2, default_retry_delay=10)
def synthesise_tts_task(self, job_id: str):
    """
    Celery task: synthesise TTS for each dialogue line.

    - Loads the saved script JSON from artifacts/scripts/{job_id}.json
    - Iterates each dialogue line
    - Maps speaker (1|2) to the correct Kokoro voice from env
    - Calls TTS service per line
    - Saves each segment as artifacts/audio/{job_id}/segment_{n:04d}.wav
    - Pushes SSE progress per segment (range: 90% → 95%)
    """
    db = SessionLocal()
    try:
        # Load job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")

        # Update status
        job.status = "synthesising"
        job.progress = 90
        job.status_msg = "Starting TTS synthesis..."
        db.commit()
        _push_progress(job_id, 90, "Starting TTS synthesis...", "synthesising")

        # Load the script JSON
        artifacts_dir = Path(settings.artifacts_dir)
        script_path = artifacts_dir / "scripts" / f"{job_id}.json"
        if not script_path.exists():
            raise FileNotFoundError(f"Script file not found: {script_path}")

        with open(script_path, "r", encoding="utf-8") as f:
            script_data = json.load(f)

        dialogue = script_data.get("dialogue", [])
        if not dialogue:
            raise ValueError(f"No dialogue lines found in {script_path}")

        total_lines = len(dialogue)
        audio_dir = artifacts_dir / "audio" / job_id
        audio_dir.mkdir(parents=True, exist_ok=True)

        # Synthesise each line
        for i, line in enumerate(dialogue):
            speaker = line.get("speaker", 1)
            text = line.get("text", "")

            if not text.strip():
                continue

            voice = get_voice_for_speaker(speaker)
            segment_path = audio_dir / f"segment_{i:04d}.wav"

            samples = synthesize_to_file(text, voice, segment_path)

            # Calculate progress: 90% → 95% over all segments
            progress = 90 + int((i + 1) / total_lines * 5)
            job.progress = min(progress, 95)
            job.status_msg = f"TTS segment {i + 1}/{total_lines} (speaker {speaker})"
            db.commit()
            _push_progress(job_id, progress, f"TTS segment {i + 1}/{total_lines}", "synthesising")

        # All segments complete
        job.progress = 95
        job.status_msg = f"TTS complete: {total_lines} segments"
        db.commit()
        _push_progress(job_id, 95, f"TTS complete: {total_lines} segments", "synthesising")

        return {
            "job_id": job_id,
            "status": "synthesised",
            "segments": total_lines,
            "audio_dir": str(audio_dir),
        }

    except Exception as exc:
        if job:
            job.status = "error"
            job.error_msg = str(exc)
            job.status_msg = f"TTS failed: {str(exc)}"
            db.commit()
            _push_progress(job_id, 0, f"TTS failed: {str(exc)}", "error")

        raise self.retry(exc=exc)

    finally:
        db.close()