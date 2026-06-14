"""
AI-OS Kernel
=============
The central orchestrator. Responsibilities:
  - Loads all skills (plugins) dynamically from /skills
  - Routes user input to the correct skill via intent matching
  - Manages shared memory, logging, and the LLM router
  - Provides a single `process(text)` entrypoint used by every interface
    (CLI, GUI, API server, voice)
"""

import importlib
import logging
import os
import sys
import time
from pathlib import Path

# Make project root importable
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from core.memory import Memory
from core.plugin_loader import PluginLoader
from core.agent_manager import AgentManager
from core.scheduler import Scheduler
from llm.router import LLMRouter

LOG_DIR = ROOT_DIR / "data" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "kernel.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("Kernel")


class Kernel:
    """Central brain of the AI Operating System."""

    def __init__(self, config_path: str = None):
        logger.info("Booting AI-OS Kernel...")
        self.root_dir = ROOT_DIR
        self.config = self._load_config(config_path)

        self.memory = Memory(db_path=str(ROOT_DIR / "data" / "memory.db"))
        self.llm = LLMRouter(self.config.get("llm", {}))
        self.plugins = PluginLoader(ROOT_DIR / "skills")
        self.agents = AgentManager(self)
        self.scheduler = Scheduler(self)

        self.plugins.load_all()
        logger.info(f"Loaded {len(self.plugins.skills)} skills.")
        self.scheduler.start()
        logger.info("Kernel ready.")

    # ------------------------------------------------------------------
    def _load_config(self, config_path):
        import yaml

        path = config_path or (self.root_dir / "config" / "settings.yaml")
        try:
            with open(path, "r") as f:
                return yaml.safe_load(f) or {}
        except FileNotFoundError:
            logger.warning("settings.yaml not found, using defaults.")
            return {}

    # ------------------------------------------------------------------
    def process(self, user_input: str, session_id: str = "default") -> str:
        """
        Main entrypoint. Takes raw user text, returns a response string.
        Pipeline:
          1. Save input to memory
          2. Try to match a skill via PluginLoader
          3. If no skill matches, fall back to the LLM (general conversation)
          4. Save response to memory
        """
        start = time.time()
        user_input = user_input.strip()
        if not user_input:
            return "..."

        self.memory.add_message(session_id, "user", user_input)

        # 1. Try skills first (deterministic, fast, free)
        skill_response = self.plugins.handle(user_input, kernel=self)
        if skill_response is not None:
            response = skill_response
        else:
            # 2. Fall back to LLM with conversational context
            context = self.memory.get_recent(session_id, limit=10)
            response = self.llm.chat(user_input, context=context)

        self.memory.add_message(session_id, "assistant", response)
        elapsed = time.time() - start
        logger.debug(f"Processed in {elapsed:.3f}s")
        return response

    # ------------------------------------------------------------------
    def shutdown(self):
        logger.info("Shutting down AI-OS Kernel...")
        self.scheduler.stop()
        self.memory.close()


if __name__ == "__main__":
    k = Kernel()
    print("AI-OS Kernel started. Type 'exit' to quit.")
    while True:
        try:
            text = input("you> ")
        except (EOFError, KeyboardInterrupt):
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        print("ai >", k.process(text))
    k.shutdown()
