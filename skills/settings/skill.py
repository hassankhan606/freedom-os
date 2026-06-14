"""
Settings Skill
===============
Lets the user set persistent preferences (e.g. default city for weather)
stored in Memory's key-value facts table.
"""

import re

MANIFEST = {
    "name": "settings",
    "description": "Set personal preferences like default city (local, free).",
    "triggers": ["set default city", "my name is", "set my name", "what is my name"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    if "what is my name" in text:
        name = kernel.memory.get_fact("user_name")
        return f"Your name is {name}." if name else "I don't know your name yet. Say 'my name is ...'."

    m = re.search(r"(?:my name is|set my name(?: to)?)\s+(.+)", text, re.IGNORECASE)
    if m:
        name = m.group(1).strip().rstrip("?.!")
        kernel.memory.set_fact("user_name", name)
        return f"Got it, I'll call you {name}."

    m = re.search(r"set default city(?: to)?\s+(.+)", text, re.IGNORECASE)
    if m:
        city = m.group(1).strip().rstrip("?.!")
        kernel.memory.set_fact("default_city", city)
        return f"Default city set to {city}."

    return None
