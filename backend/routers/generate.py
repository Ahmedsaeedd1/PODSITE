"""
Generation router — create jobs, poll status, SSE streaming.
"""

import asyncio
import json
import os

import redis as redis_lib
from celery import chain
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import get_db
from backend.models import Job, Source
from backend.schemas import GenerateRequest, GenerateResponse, JobResponse, JobWithSourceResponse

router = APIRouter(tags=["Generation"])

VALID_STYLES = ["conversational", "interview", "debate", "educational"]
VALID_DURATIONS = [5, 10, 15, 20]


@router.post("/generate", response_model=GenerateResponse, status_code=status.HTTP_201_CREATED)
async def create_generation_job(
    request: GenerateRequest,
    db: Session = Depends(get_db),
):
    """
    Create a new podcast generation job and enqueue the Celery chain.

    Chain: scrape → script → tts → mix
    """
    # Validate source exists
    source = db.query(Source).filter(Source.id == request.source_id).first()
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Source '{request.source_id}' not found",
                "code": "SOURCE_NOT_FOUND",
            },
        )

    # Validate style
    if request.style not in VALID_STYLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "type": "validation_error",
                "msg": f"Invalid style '{request.style}'. Must be one of: {', '.join(VALID_STYLES)}",
                "code": "INVALID_STYLE",
            },
        )

    # Validate duration
    if request.duration_min not in VALID_DURATIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "type": "validation_error",
                "msg": f"Invalid duration '{request.duration_min}'. Must be one of: {', '.join(map(str, VALID_DURATIONS))}",
                "code": "INVALID_DURATION",
            },
        )

    # Create job record
    job = Job(
        source_id=request.source_id,
        style=request.style,
        duration_min=request.duration_min,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Enqueue Celery chain (immutable signatures — each task receives only job_id)
    from backend.tasks.scrape import scrape_source_task
    from backend.tasks.script import generate_script_task
    from backend.tasks.tts import synthesise_tts_task
    from backend.tasks.mix import mix_audio_task

    task_chain = chain(
        scrape_source_task.si(job.id),
        generate_script_task.si(job.id),
        synthesise_tts_task.si(job.id),
        mix_audio_task.si(job.id),
    )
    task_chain.apply_async()

    return GenerateResponse(job_id=job.id)


@router.get("/jobs", response_model=list[JobWithSourceResponse])
async def list_jobs(db: Session = Depends(get_db)):
    """Get all jobs, joined with their source titles."""
    results = (
        db.query(Job, Source.title)
        .join(Source, Job.source_id == Source.id)
        .order_by(Job.created_at.desc())
        .all()
    )
    
    response = []
    for job, title in results:
        job_dict = job.__dict__.copy()
        job_dict.pop("_sa_instance_state", None)
        response.append(JobWithSourceResponse(**job_dict, source_title=title))
        
    return response


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, db: Session = Depends(get_db)):
    """Get current status of a generation job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Job '{job_id}' not found",
                "code": "JOB_NOT_FOUND",
            },
        )
    return job


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(job_id: str, db: Session = Depends(get_db)):
    """Delete a job and its associated files."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Job '{job_id}' not found",
                "code": "JOB_NOT_FOUND",
            },
        )

    # Delete associated files if they exist
    if job.audio_path and os.path.exists(job.audio_path):
        try:
            os.remove(job.audio_path)
        except Exception:
            pass  # Ignore file deletion errors
    
    if job.script_path and os.path.exists(job.script_path):
        try:
            os.remove(job.script_path)
        except Exception:
            pass
            
    # Delete from DB
    db.delete(job)
    db.commit()


@router.get("/jobs/{job_id}/stream")
async def stream_job(job_id: str):
    """
    SSE endpoint — streams progress events from Redis.
    Celery tasks push events to Redis list `job:{job_id}:events`.
    Stream stops on 'done' or 'error' event.
    """

    async def event_generator():
        redis_client = None
        try:
            redis_client = redis_lib.from_url(settings.redis_url)
            redis_key = f"job:{job_id}:events"

            while True:
                event_data = redis_client.lpop(redis_key)
                if event_data:
                    try:
                        parsed = json.loads(event_data)
                        yield f"data: {json.dumps(parsed)}\n\n"

                        if parsed.get("status") in ("done", "error"):
                            return
                    except json.JSONDecodeError:
                        yield f"data: {event_data}\n\n"
                else:
                    await asyncio.sleep(0.3)
        except Exception:
            yield (
                f"data: {json.dumps({'status': 'error', 'msg': 'SSE connection error', 'progress': 0})}\n\n"
            )
        finally:
            if redis_client:
                redis_client.close()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )