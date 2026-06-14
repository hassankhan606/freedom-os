"""
Task Scheduler / Reminder Skill
================================
Set, list, and manage reminders. Backed by Memory's SQLite reminders
table; the Scheduler background thread checks for due reminders.
Uses only the standard library (re, time, datetime).
"""

import re
import time
from datetime import datetime, timedelta

MANIFEST = {
    "name": "task_scheduler",
    "description": "Set reminders and view your reminder list (local, free).",
    "triggers": ["remind me", "set a reminder", "list reminders", "show reminders", "my reminders"],
}

UNIT_SECONDS = {
    "second": 1, "seconds": 1, "sec": 1,
    "minute": 60, "minutes": 60, "min": 60,
    "hour": 3600, "hours": 3600, "hr": 3600,
    "day": 86400, "days": 86400,
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    if "list reminders" in text or "show reminders" in text or "my reminders" in text:
        return _list_reminders(kernel)

    # "remind me to <task> in <N> <unit>"
    m = re.search(
        r"remind me (?:to\s+)?(.+?)\s+in\s+(\d+)\s*(second|seconds|sec|minute|minutes|min|hour|hours|hr|day|days)",
        text, re.IGNORECASE,
    )
    if m:
        message = m.group(1).strip()
        amount = int(m.group(2))
        unit = m.group(3).lower()
        seconds = amount * UNIT_SECONDS.get(unit, 60)
        due_at = time.time() + seconds
        kernel.memory.add_reminder(message, due_at)
        due_str = (datetime.now() + timedelta(seconds=seconds)).strftime("%Y-%m-%d %H:%M:%S")
        return f"Reminder set: '{message}' at {due_str}"

    return ("Usage: 'remind me to <task> in <N> minutes/hours/days' "
            "or 'list reminders'")


def _list_reminders(kernel):
    reminders = kernel.memory.list_reminders()
    if not reminders:
        return "You have no reminders."
    lines = []
    for rid, message, due_at, done in reminders:
        status = "✅ done" if done else "⏳ pending"
        due_str = datetime.fromtimestamp(due_at).strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"  [{rid}] {message} - {due_str} ({status})")
    return "Your reminders:\n" + "\n".join(lines)
