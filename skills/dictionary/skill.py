"""
Dictionary Skill
================
Free dictionary lookups via dictionaryapi.dev (no API key required).
"""

import re
import requests

MANIFEST = {
    "name": "dictionary",
    "description": "Define a word, get synonyms/examples (free, no API key).",
    "triggers": ["define", "meaning of", "definition of", "what does", "synonym for"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _extract_word(text: str) -> str:
    patterns = [
        r"define\s+(\w+)",
        r"meaning of\s+(\w+)",
        r"definition of\s+(\w+)",
        r"what does\s+(\w+)\s+mean",
        r"synonym for\s+(\w+)",
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def handle(text: str, kernel) -> str:
    word = _extract_word(text)
    if not word:
        return "Which word would you like to look up?"

    try:
        resp = requests.get(
            f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=10
        )
        if resp.status_code != 200:
            return f"No definition found for '{word}'."

        data = resp.json()[0]
        meanings = data.get("meanings", [])
        lines = [f"**{word}**"]
        for meaning in meanings[:3]:
            pos = meaning.get("partOfSpeech", "")
            for d in meaning.get("definitions", [])[:1]:
                definition = d.get("definition", "")
                lines.append(f"  ({pos}) {definition}")
                example = d.get("example")
                if example:
                    lines.append(f"    e.g. \"{example}\"")
            synonyms = meaning.get("synonyms", [])
            if synonyms:
                lines.append(f"  Synonyms: {', '.join(synonyms[:5])}")
        return "\n".join(lines)
    except Exception as e:
        return f"Dictionary lookup failed: {e}"
