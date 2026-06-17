"""
Source management endpoints.
CRUD for podcast sources (website and text).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Source
from backend.schemas import (
    SourceResponse,
    SourceListResponse,
    WebsiteSourceRequest,
    TextSourceRequest,
)
from backend.services.scraper import scrape_url

router = APIRouter(prefix="/sources", tags=["Sources"])


@router.get("", response_model=SourceListResponse)
async def list_sources(db: Session = Depends(get_db)):
    """Get all saved sources, newest first."""
    sources = db.query(Source).order_by(Source.created_at.desc()).all()
    return SourceListResponse(sources=sources)


@router.post("/website", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_website_source(
    request: WebsiteSourceRequest,
    db: Session = Depends(get_db),
):
    """Scrape a URL and create a Source from the scraped content."""
    try:
        scraped = scrape_url(request.url)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "scraping_error", "msg": str(e), "code": "SCRAPE_FAILED"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "type": "scraping_error",
                "msg": f"Failed to scrape URL: {str(e)}",
                "code": "SCRAPE_ERROR",
            },
        )

    source = Source(
        title=scraped["title"] or request.url,
        type="website",
        url=request.url,
        content=scraped["content"],
        word_count=scraped["word_count"],
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.post("/text", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_text_source(
    request: TextSourceRequest,
    db: Session = Depends(get_db),
):
    """Create a Source from pasted text."""
    word_count = len(request.content.split())
    source = Source(
        title=request.title,
        type="text",
        content=request.content,
        word_count=word_count,
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: str,
    db: Session = Depends(get_db),
):
    """Delete a source by ID."""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "not_found", "msg": f"Source {source_id} not found", "code": "SOURCE_NOT_FOUND"},
        )
    db.delete(source)
    db.commit()
    return None