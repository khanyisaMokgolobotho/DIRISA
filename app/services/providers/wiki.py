from typing import Protocol

import requests
from bs4 import BeautifulSoup

from app.models.knowledge import KnowledgeDocument


class WikiScraper(Protocol):
    def scrape(self, start_url: str) -> list[KnowledgeDocument]:
        """Scrape wiki content into knowledge documents."""


class BasicWikiScraper:
    """Fallback scraper for static HTML pages used in local development and tests."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    def scrape(self, start_url: str) -> list[KnowledgeDocument]:
        response = requests.get(start_url, timeout=self.timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        title = soup.title.string.strip() if soup.title and soup.title.string else start_url
        content = soup.get_text(separator="\n", strip=True)
        pdf_links = [
            anchor["href"]
            for anchor in soup.select("a[href]")
            if anchor["href"].lower().endswith(".pdf")
        ]
        return [
            KnowledgeDocument(
                title=title,
                url=start_url,
                content=content,
                documents=pdf_links,
                source="wiki",
            )
        ]
