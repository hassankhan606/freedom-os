"""
Wikipedia Skill
===============
Free Wikipedia REST API summary lookups -- no API key needed.
"""

import re
import requests

MANIFEST = {
    "name": "wikipedia_search",
    "description": "Get a quick summary of a topic from Wikipedia (free).",
    "triggers": ["wikipedia", "wiki ", "who is", "what is", "tell me about"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _extract_topic(text: str) -> str:
    patterns = [
        r"wikipedia(?: page)? (?:for|on|about)?\s*(.+)",
        r"wiki\s+(.+)",
        r"who is\s+(.+)",
        r"what is\s+(.+)",
        r"tell me about\s+(.+)",
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return m.group(1).strip().rstrip("?.!")
    return text.strip()


def handle(text: str, kernel) -> str:
    topic = _extract_topic(text)
    if not topic:
        return "What topic would you like to know about?"

    try:
        resp = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(topic)}",
            timeout=10,
            headers={"User-Agent": "AI-OS/1.0"},
        )
        if resp.status_code == 404:
            # fall back to search to suggest closest match
            search = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "query", "list": "search", "srsearch": topic, "format": "json"},
                timeout=10,
            ).json()
            results = search.get("query", {}).get("search", [])
            if results:
                return (
                    f"No exact page for '{topic}'. Did you mean: "
                    f"{', '.join(r['title'] for r in results[:5])}?"
                )
            return f"No Wikipedia page found for '{topic}'."

        data = resp.json()
        extract = data.get("extract", "No summary available.")
        title = data.get("title", topic)
        url = data.get("content_urls", {}).get("desktop", {}).get("page", "")
        result = f"**{title}**\n{extract}"
        if url:
            result += f"\n\nSource: {url}"
        return result
    except Exception as e:
        return f"Couldn't fetch Wikipedia data: {e}"
