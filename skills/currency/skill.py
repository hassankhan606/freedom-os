"""
Currency Conversion Skill
==========================
Free currency conversion via exchangerate-api / open.er-api.com (no key
required for the open endpoint).
"""

import re
import requests

MANIFEST = {
    "name": "currency",
    "description": "Convert between currencies using live exchange rates (free).",
    "triggers": ["convert", "exchange rate", "currency"],
}


def match(text: str) -> bool:
    if "exchange rate" in text or "currency" in text:
        return True
    # "convert 100 usd to pkr"
    return bool(re.search(r"convert\s+[\d.,]+\s*[a-zA-Z]{3}\s+to\s+[a-zA-Z]{3}", text))


def handle(text: str, kernel) -> str:
    m = re.search(r"convert\s+([\d.,]+)\s*([a-zA-Z]{3})\s+to\s+([a-zA-Z]{3})", text, re.IGNORECASE)
    if not m:
        # "exchange rate usd to pkr"
        m2 = re.search(r"([a-zA-Z]{3})\s+to\s+([a-zA-Z]{3})", text, re.IGNORECASE)
        if not m2:
            return ("Usage: 'convert 100 usd to pkr' or "
                    "'exchange rate usd to eur'")
        amount = 1.0
        from_cur, to_cur = m2.group(1).upper(), m2.group(2).upper()
    else:
        amount = float(m.group(1).replace(",", ""))
        from_cur, to_cur = m.group(2).upper(), m.group(3).upper()

    try:
        resp = requests.get(f"https://open.er-api.com/v6/latest/{from_cur}", timeout=10).json()
        if resp.get("result") != "success":
            return f"Couldn't get exchange rate for {from_cur}."
        rate = resp["rates"].get(to_cur)
        if rate is None:
            return f"Unknown currency code: {to_cur}"
        converted = amount * rate
        return f"{amount:,.2f} {from_cur} = {converted:,.2f} {to_cur} (rate: {rate:.4f})"
    except Exception as e:
        return f"Currency conversion failed: {e}"
