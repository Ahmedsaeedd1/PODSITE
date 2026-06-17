"""
Firecrawl web scraper service.
Scrapes a URL and returns clean title, content, and word count.
"""

from bs4 import BeautifulSoup
from firecrawl import FirecrawlApp

from backend.config import settings


def scrape_url(url: str) -> dict:
    """
    Scrape a URL using Firecrawl and return clean content.

    Returns:
        dict with keys: title, content, word_count
    """
    api_key = settings.firecrawl_api_key
    if not api_key:
        raise ValueError("FIRECRAWL_API_KEY environment variable is not set")

    timeout = settings.scraper_timeout_seconds
    max_words = settings.scraper_max_content_words

    app = FirecrawlApp(api_key=api_key)

    # Scrape the URL — Firecrawl returns a Document object with attribute access
    scrape_result = app.scrape_url(url)

    # Extract title
    title = ""
    if hasattr(scrape_result, "metadata") and scrape_result.metadata:
        if isinstance(scrape_result.metadata, dict):
            title = scrape_result.metadata.get("title", "")
        else:
            title = getattr(scrape_result.metadata, "title", "")
    if not title and hasattr(scrape_result, "title"):
        title = scrape_result.title or ""

    # Extract and clean content
    raw_content = ""
    if hasattr(scrape_result, "content") and scrape_result.content:
        raw_content = scrape_result.content
    elif hasattr(scrape_result, "markdown") and scrape_result.markdown:
        raw_content = scrape_result.markdown
    elif isinstance(scrape_result, dict):
        raw_content = scrape_result.get("content", scrape_result.get("markdown", ""))

    # Clean HTML if present
    soup = BeautifulSoup(raw_content, "html.parser")
    clean_text = soup.get_text(separator=" ", strip=True)

    # Truncate to max words
    words = clean_text.split()
    if len(words) > max_words:
        words = words[:max_words]
        clean_text = " ".join(words)

    word_count = len(words)

    return {
        "title": title,
        "content": clean_text,
        "word_count": word_count,
    }