"""
IP / Network Info Skill
========================
Free public IP and geolocation lookup via ipapi.co (no key required for
limited free use).
"""

import requests

MANIFEST = {
    "name": "ip_info",
    "description": "Get your public IP address and approximate location (free).",
    "triggers": ["my ip", "ip address", "what is my ip", "my location", "where am i"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    try:
        resp = requests.get("https://ipapi.co/json/", timeout=10).json()
        ip = resp.get("ip", "unknown")
        city = resp.get("city", "")
        region = resp.get("region", "")
        country = resp.get("country_name", "")
        org = resp.get("org", "")
        return (
            f"Public IP: {ip}\n"
            f"Location: {city}, {region}, {country}\n"
            f"ISP: {org}"
        )
    except Exception as e:
        return f"Couldn't fetch IP info: {e}"
