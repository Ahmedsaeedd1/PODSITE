"""
SQLAlchemy ORM models for Source and Job.
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship

from backend.database import Base


class Source(Base):
    __tablename__ = "sources"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    type = Column(SAEnum("website", "text", name="source_type"), nullable=False)
    url = Column(String(1024), nullable=True)
    content = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    jobs = relationship("Job", back_populates="source", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Source(id={self.id}, title='{self.title}', type='{self.type}')>"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    source_id = Column(String(36), ForeignKey("sources.id"), nullable=False)
    style = Column(
        SAEnum("conversational", "interview", "debate", "educational", name="job_style"),
        nullable=False,
    )
    duration_min = Column(Integer, nullable=False)
    status = Column(
        SAEnum(
            "pending", "scraping", "generating", "synthesising", "mixing", "done", "error",
            name="job_status",
        ),
        nullable=False,
        default="pending",
    )
    progress = Column(Integer, nullable=False, default=0)
    status_msg = Column(String(255), nullable=False, default="Queued")
    script_path = Column(String(512), nullable=True)
    audio_path = Column(String(512), nullable=True)
    error_msg = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    source = relationship("Source", back_populates="jobs")

    def __repr__(self):
        return f"<Job(id={self.id}, status='{self.status}', progress={self.progress})>"