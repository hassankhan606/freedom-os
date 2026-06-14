"""
CLI Interface
=============
Interactive command-line interface for AI-OS.

Usage:
    python interfaces/cli.py
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.kernel import Kernel

BANNER = r"""
╔══════════════════════════════════════════════╗
║                AI-OS  v20.0                   ║
║   Free, Open, Local-First AI Operating Layer  ║
╚══════════════════════════════════════════════╝
Type 'help' for available skills, 'exit' to quit.
"""


def main():
    kernel = Kernel()
    print(BANNER)

    session_id = "cli-session"
    while True:
        try:
            user_input = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nShutting down...")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "bye"):
            print("Goodbye!")
            break

        if user_input.lower() == "help":
            print("\nAvailable skills:")
            for s in kernel.plugins.list_skills():
                print(f"  - {s['name']}: {s['description']}")
            print()
            continue

        response = kernel.process(user_input, session_id=session_id)
        print(f"ai > {response}\n")

    kernel.shutdown()


if __name__ == "__main__":
    main()
