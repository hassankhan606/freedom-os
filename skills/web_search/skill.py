"""
Web Search Skill
=================
Free web search via DuckDuckGo's Instant Answer API (no key required).
For deeper results, falls back to scraping DuckDuckGo HTML (lite) results
via BeautifulSoup -- still free, no API key.
"""

import re
import requests
from bs4 import BeautifulSoup

MANIFEST = {
    "name": "web_search",
    "description": "Search the web for a query (free, via DuckDuckGo).",
    "triggers": ["search for", "google", "look up", "search the web"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _extract_query(text: str) -> str:
    for prefix in ["search for", "search the web for", "google", "look up"]:
        if prefix in text:
            return text.split(prefix, 1)[1].strip().rstrip("?.!")
    return text.strip()


def handle(text: str, kernel) -> str:
    query = _extract_query(text)
    if not query:
        return "What would you like me to search for?"

    try:
        # Try instant answer API first
        resp = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            timeout=10,
        ).json()

        abstract = resp.get("AbstractText")
        if abstract:
            source = resp.get("AbstractSource", "")
            url = resp.get("AbstractURL", "")
            return f"{abstract}\n\n(Source: {source} - {url})"

        # Fall back to scraping DuckDuckGo HTML lite results
        html_resp = requests.get(
            "https://html.duckduckgo.com/html/",
            params={"q": query},
            headers={"User-Agent": "Mozilla/5.0 (AI-OS)"},
            timeout=10,
        )
        soup = BeautifulSoup(html_resp.text, "html.parser")
        results = []
        for r in soup.select(".result__title")[:5]:
            link = r.find("a")
            if link:
                title = link.get_text(strip=True)
                href = link.get("href", "")
                results.append(f"- {title}\n  {href}")

        if results:
            return f"Top results for '{query}':\n" + "\n".join(results)
        return f"No results found for '{query}'."
    except Exception as e:
        return f"Search failed: {e}"
