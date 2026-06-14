"""
Timer Skill
===========
Simple countdown timers using Python's threading + time (standard
library only). Runs a background thread that prints/notifies when the
timer completes.
"""

import re
import threading
import time

MANIFEST = {
    "name": "timer",
    "description": "Set a countdown timer (local, free, standard library only).",
    "triggers": ["set a timer", "start a timer", "timer for"],
}

UNIT_SECONDS = {
    "second": 1, "seconds": 1, "sec": 1,
    "minute": 60, "minutes": 60, "min": 60,
    "hour": 3600, "hours": 3600, "hr": 3600,
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _run_timer(seconds, label):
    time.sleep(seconds)
    print(f"\n⏰ Timer done: {label}\n")


def handle(text: str, kernel) -> str:
    m = re.search(
        r"(?:set a timer|start a timer|timer for)\s*(?:for)?\s*(\d+)\s*(second|seconds|sec|minute|minutes|min|hour|hours|hr)",
        text, re.IGNORECASE,
    )
    if not m:
        return "Usage: 'set a timer for 10 minutes'"

    amount = int(m.group(1))
    unit = m.group(2).lower()
    seconds = amount * UNIT_SECONDS.get(unit, 60)
    label = f"{amount} {unit}"

    t = threading.Thread(target=_run_timer, args=(seconds, label), daemon=True)
    t.start()
    return f"Timer started for {label}. I'll let you know when it's done."
