"""
LLM Router
==========
Routes conversational (non-skill) queries to a Large Language Model.
Tries providers in order, all FREE:

  1. Ollama (local, free, unlimited)        -> http://localhost:11434
  2. Groq free-tier API (needs free API key) -> https://api.groq.com
  3. Hugging Face Inference API (free tier)   -> https://api-inference.huggingface.co
  4. Offline fallback: simple rule-based / echo responder

Set API keys (optional, free to obtain) in config/settings.yaml or as
environment variables: GROQ_API_KEY, HF_API_KEY.

If none of these are configured/available, AI-OS still works using its
deterministic skills, plus a basic offline fallback responder.
"""

import os
import logging
import requests

logger = logging.getLogger("LLMRouter")


class LLMRouter:
    def __init__(self, config: dict = None):
        config = config or {}
        self.ollama_url = config.get("ollama_url", "http://localhost:11434")
        self.ollama_model = config.get("ollama_model", "llama3")
        self.groq_key = config.get("groq_api_key") or os.environ.get("GROQ_API_KEY")
        self.hf_key = config.get("hf_api_key") or os.environ.get("HF_API_KEY")
        self.system_prompt = config.get(
            "system_prompt",
            "You are AI-OS, a free, open, locally-run AI operating system assistant. "
            "Be helpful, concise, and accurate.",
        )

    # ------------------------------------------------------------------
    def chat(self, message: str, context: list = None, system_prompt: str = None) -> str:
        context = context or []
        system_prompt = system_prompt or self.system_prompt

        # 1. Try Ollama (local, free, private, unlimited)
        try:
            response = self._try_ollama(message, context, system_prompt)
            if response:
                return response
        except Exception as e:
            logger.debug(f"Ollama unavailable: {e}")

        # 2. Try Groq free tier
        if self.groq_key:
            try:
                response = self._try_groq(message, context, system_prompt)
                if response:
                    return response
            except Exception as e:
                logger.debug(f"Groq failed: {e}")

        # 3. Try Hugging Face free Inference API
        if self.hf_key:
            try:
                response = self._try_hf(message, system_prompt)
                if response:
                    return response
            except Exception as e:
                logger.debug(f"HF Inference failed: {e}")

        # 4. Offline fallback
        return self._offline_fallback(message)

    # ------------------------------------------------------------------
    def _try_ollama(self, message, context, system_prompt):
        messages = [{"role": "system", "content": system_prompt}]
        messages += context
        messages.append({"role": "user", "content": message})

        resp = requests.post(
            f"{self.ollama_url}/api/chat",
            json={"model": self.ollama_model, "messages": messages, "stream": False},
            timeout=20,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("message", {}).get("content", "").strip() or None
        return None

    # ------------------------------------------------------------------
    def _try_groq(self, message, context, system_prompt):
        messages = [{"role": "system", "content": system_prompt}]
        messages += context
        messages.append({"role": "user", "content": message})

        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.groq_key}"},
            json={"model": "llama-3.1-8b-instant", "messages": messages},
            timeout=20,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        return None

    # ------------------------------------------------------------------
    def _try_hf(self, message, system_prompt):
        resp = requests.post(
            "https://api-inference.huggingface.co/models/HuggingFaceH4/zephyr-7b-beta",
            headers={"Authorization": f"Bearer {self.hf_key}"},
            json={"inputs": f"{system_prompt}\n\nUser: {message}\nAssistant:"},
            timeout=30,
        )
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and data:
                text = data[0].get("generated_text", "")
                return text.split("Assistant:")[-1].strip()
        return None

    # ------------------------------------------------------------------
    def _offline_fallback(self, message: str) -> str:
        """No LLM backend reachable -- give a graceful, useful response."""
        return (
            "I couldn't reach an AI language model right now (no local Ollama server "
            "and no free API key configured). Here's what you can do:\n"
            "  1. Install Ollama (free, local): https://ollama.ai then run "
            "`ollama pull llama3` and `ollama serve`.\n"
            "  2. Or get a free Groq API key (https://console.groq.com) and set "
            "GROQ_API_KEY.\n"
            "  3. Or get a free Hugging Face token (https://huggingface.co/settings/tokens) "
            "and set HF_API_KEY.\n\n"
            f"Meanwhile, I can still help via my built-in skills "
            f"(weather, search, notes, system info, etc.). You said: \"{message}\""
        )
