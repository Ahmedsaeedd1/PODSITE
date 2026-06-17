"""
Pydantic v2 request/response schemas for all API endpoints.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


# ─── Source Schemas ───────────────────────────────────────────

class SourceBase(BaseModel):
    title: str
    type: str  # "website" | "text"
    url: Optional[str] = None
    content: str
    word_count: int


class SourceCreate(SourceBase):
    pass


class SourceResponse(SourceBase):
    id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SourceListResponse(BaseModel):
    sources: list[SourceResponse]


# ─── Website Source Schemas ───────────────────────────────────

class WebsiteSourceRequest(BaseModel):
    url: str


# ─── Text Source Schemas ──────────────────────────────────────

class TextSourceRequest(BaseModel):
    title: str
    content: str


# ─── Job Schemas ──────────────────────────────────────────────

class JobBase(BaseModel):
    source_id: str
    style: str  # "conversational" | "interview" | "debate" | "educational"
    duration_min: int


class GenerateRequest(BaseModel):
    source_id: str
    style: str = "conversational"
    duration_min: int = 10


class GenerateResponse(BaseModel):
    job_id: str


class JobResponse(JobBase):
    id: str
    status: str
    progress: int
    status_msg: str
    script_path: Optional[str] = None
    audio_path: Optional[str] = None
    error_msg: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


class JobWithSourceResponse(JobResponse):
    source_title: str