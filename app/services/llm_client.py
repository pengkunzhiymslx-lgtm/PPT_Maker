import httpx
from openai import OpenAI

from app.config import settings


class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
        )
        self.model = settings.LLM_MODEL

    def generate(
        self, system_prompt: str, user_prompt: str, temperature: float = 0.7
    ) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    f"{settings.LLM_BASE_URL.rstrip('/v1')}/health", timeout=5.0
                )
                return resp.status_code == 200
        except Exception:
            return False


llm_client = LLMClient()
