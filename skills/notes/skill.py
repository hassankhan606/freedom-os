"""
Notes Skill
===========
Take, list, and delete notes -- backed by the SQLite Memory store.
No external dependencies.
"""

import re

MANIFEST = {
    "name": "notes",
    "description": "Save, list, and delete personal notes (local, free).",
    "triggers": ["note that", "take a note", "save note", "list notes",
                  "show notes", "delete note", "my notes"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    if "list notes" in text or "show notes" in text or "my notes" in text:
        return _list_notes(kernel)

    if "delete note" in text:
        m = re.search(r"delete note\s+(\d+)", text)
        if not m:
            return "Usage: 'delete note <id>' (use 'list notes' to see IDs)"
        kernel.memory.delete_note(int(m.group(1)))
        return f"Note {m.group(1)} deleted."

    for prefix in ["note that", "take a note", "save note"]:
        if prefix in text:
            content = text.split(prefix, 1)[1].strip(": ").strip()
            if not content:
                return "What would you like to note down?"
            note_id = kernel.memory.add_note(content)
            return f"Note saved (id {note_id}): \"{content}\""

    return None


def _list_notes(kernel):
    notes = kernel.memory.list_notes()
    if not notes:
        return "You have no saved notes."
    lines = []
    for note_id, title, content, created_at in notes:
        lines.append(f"  [{note_id}] {content}")
    return "Your notes:\n" + "\n".join(lines)
