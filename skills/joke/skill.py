"""
Joke Skill
==========
Free jokes via official-joke-api / JokeAPI (no key required).
"""

import requests

MANIFEST = {
    "name": "joke",
    "description": "Tell a random joke (free, no API key).",
    "triggers": ["tell me a joke", "make me laugh", "joke please", "say a joke"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"]) or "joke" in text


def handle(text: str, kernel) -> str:
    try:
        resp = requests.get("https://official-joke-api.appspot.com/random_joke", timeout=10).json()
        setup = resp.get("setup")
        punchline = resp.get("punchline")
        if setup and punchline:
            return f"{setup}\n... {punchline}"
    except Exception:
        pass

    # fallback: JokeAPI
    try:
        resp = requests.get(
            "https://v2.jokeapi.dev/joke/Any?safe-mode", timeout=10
        ).json()
        if resp.get("type") == "single":
            return resp.get("joke", "Couldn't fetch a joke right now.")
        return f"{resp.get('setup')}\n... {resp.get('delivery')}"
    except Exception as e:
        return f"Couldn't fetch a joke right now: {e}"
