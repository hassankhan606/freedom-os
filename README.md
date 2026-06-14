# 🤖 AI-OS v20.0

**A free, open, local-first AI Operating System built entirely in Python.**

AI-OS is not a kernel-level operating system — it's an intelligent
**operating layer** that sits on top of your existing OS (Linux, macOS,
Windows) and gives you a unified, conversational, automatable interface
to your computer, dozens of free public APIs, and an optional local LLM.

Everything in this project uses **free tools only** — no paid APIs, no
subscriptions, no hidden costs.

```
you> weather in Lahore
ai > Weather in Lahore, Pakistan:
       Partly cloudy, 34°C (feels like range 26°C - 38°C)
       Humidity: 41% | Wind: 12 km/h

you> remind me to drink water in 30 minutes
ai > Reminder set: 'drink water' at 2026-06-14 08:30:00

you> calculate sqrt(144) + 10
ai > sqrt(144) + 10 = 22.0

you> note that finish the chapter 3 draft
ai > Note saved (id 3): "finish the chapter 3 draft"
```

## Features

- **20 built-in skills** — weather, web search, Wikipedia, translation,
  currency conversion, system monitoring, file management, reminders,
  notes, calculator, jokes, quotes, news, dictionary, IP info, timers,
  code execution, text tools, unit conversion, and settings — all free.
- **Plugin architecture** — drop a new folder in `skills/` to add any
  capability.
- **Multiple interfaces** — CLI, Streamlit GUI dashboard, FastAPI HTTP
  server, and voice (speech-to-text/text-to-speech).
- **Free LLM routing** — uses local Ollama (recommended, unlimited,
  private) with optional Groq/Hugging Face free-tier fallbacks, and
  degrades gracefully with zero configuration.
- **Persistent memory** — SQLite-backed conversation history, notes,
  reminders, and user preferences; optional vector search via ChromaDB.
- **Multi-agent routing** — automatically switches between coding,
  research, planning, and writing personas for LLM queries.
- **Safe by design** — sandboxed file operations, AST-based safe
  calculator (no `eval`), subprocess-isolated code execution.

## Quick Start

```bash
git clone https://github.com/hassankhan606/ai-os.git
cd ai-os
pip install -r requirements.txt

# Start the interactive terminal
python main.py cli
```

### Optional: Free Local LLM (recommended)

For full conversational ability (beyond the built-in skills), install
[Ollama](https://ollama.ai) (free, local, unlimited):

```bash
ollama pull llama3
ollama serve
```

AI-OS will automatically detect and use it.

### Other Interfaces

```bash
python main.py gui     # Streamlit dashboard at http://localhost:8501
python main.py api     # REST API at http://localhost:8000
python main.py voice   # voice interface (requires SpeechRecognition + pyttsx3)
```

## Project Structure

```
ai-os/
├── core/              # kernel, memory, plugin loader, scheduler, agents
├── skills/            # 20 self-contained skill plugins (free APIs/libs)
├── llm/               # LLM router (Ollama/Groq/HF/offline)
├── interfaces/        # CLI, GUI (Streamlit), API (FastAPI), voice
├── config/            # settings.yaml, example env
├── data/              # SQLite memory, logs (gitignored)
├── tests/             # pytest test suite
├── docs/              # architecture & skills documentation
└── main.py            # single entrypoint launcher
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for design details and
[`docs/SKILLS.md`](docs/SKILLS.md) for the full skill list with the free
service powering each one.

## Adding Skills

See [`CONTRIBUTING.md`](CONTRIBUTING.md) — a new skill is just a folder
with a `skill.py` exposing `match()` and `handle()`.

## License

MIT — see [`LICENSE`](LICENSE).
