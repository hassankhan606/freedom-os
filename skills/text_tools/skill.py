"""
Text Tools Skill
================
Common text utilities: word/char count, case conversion, reversing,
summarizing length stats. Standard library only.
"""

import re

MANIFEST = {
    "name": "text_tools",
    "description": "Word count, case conversion, text reversal, etc (local, free).",
    "triggers": ["word count", "character count", "uppercase", "lowercase",
                  "reverse this", "capitalize", "count words"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    if "word count" in text or "count words" in text:
        m = re.search(r"(?:word count|count words)(?: of| in)?\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        if not target:
            return "Provide text: 'word count: <your text>'"
        words = len(target.split())
        chars = len(target)
        return f"Words: {words}, Characters: {chars}"

    if "character count" in text:
        m = re.search(r"character count(?: of| in)?\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        return f"Characters: {len(target)}"

    if "uppercase" in text:
        m = re.search(r"uppercase\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        return target.upper() if target else "Provide text: 'uppercase: <text>'"

    if "lowercase" in text:
        m = re.search(r"lowercase\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        return target.lower() if target else "Provide text: 'lowercase: <text>'"

    if "capitalize" in text:
        m = re.search(r"capitalize\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        return target.title() if target else "Provide text: 'capitalize: <text>'"

    if "reverse this" in text:
        m = re.search(r"reverse this\s*:?\s*(.+)", text)
        target = m.group(1).strip() if m else ""
        return target[::-1] if target else "Provide text: 'reverse this: <text>'"

    return None
