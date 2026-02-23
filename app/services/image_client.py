import httpx
import base64
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import settings


class ImageClient:
    def __init__(self):
        self.base_url = settings.IMAGE_GEN_URL
        self.timeout = settings.IMAGE_GEN_TIMEOUT
        self.max_retries = settings.MAX_RETRIES

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def generate_image(
        self, prompt: str, width: int = 1920, height: int = 1080
    ) -> Optional[bytes]:
        payload = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "negative_prompt": "text, words, letters, numbers, watermark, signature, logo",
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/generate",
                json=payload,
            )
            response.raise_for_status()

            data = response.json()

            if "image_base64" in data:
                return base64.b64decode(data["image_base64"])
            elif "url" in data:
                img_response = await client.get(data["url"])
                return img_response.content
            else:
                raise ValueError("Unexpected response format from image generation API")

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{self.base_url}/health", timeout=5.0)
                return resp.status_code == 200
        except Exception:
            return False


image_client = ImageClient()
