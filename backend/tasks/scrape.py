"""
Celery task for scraping website content.
Updates Job status and pushes progress events to Redis for SSE streaming.
"""

import json
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.config import settings
from backend.models import Job, Source
from backend.services.scraper import scrape_url

# Create a standalone engine for Celery workers (no FastAPI dependency)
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
        r.expire(f"job:{job_id}:events", 3600)  # Auto-expire after 1 hour
    except Exception:
        pass  # Redis connection failure shouldn't crash the task


@celery_app.task(bind=True, max_retries=2, default_retry_delay=10)
def scrape_source_task(self, job_id: str):
    """
    Celery task: scrape the source content for a given job.

    - If the source is a 'website', runs Firecrawl scraper.
    - If the source is 'text', skips scraping (content already present).
    - Updates Job status/progress/status_msg in the database.
    - Pushes progress events to Redis for SSE streaming.
    """
    db = SessionLocal()
    try:
        # Load job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")

        # Update job status to scraping
        job.status = "scraping"
        job.progress = 5
        job.status_msg = "Starting scrape..."
        db.commit()
        _push_progress(job_id, 5, "Starting scrape...", "scraping")

        # Load source
        source = db.query(Source).filter(Source.id == job.source_id).first()
        if not source:
            raise ValueError(f"Source {job.source_id} not found for job {job_id}")

        if source.type == "website" and source.url:
            if not source.content:
                # Scrape the URL
                job.status_msg = f"Scraping {source.url}..."
                db.commit()
                _push_progress(job_id, 20, f"Scraping {source.url}...", "scraping")

                scraped = scrape_url(source.url)

                # Update source with scraped content
                source.title = scraped["title"] or source.title
                source.content = scraped["content"]
                source.word_count = scraped["word_count"]
                db.commit()

                job.progress = 50
                job.status_msg = f"Scraped {scraped['word_count']} words"
                db.commit()
                _push_progress(job_id, 50, f"Scraped {scraped['word_count']} words", "scraping")
            else:
                job.progress = 50
                job.status_msg = f"Using scraped website source ({source.word_count} words)"
                db.commit()
                _push_progress(job_id, 50, f"Using scraped website source ({source.word_count} words)", "scraping")

        elif source.type == "text":
            # Text sources don't need scraping
            job.progress = 50
            job.status_msg = f"Using text source ({source.word_count} words)"
            db.commit()
            _push_progress(job_id, 50, f"Using text source ({source.word_count} words)", "scraping")

        # Mark scraping as complete — next task in chain will proceed
        job.progress = 60
        job.status_msg = "Scrape complete"
        db.commit()
        _push_progress(job_id, 60, "Scrape complete", "scraping")

        return {"job_id": job_id, "status": "scraped", "word_count": source.word_count}

    except Exception as exc:
        # Update job with error
        if job:
            job.status = "error"
            job.error_msg = str(exc)
            job.status_msg = f"Scrape failed: {str(exc)}"
            db.commit()
            _push_progress(job_id, 0, f"Scrape failed: {str(exc)}", "error")

        # Retry if appropriate
        raise self.retry(exc=exc)

    finally:
        db.close()