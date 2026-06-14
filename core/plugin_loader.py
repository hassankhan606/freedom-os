"""
Plugin Loader
=============
Dynamically discovers and loads all skills from the /skills directory.

Each skill is a Python package with a `skill.py` file that defines:
    MANIFEST = {
        "name": "weather",
        "description": "...",
        "triggers": ["weather", "temperature", "forecast"],
    }

    def match(text: str) -> bool:
        # return True if this skill should handle `text`

    def handle(text: str, kernel) -> str:
        # process and return response string

This loader scans each subdirectory of /skills, imports skill.py,
validates the interface, and registers it. At runtime, `handle()` is
called on every loaded skill in order until one returns a non-None
response (skills should return None if `match()` is False, or simply
implement `match` and only `handle` runs when matched).
"""

import importlib.util
import logging
from pathlib import Path

logger = logging.getLogger("PluginLoader")


class PluginLoader:
    def __init__(self, skills_dir: Path):
        self.skills_dir = Path(skills_dir)
        self.skills = []  # list of dicts: {name, module, manifest}

    def load_all(self):
        if not self.skills_dir.exists():
            logger.warning(f"Skills directory not found: {self.skills_dir}")
            return

        for entry in sorted(self.skills_dir.iterdir()):
            if not entry.is_dir() or entry.name.startswith("_"):
                continue
            skill_file = entry / "skill.py"
            if not skill_file.exists():
                continue
            try:
                self._load_skill(entry.name, skill_file)
            except Exception as e:
                logger.error(f"Failed to load skill '{entry.name}': {e}")

    def _load_skill(self, name: str, path: Path):
        spec = importlib.util.spec_from_file_location(f"skills.{name}.skill", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        if not hasattr(module, "match") or not hasattr(module, "handle"):
            logger.warning(f"Skill '{name}' missing match()/handle(), skipping.")
            return

        manifest = getattr(module, "MANIFEST", {"name": name, "description": "", "triggers": []})
        self.skills.append({"name": name, "module": module, "manifest": manifest})
        logger.info(f"Loaded skill: {name}")

    def handle(self, text: str, kernel):
        """Try each skill's match(); first match wins."""
        lowered = text.lower()
        for skill in self.skills:
            try:
                if skill["module"].match(lowered):
                    return skill["module"].handle(text, kernel)
            except Exception as e:
                logger.error(f"Skill '{skill['name']}' error: {e}")
                return f"⚠️ Skill '{skill['name']}' encountered an error: {e}"
        return None

    def list_skills(self):
        return [
            {
                "name": s["manifest"].get("name", s["name"]),
                "description": s["manifest"].get("description", ""),
                "triggers": s["manifest"].get("triggers", []),
            }
            for s in self.skills
        ]
