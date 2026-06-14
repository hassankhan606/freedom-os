"""
Agent Manager
=============
A lightweight multi-agent system. Each "agent" is a specialized persona
(prompt template) used when the LLM router is invoked, allowing the
AI-OS to behave differently depending on the task domain
(coding, research, planning, casual chat, etc.)

This is intentionally simple and dependency-free: agents are just
prompt-construction strategies layered on top of the LLMRouter.
"""

import logging

logger = logging.getLogger("AgentManager")

AGENT_PROMPTS = {
    "default": (
        "You are AI-OS, a helpful, concise personal AI operating system assistant. "
        "Answer clearly and directly."
    ),
    "coder": (
        "You are AI-OS's coding agent. You write clean, correct, well-commented code. "
        "Prefer Python unless told otherwise. Explain briefly, then give code."
    ),
    "researcher": (
        "You are AI-OS's research agent. You analyze information carefully, cite "
        "sources when given, and present balanced, well-structured findings."
    ),
    "planner": (
        "You are AI-OS's planning agent. You break down goals into clear, "
        "actionable, numbered steps."
    ),
    "writer": (
        "You are AI-OS's writing agent. You produce well-structured, engaging "
        "written content matching the requested tone and length."
    ),
}


class AgentManager:
    """Routes a query to the most relevant agent persona."""

    def __init__(self, kernel):
        self.kernel = kernel

    def detect_agent(self, text: str) -> str:
        t = text.lower()
        if any(k in t for k in ["code", "function", "script", "python", "bug", "debug", "error"]):
            return "coder"
        if any(k in t for k in ["research", "explain", "compare", "analyze", "summarize"]):
            return "researcher"
        if any(k in t for k in ["plan", "steps", "roadmap", "strategy", "schedule my"]):
            return "planner"
        if any(k in t for k in ["write", "essay", "story", "poem", "blog", "article"]):
            return "writer"
        return "default"

    def get_system_prompt(self, text: str) -> str:
        agent = self.detect_agent(text)
        logger.debug(f"Routed to agent: {agent}")
        return AGENT_PROMPTS.get(agent, AGENT_PROMPTS["default"])
