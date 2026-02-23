from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_all_services():
    with (
        patch("app.main.llm_client") as mock_llm,
        patch("app.main.image_client") as mock_image,
        patch("app.main.file_client") as mock_file,
    ):
        mock_llm.health_check = AsyncMock(return_value=True)
        mock_image.health_check = AsyncMock(return_value=True)
        mock_file.health_check = AsyncMock(return_value=True)
        yield {"llm": mock_llm, "image": mock_image, "file": mock_file}


class TestHealthEndpoint:
    def test_health_all_healthy(self, client, mock_all_services):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["llm_connected"] is True
        assert data["image_gen_connected"] is True

    def test_health_degraded(self, client):
        with (
            patch("app.main.llm_client") as mock_llm,
            patch("app.main.image_client") as mock_image,
            patch("app.main.file_client") as mock_file,
        ):
            mock_llm.health_check = AsyncMock(return_value=True)
            mock_image.health_check = AsyncMock(return_value=False)
            mock_file.health_check = AsyncMock(return_value=True)

            response = client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "degraded"
            assert data["image_gen_connected"] is False


class TestRootEndpoint:
    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "PPT Generator API"
        assert data["docs"] == "/docs"


class TestGenerateEndpoint:
    def test_generate_success(self, client):
        with patch("app.main.executor_agent") as mock_executor:
            mock_executor.generate = AsyncMock(
                return_value={
                    "pptx_url": "http://example.com/test.pptx",
                    "slides": [{"number": 1, "title": "Test", "type": "title"}],
                    "generation_time_seconds": 1.5,
                }
            )

            response = client.post(
                "/generate",
                json={
                    "topic": "Test Topic",
                    "markdown_content": "# Test",
                    "slide_count": 3,
                },
            )
            assert response.status_code == 200

    def test_generate_missing_topic(self, client):
        response = client.post(
            "/generate",
            json={"markdown_content": "# Test", "slide_count": 3},
        )
        assert response.status_code == 422

    def test_generate_invalid_slide_count(self, client):
        response = client.post(
            "/generate",
            json={
                "topic": "Test",
                "markdown_content": "# Test",
                "slide_count": 100,
            },
        )
        assert response.status_code == 422

    def test_generate_with_theme(self, client):
        with patch("app.main.executor_agent") as mock_executor:
            mock_executor.generate = AsyncMock(
                return_value={
                    "pptx_url": "http://example.com/test.pptx",
                    "slides": [],
                    "generation_time_seconds": 1.0,
                }
            )

            response = client.post(
                "/generate",
                json={
                    "topic": "Test",
                    "markdown_content": "# Test",
                    "slide_count": 3,
                    "theme": {
                        "primary_color": "#FF0000",
                        "style": "creative",
                    },
                },
            )
            assert response.status_code == 200
            call_args = mock_executor.generate.call_args
            request = call_args[0][0]
            assert request.theme.primary_color == "#FF0000"

    def test_generate_exception(self, client):
        with patch("app.main.executor_agent") as mock_executor:
            mock_executor.generate = AsyncMock(
                side_effect=Exception("Generation failed")
            )

            response = client.post(
                "/generate",
                json={
                    "topic": "Test",
                    "markdown_content": "# Test",
                    "slide_count": 3,
                },
            )
            assert response.status_code == 500
