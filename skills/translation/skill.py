"""
Translation Skill
==================
Free translation via MyMemory API (no key required, generous free quota)
with LibreTranslate as a secondary free option if a public instance is
reachable.
"""

import re
import requests

MANIFEST = {
    "name": "translation",
    "description": "Translate text between languages (free, no API key).",
    "triggers": ["translate"],
}

LANG_CODES = {
    "english": "en", "spanish": "es", "french": "fr", "german": "de",
    "urdu": "ur", "arabic": "ar", "chinese": "zh", "japanese": "ja",
    "korean": "ko", "russian": "ru", "italian": "it", "portuguese": "pt",
    "hindi": "hi", "turkish": "tr", "bengali": "bn", "punjabi": "pa",
}


def match(text: str) -> bool:
    return "translate" in text


def _parse(text: str):
    # "translate <text> to <language>" or "translate <text> into <language>"
    m = re.search(r"translate\s+(.+?)\s+(?:to|into)\s+([a-zA-Z]+)", text, re.IGNORECASE)
    if m:
        return m.group(1).strip(), m.group(2).strip().lower()
    return None, None


def handle(text: str, kernel) -> str:
    phrase, target_lang = _parse(text)
    if not phrase or not target_lang:
        return ("Usage: 'translate <text> to <language>', "
                "e.g. 'translate hello world to french'")

    target_code = LANG_CODES.get(target_lang, target_lang[:2])

    try:
        resp = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": phrase, "langpair": f"en|{target_code}"},
            timeout=10,
        ).json()
        translated = resp.get("responseData", {}).get("translatedText")
        if translated:
            return f"Translation ({target_lang}): {translated}"
        return "Translation failed (no response)."
    except Exception as e:
        return f"Translation failed: {e}"
