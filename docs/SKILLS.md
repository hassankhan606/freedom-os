# Built-in Skills (v20.0)

All skills below are 100% free — no paid APIs, no API keys required
unless noted as optional.

| Skill | Trigger Examples | Free Service / Library Used |
|---|---|---|
| **weather** | "weather in Lahore" | Open-Meteo API (no key) |
| **wikipedia_search** | "who is Albert Einstein", "wiki Python" | Wikipedia REST API |
| **web_search** | "search for best laptops 2026" | DuckDuckGo Instant Answer + HTML |
| **translation** | "translate hello to french" | MyMemory Translation API |
| **currency** | "convert 100 usd to pkr" | open.er-api.com |
| **system_monitor** | "system status", "cpu usage", "battery" | `psutil` (local) |
| **file_manager** | "list files", "create file notes.txt" | Python `pathlib`/`shutil` (local, sandboxed) |
| **task_scheduler** | "remind me to call mom in 30 minutes" | stdlib `threading`/SQLite |
| **notes** | "note that buy groceries", "list notes" | SQLite (local) |
| **calculator** | "calculate 5 * (3 + 2)" | Python `ast` (safe eval, local) |
| **joke** | "tell me a joke" | official-joke-api / JokeAPI |
| **quote** | "give me a quote" | zenquotes.io / quotable.io |
| **news** | "latest tech news" | BBC RSS feeds |
| **dictionary** | "define ubiquitous" | dictionaryapi.dev |
| **ip_info** | "what is my ip" | ipapi.co |
| **timer** | "set a timer for 10 minutes" | stdlib `threading` (local) |
| **code_helper** | "run this python: \`\`\`print(2+2)\`\`\`" | `subprocess` sandbox (local) |
| **text_tools** | "word count: hello world" | stdlib `re` (local) |
| **unit_converter** | "convert 5 km to miles", "25 celsius to fahrenheit" | local math |
| **settings** | "set default city Lahore", "my name is Ali" | SQLite facts (local) |

## Adding More Skills

See `CONTRIBUTING.md`. Some ideas for v21+:
- Stock prices (Yahoo Finance unofficial free endpoints)
- GitHub repo info (GitHub REST API, free for public data)
- Email reading/sending (Gmail API free tier)
- Calendar integration (Google Calendar free tier)
- Local image generation (Stable Diffusion via free Hugging Face Spaces)
- PDF/document Q&A (local embeddings + ChromaDB)
- Smart home control (free Home Assistant local API)
