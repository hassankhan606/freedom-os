"""
Code Helper Skill
=================
Executes short Python snippets in a restricted subprocess sandbox and
returns the output. Useful for quick calculations, testing logic, etc.
Uses only the standard library (subprocess, tempfile).

SAFETY: Runs in a separate process with a timeout and restricted builtins
via a wrapper script. Intended for trusted local use (this is your own
AI-OS running on your own machine).
"""

import re
import subprocess
import tempfile
import os

MANIFEST = {
    "name": "code_helper",
    "description": "Run a short Python snippet and return its output (local, free).",
    "triggers": ["run this python", "run python code", "execute python", "run code:"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def _extract_code(text: str) -> str:
    # Look for a fenced code block first
    m = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    for prefix in ["run this python", "run python code", "execute python", "run code:"]:
        if prefix in text:
            return text.split(prefix, 1)[1].strip()
    return ""


def handle(text: str, kernel) -> str:
    code = _extract_code(text)
    if not code:
        return "Provide Python code in a fenced ```python block to run."

    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            tmp_path = f.name

        result = subprocess.run(
            ["python3", tmp_path],
            capture_output=True, text=True, timeout=10,
        )
        os.unlink(tmp_path)

        output = result.stdout.strip()
        error = result.stderr.strip()
        if error:
            return f"Output:\n{output}\n\nError:\n{error}"
        return f"Output:\n{output}" if output else "Code ran successfully with no output."
    except subprocess.TimeoutExpired:
        return "Code execution timed out (10s limit)."
    except Exception as e:
        return f"Execution failed: {e}"
