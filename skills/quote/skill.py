"""
Quote Skill
===========
Free inspirational quotes via quotable.io / zenquotes.io (no API key).
"""

import requests

MANIFEST = {
    "name": "quote",
    "description": "Get an inspirational quote (free, no API key).",
    "triggers": ["give me a quote", "inspire me", "motivational quote", "quote of the day"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    try:
        resp = requests.get("https://zenquotes.io/api/random", timeout=10).json()
        if resp:
            q = resp[0]
            return f'"{q["q"]}" - {q["a"]}'
    except Exception:
        pass

    try:
        resp = requests.get("https://api.quotable.io/random", timeout=10).json()
        return f'"{resp["content"]}" - {resp["author"]}'
    except Exception as e:
        return f"Couldn't fetch a quote right now: {e}"
