"""
content_generator.py
--------------------
Sends the raw news snippet to a configurable LLM and extracts:
  - image_prompt  : a DALL-E 3 optimised image prompt
  - caption       : a ready-to-post Instagram caption with hashtags & emojis

Supported providers (set LLM_PROVIDER in .env):
  groq   — Groq free-tier API using open-source models (default)
           Free at https://console.groq.com
  ollama — Fully local, zero-cost inference via Ollama
           https://ollama.com
  openai — OpenAI (GPT-4o etc.) if you already have a paid key

The LLM is instructed to always reply with valid JSON so the output is
trivially parseable without a dedicated structured-output SDK.
"""

import json
import logging
import os
from dataclasses import dataclass

from services.news_fetcher import NewsArticle

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a creative director for a high-growth Instagram account that covers \
Artificial Intelligence trends. Your output MUST be a single valid JSON object \
with exactly two keys:

1. "image_prompt"  — A highly descriptive, cinematic prompt (≤ 200 words) for \
DALL-E 3. Include mood, lighting, colour palette, artistic style, and at least \
one concrete visual metaphor that represents the news story. Aim for stunning, \
viral-worthy imagery that feels futuristic yet accessible.

2. "caption" — An engaging Instagram caption (100-150 words). Start with a bold \
hook sentence, weave in 2-3 key facts from the news story, end with a \
thought-provoking question to drive comments, and close with 20-25 relevant \
hashtags and appropriate emojis scattered throughout.

Return ONLY the raw JSON object — no markdown fences, no commentary.
"""

# ── Recommended free models per provider ──────────────────────────────────────

GROQ_DEFAULT_MODEL   = "llama-3.3-70b-versatile"   # top open-source on Groq free tier
OLLAMA_DEFAULT_MODEL = "llama3.2"                   # small, fast local model
OPENAI_DEFAULT_MODEL = "gpt-4o-mini"                # cheapest OpenAI option if used


@dataclass
class GeneratedContent:
    image_prompt: str
    caption: str


class ContentGenerator:
    """
    Provider-agnostic LLM client.
    Reads LLM_PROVIDER from the environment and builds the correct async client.
    """

    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "groq").lower()
        self._client, self.model = self._build_client()
        logger.info(
            "ContentGenerator initialised — provider=%s, model=%s",
            self.provider, self.model,
        )

    # ------------------------------------------------------------------
    # Client factory
    # ------------------------------------------------------------------

    def _build_client(self):
        if self.provider == "groq":
            return self._build_groq()
        if self.provider == "ollama":
            return self._build_ollama()
        if self.provider == "openai":
            return self._build_openai()
        raise ValueError(
            f"Unknown LLM_PROVIDER '{self.provider}'. "
            "Choose one of: groq, ollama, openai"
        )

    def _build_groq(self):
        from groq import AsyncGroq  # pip install groq

        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GROQ_API_KEY is not set. "
                "Get a free key at https://console.groq.com and add it to .env"
            )
        model = os.getenv("GROQ_MODEL", GROQ_DEFAULT_MODEL)
        return AsyncGroq(api_key=api_key), model

    def _build_ollama(self):
        from openai import AsyncOpenAI  # Ollama exposes an OpenAI-compatible API

        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        model    = os.getenv("OLLAMA_MODEL", OLLAMA_DEFAULT_MODEL)
        # Ollama doesn't need a real key, but the OpenAI client requires a non-empty string
        return AsyncOpenAI(base_url=base_url, api_key="ollama"), model

    def _build_openai(self):
        from openai import AsyncOpenAI

        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set.")
        model = os.getenv("OPENAI_MODEL", OPENAI_DEFAULT_MODEL)
        return AsyncOpenAI(api_key=api_key), model

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def generate(self, article: NewsArticle) -> GeneratedContent:
        """
        Analyse the article and return structured creative content.
        Raises ValueError if the LLM response cannot be parsed as JSON.
        """
        user_message = (
            f"News Title: {article.title}\n"
            f"News Summary: {article.description}\n"
            f"Source: {article.source}\n\n"
            "Generate the Instagram creative content for this story."
        )

        logger.info("Sending article to %s (%s): %s", self.provider, self.model, article.title)

        response = await self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_message},
            ],
            temperature=0.85,
            max_tokens=1024,
        )

        raw = response.choices[0].message.content.strip()
        logger.debug("LLM raw output: %s", raw)

        return GeneratedContent(**self._parse_json(raw))

    # ------------------------------------------------------------------
    # JSON parsing with markdown-fence fallback
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw: str) -> dict:
        def _try(text: str) -> dict:
            data = json.loads(text)
            if not data.get("image_prompt") or not data.get("caption"):
                raise ValueError(
                    f"LLM JSON missing required keys. Received: {list(data.keys())}"
                )
            return {"image_prompt": data["image_prompt"].strip(),
                    "caption":      data["caption"].strip()}

        try:
            return _try(raw)
        except json.JSONDecodeError:
            pass

        # Strip accidental ```json ... ``` fences
        cleaned = raw.strip("` \n")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()

        try:
            return _try(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"LLM did not return valid JSON. Raw output:\n{raw}"
            ) from exc
