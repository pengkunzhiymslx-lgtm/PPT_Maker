import hashlib
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.file_client import FileClient
from app.services.image_client import ImageClient
from app.services.llm_client import LLMClient


class TestLLMClient:
    def test_generate(self):
        client = LLMClient()
        client.client = MagicMock()
        client.client.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="Test response"))]
        )

        result = client.generate("system prompt", "user prompt")
        assert result == "Test response"

    @pytest.mark.asyncio
    async def test_health_check_success(self):
        client = LLMClient()
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            result = await client.health_check()
            assert result is True

    @pytest.mark.asyncio
    async def test_health_check_failure(self):
        client = LLMClient()
        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("Connection error")
            )
            result = await client.health_check()
            assert result is False


class TestImageClient:
    @pytest.mark.asyncio
    async def test_generate_image_base64(self):
        import base64

        client = ImageClient()
        fake_image = b"fake_image_data"
        encoded = base64.b64encode(fake_image).decode()

        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = {"image_base64": encoded}
            mock_response.raise_for_status = MagicMock()
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )

            result = await client.generate_image("test prompt")
            assert result == fake_image

    @pytest.mark.asyncio
    async def test_generate_image_url(self):
        client = ImageClient()
        fake_image = b"fake_image_data"

        with patch("httpx.AsyncClient") as mock_client:
            mock_post_response = MagicMock()
            mock_post_response.json.return_value = {"url": "http://example.com/img.png"}
            mock_post_response.raise_for_status = MagicMock()

            mock_get_response = MagicMock()
            mock_get_response.content = fake_image

            client_instance = mock_client.return_value.__aenter__.return_value
            client_instance.post = AsyncMock(return_value=mock_post_response)
            client_instance.get = AsyncMock(return_value=mock_get_response)

            result = await client.generate_image("test prompt")
            assert result == fake_image

    @pytest.mark.asyncio
    async def test_health_check_success(self):
        client = ImageClient()
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            result = await client.health_check()
            assert result is True


class TestFileClient:
    def test_generate_md5(self):
        client = FileClient()
        data = b"test data"
        expected = hashlib.md5(data).hexdigest()
        result = client._generate_md5(data)
        assert result == expected

    @pytest.mark.asyncio
    async def test_upload_bytes(self):
        client = FileClient()
        client.api_key = "test_key"

        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = {"url": "http://example.com/file.pptx"}
            mock_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )

            result = await client.upload_bytes(b"pptx_content", "test")
            assert result == "http://example.com/file.pptx"

    @pytest.mark.asyncio
    async def test_upload_bytes_adds_extension(self):
        client = FileClient()
        client.api_key = "test_key"

        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = {"url": "http://example.com/file.pptx"}
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            await client.upload_bytes(b"content", "test")
            call_args = mock_post.call_args
            files_arg = call_args.kwargs.get("files") or call_args[1].get("files")
            filename = files_arg["file"][0]
            assert filename.endswith(".pptx")

    @pytest.mark.asyncio
    async def test_health_check_success(self):
        client = FileClient()
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            result = await client.health_check()
            assert result is True
