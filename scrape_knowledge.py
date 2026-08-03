"""
Website Knowledge Base Scraper.
Scrapes support pages, FAQs, warranty guidelines, and troubleshooting manuals
directly from the brand website (e.g. ambraneindia.com) and saves structured text
documents for fast zero-embedding keyword retrieval.
"""

import os
import json
import re
import asyncio
import httpx
import structlog
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional

logger = structlog.get_logger(__name__)

DEFAULT_URLS = [
    "https://ambraneindia.com/pages/warranty-policy",
    "https://ambraneindia.com/pages/return-refund-policy",
    "https://ambraneindia.com/pages/contact-us",
    "https://ambraneindia.com/pages/faq",
    "https://ambraneindia.com/collections/power-banks",
    "https://ambraneindia.com/collections/audio"
]

OUTPUT_FILE = os.path.join("knowledge_base", "scraped_documents.json")


def clean_text(text: str) -> str:
    """Strip unnecessary whitespace and clean HTML residue."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_keywords(title: str, content: str) -> List[str]:
    """Extract key terms for fast non-embedding index matching."""
    text = f"{title} {content}".lower()
    words = re.findall(r"\b[a-z]{3,}\b", text)
    # Stopwords filter
    stopwords = {"and", "the", "for", "with", "that", "this", "from", "you", "your", "have", "are", "can", "will", "our"}
    keywords = list(set([w for w in words if w not in stopwords]))
    return keywords[:15]


async def scrape_page(client: httpx.AsyncClient, url: str) -> Optional[Dict[str, Any]]:
    logger.info("scraping_url", url=url)
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        resp = await client.get(url, headers=headers, timeout=10.0, follow_redirects=True)
        if resp.status_code != 200:
            logger.warning("scrape_failed_status", url=url, status=resp.status_code)
            return None

        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove scripts, styles, header, footer nav
        for elem in soup(["script", "style", "header", "footer", "nav"]):
            elem.extract()

        # Extract title
        title_elem = soup.find("h1") or soup.find("title")
        title = clean_text(title_elem.get_text()) if title_elem else "Brand Policy Document"

        # Extract main text
        main_content = soup.find("main") or soup.find("div", class_=re.compile(r"content|page|policy|faq", re.I)) or soup.body
        raw_text = main_content.get_text(separator=" ") if main_content else ""
        content = clean_text(raw_text)

        if len(content) < 50:
            return None

        # Truncate to reasonable chunk size for LLM context (e.g. 1500 chars)
        content_chunk = content[:1500]

        category = "brand_policy"
        url_lower = url.lower()
        if "warranty" in url_lower:
            category = "warranty_policy"
        elif "return" in url_lower or "refund" in url_lower:
            category = "return_replacement"
        elif "faq" in url_lower:
            category = "faq"

        return {
            "category": category,
            "url": url,
            "title": title,
            "keywords": extract_keywords(title, content_chunk),
            "content": content_chunk
        }

    except Exception as e:
        logger.error("scrape_error", url=url, error=str(e))
        return None


async def run_scraper(urls: List[str] = None):
    target_urls = urls or DEFAULT_URLS
    print(f"[+] Scraping Website Knowledge Base from {len(target_urls)} URLs...")

    scraped_docs = []
    async with httpx.AsyncClient() as client:
        tasks = [scrape_page(client, url) for url in target_urls]
        results = await asyncio.gather(*tasks)

        for res in results:
            if res:
                scraped_docs.append(res)

    os.makedirs("knowledge_base", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(scraped_docs, f, indent=2)

    print(f"[+] Scraping Complete! {len(scraped_docs)} documents saved to '{OUTPUT_FILE}'.")
    return scraped_docs


if __name__ == "__main__":
    asyncio.run(run_scraper())
