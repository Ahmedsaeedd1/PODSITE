"""
Artifact serving router — download generated WAV and JSON files.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import SessionLocal, get_db
from backend.models import Job

router = APIRouter(tags=["Artifacts"])


@router.get("/audio/{job_id}")
async def download_audio(job_id: str, db: Session = Depends(get_db)):
    """Download the final WAV file for a completed job."""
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

    if not job.audio_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Audio not ready for job '{job_id}' (status: {job.status})",
                "code": "AUDIO_NOT_READY",
            },
        )

    artifacts_dir = Path(settings.artifacts_dir)
    file_path = artifacts_dir / job.audio_path

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Audio file not found: {job.audio_path}",
                "code": "FILE_NOT_FOUND",
            },
        )

    return FileResponse(
        path=str(file_path),
        media_type="audio/wav",
        filename=f"podcast-{job_id}.wav",
    )


@router.get("/script/{job_id}")
async def download_script(job_id: str, db: Session = Depends(get_db)):
    """Download the generated JSON script for a completed job."""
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

    if not job.script_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Script not ready for job '{job_id}' (status: {job.status})",
                "code": "SCRIPT_NOT_READY",
            },
        )

    artifacts_dir = Path(settings.artifacts_dir)
    file_path = artifacts_dir / job.script_path

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "type": "not_found",
                "msg": f"Script file not found: {job.script_path}",
                "code": "FILE_NOT_FOUND",
            },
        )

    return FileResponse(
        path=str(file_path),
        media_type="application/json",
        filename=f"podcast-{job_id}.json",
    )