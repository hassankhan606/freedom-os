"""
File Manager Skill
==================
Local file system operations using Python's standard library
(os, pathlib, shutil). All operations are sandboxed to a configurable
workspace directory for safety -- by default `~/AI-OS-Workspace`.
"""

import os
import re
import shutil
from pathlib import Path

MANIFEST = {
    "name": "file_manager",
    "description": "List, create, read, move, delete files in your AI-OS workspace (local, free).",
    "triggers": ["list files", "show files", "create file", "create folder",
                  "make folder", "delete file", "read file", "move file"],
}

WORKSPACE = Path.home() / "AI-OS-Workspace"
WORKSPACE.mkdir(exist_ok=True)


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _safe_path(name: str) -> Path:
    """Prevent path traversal -- restrict everything to WORKSPACE."""
    p = (WORKSPACE / name).resolve()
    if not str(p).startswith(str(WORKSPACE.resolve())):
        raise ValueError("Access outside workspace is not allowed.")
    return p


def handle(text: str, kernel) -> str:
    try:
        if "list files" in text or "show files" in text:
            return _list_files()

        if "create folder" in text or "make folder" in text:
            m = re.search(r"(?:create folder|make folder)\s+(.+)", text)
            if not m:
                return "Usage: 'create folder <name>'"
            path = _safe_path(m.group(1).strip())
            path.mkdir(parents=True, exist_ok=True)
            return f"Folder created: {path.relative_to(WORKSPACE)}"

        if "create file" in text:
            m = re.search(r"create file\s+(\S+)(?:\s+with content\s+(.+))?", text)
            if not m:
                return "Usage: 'create file <name> [with content <text>]'"
            path = _safe_path(m.group(1).strip())
            content = m.group(2) or ""
            path.write_text(content)
            return f"File created: {path.relative_to(WORKSPACE)}"

        if "read file" in text:
            m = re.search(r"read file\s+(\S+)", text)
            if not m:
                return "Usage: 'read file <name>'"
            path = _safe_path(m.group(1).strip())
            if not path.exists():
                return f"File not found: {m.group(1)}"
            content = path.read_text()[:2000]
            return f"Contents of {path.name}:\n{content}"

        if "delete file" in text:
            m = re.search(r"delete file\s+(\S+)", text)
            if not m:
                return "Usage: 'delete file <name>'"
            path = _safe_path(m.group(1).strip())
            if path.is_dir():
                shutil.rmtree(path)
            elif path.exists():
                path.unlink()
            else:
                return f"Not found: {m.group(1)}"
            return f"Deleted: {m.group(1)}"

        if "move file" in text:
            m = re.search(r"move file\s+(\S+)\s+to\s+(\S+)", text)
            if not m:
                return "Usage: 'move file <source> to <destination>'"
            src = _safe_path(m.group(1).strip())
            dst = _safe_path(m.group(2).strip())
            shutil.move(str(src), str(dst))
            return f"Moved {m.group(1)} -> {m.group(2)}"

    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"File operation failed: {e}"

    return None


def _list_files():
    items = sorted(WORKSPACE.iterdir())
    if not items:
        return f"Workspace ({WORKSPACE}) is empty."
    lines = []
    for item in items:
        kind = "DIR " if item.is_dir() else "FILE"
        size = f"{item.stat().st_size}B" if item.is_file() else ""
        lines.append(f"  [{kind}] {item.name} {size}")
    return f"Workspace ({WORKSPACE}):\n" + "\n".join(lines)
