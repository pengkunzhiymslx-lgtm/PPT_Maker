from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    LLM_BASE_URL: str = "http://localhost:8000/v1"
    LLM_API_KEY: str = "dummy"
    LLM_MODEL: str = "glm-4"

    IMAGE_GEN_URL: str = "http://localhost:8080/generate"
    IMAGE_GEN_TIMEOUT: int = 120

    FILE_SERVICE_URL: str = "http://10.191.46.2/workspace/api/v1/workstation/files"
    FILE_SERVICE_API_KEY: str = ""
    IMAGE_SERVER_BASE_URL: str = "http://10.191.46.2"

    MAX_RETRIES: int = 3
    RETRY_DELAY: float = 2.0

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
