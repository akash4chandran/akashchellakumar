"""
instagram_poster.py
-------------------
Publishes an image to an Instagram Professional / Creator account
via the Instagram Graph API (two-step: create container → publish).

Graph API version: v19.0
Docs: https://developers.facebook.com/docs/instagram-api/guides/content-publishing
"""

import logging
from dataclasses import dataclass
from pathlib import Path

import aiohttp

logger = logging.getLogger(__name__)

GRAPH_API_VERSION = "v19.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

# Instagram image container expires after 24 h if not published.
# Poll up to ~5 minutes for the container to become FINISHED.
MAX_STATUS_POLLS = 10
POLL_INTERVAL_SECONDS = 30


@dataclass
class PublishResult:
    post_id: str
    permalink: str


class InstagramPoster:
    def __init__(
        self,
        access_token: str,
        instagram_account_id: str,
        image_host_url: str | None = None,
    ):
        """
        Parameters
        ----------
        access_token          : Long-lived Page Access Token with
                                instagram_basic + instagram_content_publish scopes.
        instagram_account_id  : Numeric IG User ID (not username).
        image_host_url        : (Optional) If supplied, the local image is uploaded
                                to this URL first and that URL is sent to the API.
                                If None, imgbb or a similar free host is used.
                                See _host_image() below.
        """
        self.access_token = access_token
        self.account_id = instagram_account_id
        self._image_host_url = image_host_url

    async def post(self, image_path: Path, caption: str) -> PublishResult:
        """
        Full two-step publish flow:
          1. Upload image to a public host so the Graph API can reach it.
          2. Create an IG media container (asynchronous on Meta's side).
          3. Poll until the container status is FINISHED.
          4. Publish the container.
          5. Fetch and return the permalink.
        """
        logger.info("Hosting image for Instagram Graph API...")
        public_url = await self._host_image(image_path)
        logger.info("Image hosted at: %s", public_url)

        container_id = await self._create_container(public_url, caption)
        logger.info("Media container created: %s", container_id)

        await self._wait_for_container(container_id)

        post_id = await self._publish_container(container_id)
        logger.info("Post published with ID: %s", post_id)

        permalink = await self._fetch_permalink(post_id)
        return PublishResult(post_id=post_id, permalink=permalink)

    # ------------------------------------------------------------------
    # Step 1 — Host image publicly (imgbb free tier)
    # ------------------------------------------------------------------

    async def _host_image(self, image_path: Path) -> str:
        """
        Upload the image to imgbb (free, no account needed for API key,
        but an API key is required — users can get one at imgbb.com).

        Falls back to raising a clear error if IMGBB_API_KEY is not set,
        pointing the user to configure a hosting solution.
        """
        import base64
        import os

        imgbb_key = os.getenv("IMGBB_API_KEY")
        if not imgbb_key:
            raise EnvironmentError(
                "IMGBB_API_KEY is not set. "
                "The Instagram Graph API requires a publicly accessible image URL. "
                "Sign up at https://api.imgbb.com/ to get a free key, "
                "then add IMGBB_API_KEY=<your_key> to your .env file."
            )

        image_data = base64.b64encode(image_path.read_bytes()).decode()

        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.imgbb.com/1/upload",
                data={"key": imgbb_key, "image": image_data},
                timeout=aiohttp.ClientTimeout(total=60),
            ) as resp:
                resp.raise_for_status()
                result = await resp.json()

        url = result["data"]["url"]
        if not url:
            raise RuntimeError("imgbb upload succeeded but returned no URL.")
        return url

    # ------------------------------------------------------------------
    # Step 2 — Create IG media container
    # ------------------------------------------------------------------

    async def _create_container(self, image_url: str, caption: str) -> str:
        endpoint = f"{GRAPH_BASE}/{self.account_id}/media"
        params = {
            "image_url": image_url,
            "caption": caption,
            "access_token": self.access_token,
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                endpoint, params=params, timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                data = await resp.json()
                if not resp.ok:
                    raise RuntimeError(
                        f"Failed to create IG container: {data.get('error', data)}"
                    )
        container_id = data.get("id")
        if not container_id:
            raise RuntimeError(f"No container ID in response: {data}")
        return container_id

    # ------------------------------------------------------------------
    # Step 3 — Poll container status
    # ------------------------------------------------------------------

    async def _wait_for_container(self, container_id: str) -> None:
        import asyncio

        endpoint = f"{GRAPH_BASE}/{container_id}"
        params = {
            "fields": "status_code",
            "access_token": self.access_token,
        }

        for attempt in range(1, MAX_STATUS_POLLS + 1):
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    endpoint, params=params, timeout=aiohttp.ClientTimeout(total=15)
                ) as resp:
                    data = await resp.json()

            status = data.get("status_code", "")
            logger.debug("Container %s status: %s (poll %d)", container_id, status, attempt)

            if status == "FINISHED":
                return
            if status == "ERROR":
                raise RuntimeError(
                    f"IG media container {container_id} entered ERROR state."
                )

            await asyncio.sleep(POLL_INTERVAL_SECONDS)

        raise TimeoutError(
            f"IG media container {container_id} did not reach FINISHED state "
            f"after {MAX_STATUS_POLLS} polls ({MAX_STATUS_POLLS * POLL_INTERVAL_SECONDS}s)."
        )

    # ------------------------------------------------------------------
    # Step 4 — Publish container
    # ------------------------------------------------------------------

    async def _publish_container(self, container_id: str) -> str:
        endpoint = f"{GRAPH_BASE}/{self.account_id}/media_publish"
        params = {
            "creation_id": container_id,
            "access_token": self.access_token,
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                endpoint, params=params, timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                data = await resp.json()
                if not resp.ok:
                    raise RuntimeError(
                        f"Failed to publish IG post: {data.get('error', data)}"
                    )
        post_id = data.get("id")
        if not post_id:
            raise RuntimeError(f"No post ID in publish response: {data}")
        return post_id

    # ------------------------------------------------------------------
    # Step 5 — Fetch permalink
    # ------------------------------------------------------------------

    async def _fetch_permalink(self, post_id: str) -> str:
        endpoint = f"{GRAPH_BASE}/{post_id}"
        params = {
            "fields": "permalink",
            "access_token": self.access_token,
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(
                endpoint, params=params, timeout=aiohttp.ClientTimeout(total=15)
            ) as resp:
                data = await resp.json()

        return data.get("permalink") or f"https://www.instagram.com/p/{post_id}/"
