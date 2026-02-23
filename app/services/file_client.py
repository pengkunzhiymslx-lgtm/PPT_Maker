import hashlib
import logging
from pathlib import Path
from typing import Optional, Union
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import settings

logger = logging.getLogger(__name__)

PPTX_CONTENT_TYPE = (
    "application/vnd.openxmlformats-officedocument.presentationml.presentation"
)


class FileClient:
    def __init__(self):
        self.api_url = settings.FILE_SERVICE_URL
        self.api_key = settings.FILE_SERVICE_API_KEY
        self.image_server_base_url = settings.IMAGE_SERVER_BASE_URL
        self.timeout = 60.0

    def _generate_md5(self, data: bytes) -> str:
        return hashlib.md5(data).hexdigest()

    async def upload(
        self,
        file_path: Union[str, Path],
        custom_filename: Optional[str] = None,
    ) -> str:
        """
        Upload a PPTX file from file path

        Args:
            file_path: Path to the PPTX file
            custom_filename: Optional custom filename

        Returns:
            str: URL of the uploaded file
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_content = file_path.read_bytes()
        filename = custom_filename or file_path.name

        return await self.upload_bytes(file_content, filename)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def upload_bytes(
        self,
        file_content: bytes,
        filename: str,
    ) -> str:
        if not filename.endswith(".pptx"):
            filename = f"{filename}.pptx"

        file_id = self._generate_md5(file_content)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            headers = {"Authorization": f"Bearer {self.api_key}"}

            files = {
                "file": (filename, file_content, PPTX_CONTENT_TYPE),
            }
            data = {"file_id": file_id}

            logger.info(f"Uploading PPTX file: {filename} ({len(file_content)} bytes)")

            response = await client.post(
                self.api_url,
                files=files,
                data=data,
                headers=headers,
            )
            response.raise_for_status()

            response_data = response.json()

            file_url = (
                response_data.get("url")
                or response_data.get("file_url")
                or response_data.get("download_url")
            )

            if not file_url:
                response_data_dict = response_data.get("data")
                if isinstance(response_data_dict, dict):
                    file_url = response_data_dict.get("filepath")

            if file_url and not file_url.startswith(("http://", "https://")):
                file_url = f"{self.image_server_base_url}{file_url}"

            if not file_url:
                raise ValueError(f"File service did not return URL: {response_data}")

            logger.info(f"File uploaded successfully: {file_url}")
            return file_url

    async def upload_pptx(
        self,
        file_content: bytes,
        filename: str,
    ) -> str:
        """Alias for upload_bytes for backward compatibility"""
        return await self.upload_bytes(file_content, filename)

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                health_url = self.api_url.rsplit("/", 2)[0] + "/health"
                resp = await client.get(health_url, timeout=5.0)
                return resp.status_code == 200
        except Exception:
            return False


file_client = FileClient()
