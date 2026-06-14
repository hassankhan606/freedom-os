# AI-OS Architecture

## Overview

AI-OS is a **local-first, plugin-based AI agent layer** written in pure
Python. It is not a kernel-level operating system (that would require C/
assembly and years of OS-development work); instead it's an "operating
layer" that sits on top of your existing OS and gives you a unified,
conversational, automatable interface to your computer, free APIs, and
(optionally) a local or free-tier LLM.

```
┌─────────────────────────────────────────────────────────┐
│                      Interfaces                          │
│   CLI   |   GUI (Streamlit)   |   API (FastAPI)  | Voice │
└───────────────────────┬───────────────────────────────────┘
                         │
                  core/kernel.py
                         │
        ┌────────────────┼────────────────────┐
        │                │                     │
  plugin_loader     agent_manager          scheduler
  (skills/*)        (persona routing)    (reminders, jobs)
        │                │                     │
        └────────────────┴──────────┬──────────┘
                                     │
                              llm/router.py
                       (Ollama / Groq / HF / offline)
                                     │
                              core/memory.py
                       (SQLite + optional ChromaDB)
```

## Core Components

### `core/kernel.py`
The central orchestrator. Every interface calls `kernel.process(text)`.
The pipeline:
1. Save user message to memory
2. Try to match a **skill** (deterministic, free, fast)
3. If no skill matches, fall back to the **LLM router** for general chat
4. Save the response to memory

### `core/plugin_loader.py`
Scans `skills/*/skill.py`, validates each module exposes `match()` and
`handle()`, and registers it. Skills are tried in alphabetical order;
first match wins.

### `core/memory.py`
SQLite-backed persistent storage for:
- Conversation history (per session)
- Key-value "facts" (user preferences like name, default city)
- Notes
- Reminders

If `chromadb` is installed, also provides semantic search over past
conversations (optional, degrades gracefully if absent).

### `core/agent_manager.py`
Simple persona router: detects whether a query is about coding,
research, planning, or writing, and selects an appropriate system
prompt for the LLM.

### `core/scheduler.py`
Background thread (stdlib `threading`) that checks for due reminders
every N seconds and can run arbitrary periodic tasks.

### `llm/router.py`
Tries LLM backends in order, all free:
1. **Ollama** (local, unlimited, private) — recommended
2. **Groq** free tier (if API key set)
3. **Hugging Face** Inference API free tier (if token set)
4. Offline fallback with setup instructions

## Skills System

Every skill is a self-contained Python module in `skills/<name>/skill.py`
with:
- `MANIFEST` dict (name, description, trigger keywords)
- `match(text) -> bool`
- `handle(text, kernel) -> str | None`

This makes AI-OS infinitely extensible — anyone can drop in a new folder
to add a new capability, using any free API or pure Python.

See `docs/SKILLS.md` for the full list of built-in skills.

## Design Principles

1. **Zero cost** — every default path uses free APIs, free libraries, or
   local computation. Paid services are never required.
2. **Graceful degradation** — every skill catches exceptions and returns
   a helpful message; the system never crashes from a missing API key
   or offline network.
3. **Local-first privacy** — conversation history, notes, and reminders
   are stored locally in SQLite. The recommended LLM (Ollama) runs
   entirely on your machine.
4. **Pluggable** — skills, interfaces, and LLM backends are all
   swappable without touching the core.
