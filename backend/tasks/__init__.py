"""Celery task modules - imported here to register with Celery app."""
from backend.tasks.scrape import scrape_source_task
from backend.tasks.script import generate_script_task
from backend.tasks.tts import synthesise_tts_task
from backend.tasks.mix import mix_audio_task

__all__ = [
    "scrape_source_task",
    "generate_script_task",
    "synthesise_tts_task",
    "mix_audio_task",
]