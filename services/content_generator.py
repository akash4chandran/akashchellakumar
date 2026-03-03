"""
content_generator.py
--------------------
Sends the raw news snippet to an OpenAI chat model and extracts:
  - image_prompt  : a DALL-E 3 optimised image prompt
  - caption       : a ready-to-post Instagram caption with hashtags & emojis

The LLM is instructed to always reply with valid JSON so the output is
trivially parse-able even without a dedicated structured-output SDK.
"""

import json
import logging
from dataclasses import dataclass

from openai import AsyncOpenAI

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


@dataclass
class GeneratedContent:
    image_prompt: str
    caption: str


class ContentGenerator:
    def __init__(self, openai_api_key: str, model: str = "gpt-4o"):
        self._client = AsyncOpenAI(api_key=openai_api_key)
        self.model = model

    async def generate(self, article: NewsArticle) -> GeneratedContent:
        """
        Analyse the article and return structured creative content.
        Raises ValueError if the LLM response cannot be parsed.
        """
        user_message = (
            f"News Title: {article.title}\n"
            f"News Summary: {article.description}\n"
            f"Source: {article.source}\n\n"
            "Generate the Instagram creative content for this story."
        )

        logger.info("Sending article to LLM: %s", article.title)

        response = await self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.85,
            max_tokens=1024,
        )

        raw = response.choices[0].message.content.strip()
        logger.debug("LLM raw output: %s", raw)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            # Attempt to salvage by stripping accidental markdown fences
            cleaned = raw.strip("` \n")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
            try:
                data = json.loads(cleaned)
            except json.JSONDecodeError:
                raise ValueError(
                    f"LLM did not return valid JSON. Raw output:\n{raw}"
                ) from exc

        image_prompt = data.get("image_prompt", "").strip()
        caption = data.get("caption", "").strip()

        if not image_prompt or not caption:
            raise ValueError(
                f"LLM JSON missing required keys. Received: {list(data.keys())}"
            )

        logger.info("Content generated successfully.")
        return GeneratedContent(image_prompt=image_prompt, caption=caption)
