# Contributing to AI-OS

Thanks for your interest in improving AI-OS! This project is built entirely
on free and open tools, and contributions of new **skills** are the easiest
way to extend it.

## Adding a New Skill

1. Create a new folder under `skills/your_skill_name/`
2. Add `skill.py` with:
   ```python
   MANIFEST = {
       "name": "your_skill_name",
       "description": "What this skill does",
       "triggers": ["keyword1", "keyword2"],
   }

   def match(text: str) -> bool:
       return any(t in text for t in MANIFEST["triggers"])

   def handle(text: str, kernel) -> str:
       return "Your response"
   ```
3. Use only **free** APIs/services (no API key required, or generous free
   tiers). Document any free API key requirements clearly.
4. Test it: `python interfaces/cli.py` and try your trigger phrases.
5. Add a short entry to `docs/SKILLS.md`.

## Code Style

- Standard library first; only add dependencies if they're free,
  well-maintained, and necessary.
- Every skill must degrade gracefully (no crashes if an API is down --
  return a helpful error message instead).
- Keep skills self-contained -- no skill should depend on another skill.

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/
```

## Pull Requests

- One skill/feature per PR where possible
- Describe what free service/library is used and why
- Include example trigger phrases in the PR description
