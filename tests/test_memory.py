import sys
import os
import tempfile
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.memory import Memory


def make_memory():
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    return Memory(db_path=tmp.name, enable_vector=False)


def test_messages():
    mem = make_memory()
    mem.add_message("s1", "user", "hello")
    mem.add_message("s1", "assistant", "hi there")
    recent = mem.get_recent("s1")
    assert len(recent) == 2
    assert recent[0]["role"] == "user"
    mem.close()


def test_facts():
    mem = make_memory()
    mem.set_fact("default_city", "Lahore")
    assert mem.get_fact("default_city") == "Lahore"
    assert mem.get_fact("nonexistent", "fallback") == "fallback"
    mem.close()


def test_notes():
    mem = make_memory()
    note_id = mem.add_note("buy milk")
    notes = mem.list_notes()
    assert any(n[0] == note_id and n[2] == "buy milk" for n in notes)
    mem.delete_note(note_id)
    notes = mem.list_notes()
    assert not any(n[0] == note_id for n in notes)
    mem.close()


def test_reminders():
    import time
    mem = make_memory()
    mem.add_reminder("call mom", time.time() - 1)  # already due
    due = mem.due_reminders()
    assert len(due) == 1
    assert due[0][1] == "call mom"
    mem.close()
