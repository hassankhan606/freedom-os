#!/usr/bin/env python3
"""
AI-OS Launcher
==============
Single entrypoint to start AI-OS in different modes.

Usage:
    python main.py cli              # interactive terminal (default)
    python main.py api               # FastAPI server on :8000
    python main.py gui                # Streamlit dashboard
    python main.py voice              # voice interface
"""

import sys
import subprocess
import os

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "cli"

    if mode == "cli":
        from interfaces.cli import main as cli_main
        cli_main()

    elif mode == "api":
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "interfaces.api_server:app",
            "--host", "0.0.0.0", "--port", "8000",
        ], cwd=ROOT)

    elif mode == "gui":
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            os.path.join(ROOT, "interfaces", "gui", "dashboard.py"),
        ], cwd=ROOT)

    elif mode == "voice":
        from interfaces.voice import main as voice_main
        voice_main()

    else:
        print(f"Unknown mode: {mode}")
        print("Usage: python main.py [cli|api|gui|voice]")
        sys.exit(1)


if __name__ == "__main__":
    main()
