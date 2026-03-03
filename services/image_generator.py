"""
image_generator.py
------------------
Generates an image using the OpenAI DALL-E 3 API, downloads it,
and saves it to a temporary local file.
"""

import logging
import uuid
from pathlib import Path

import aiohttp
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

# Instagram recommends 1080×1080 for square posts; DALL-E 3 supports 1024×1024.
IMAGE_SIZE = "1024x1024"
IMAGE_QUALITY = "hd"       # "standard" or "hd"
IMAGE_STYLE = "vivid"      # "vivid" (dramatic/hyper-real) or "natural"
TMP_DIR = Path("tmp_images")


class ImageGenerator:
    def __init__(self, openai_api_key: str):
        self._client = AsyncOpenAI(api_key=openai_api_key)
        TMP_DIR.mkdir(exist_ok=True)

    async def generate(self, prompt: str) -> Path:
        """
        Generate an image from *prompt* with DALL-E 3, download it,
        and return the local Path. The caller is responsible for
        deleting the file after use.
        """
        logger.info("Generating image with DALL-E 3 (size=%s, quality=%s).", IMAGE_SIZE, IMAGE_QUALITY)

        response = await self._client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            n=1,
            size=IMAGE_SIZE,
            quality=IMAGE_QUALITY,
            style=IMAGE_STYLE,
        )

        image_url = response.data[0].url
        if not image_url:
            raise RuntimeError("DALL-E 3 returned no image URL.")

        logger.debug("DALL-E image URL: %s", image_url)

        local_path = TMP_DIR / f"ai_news_{uuid.uuid4().hex}.png"
        await self._download(image_url, local_path)
        logger.info("Image saved locally: %s", local_path)
        return local_path

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    async def _download(self, url: str, dest: Path) -> None:
        """Stream the remote image to *dest*."""
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as resp:
                resp.raise_for_status()
                with open(dest, "wb") as fh:
                    async for chunk in resp.content.iter_chunked(8192):
                        fh.write(chunk)
