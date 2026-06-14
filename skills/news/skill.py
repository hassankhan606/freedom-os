"""
News Skill
==========
Free news headlines via public RSS feeds (BBC, Reuters, etc.) parsed with
Python's standard library `xml.etree.ElementTree` and `requests`.
No API key needed.
"""

import requests
import xml.etree.ElementTree as ET

MANIFEST = {
    "name": "news",
    "description": "Get the latest news headlines (free, via RSS).",
    "triggers": ["news", "headlines", "what's happening", "latest news"],
}

FEEDS = {
    "world": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "tech": "http://feeds.bbci.co.uk/news/technology/rss.xml",
    "business": "http://feeds.bbci.co.uk/news/business/rss.xml",
    "science": "http://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
    "sports": "http://feeds.bbci.co.uk/sport/rss.xml",
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    feed_url = FEEDS["world"]
    for category, url in FEEDS.items():
        if category in text:
            feed_url = url
            break

    try:
        resp = requests.get(feed_url, timeout=10, headers={"User-Agent": "AI-OS/1.0"})
        root = ET.fromstring(resp.content)
        items = root.findall(".//item")[:5]
        if not items:
            return "No news items found."
        lines = []
        for item in items:
            title = item.findtext("title", "")
            lines.append(f"- {title}")
        return "Latest headlines:\n" + "\n".join(lines)
    except Exception as e:
        return f"Couldn't fetch news: {e}"
