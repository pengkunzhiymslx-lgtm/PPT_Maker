from unittest.mock import AsyncMock, MagicMock

import pytest

from app.models.requests import GenerateRequest, ThemeConfig, ThemeStyle
from app.models.slide_spec import LayoutSpec, SlideContent, SlideType, TextBox


@pytest.fixture
def sample_slide_content() -> SlideContent:
    return SlideContent(
        slide_number=1,
        slide_type=SlideType.TITLE,
        title="Test Presentation",
        subtitle="A Test Subtitle",
    )


@pytest.fixture
def sample_bullet_slide() -> SlideContent:
    return SlideContent(
        slide_number=2,
        slide_type=SlideType.CONTENT_BULLETS,
        title="Key Points",
        bullets=["Point 1", "Point 2", "Point 3"],
    )


@pytest.fixture
def sample_layout() -> LayoutSpec:
    return LayoutSpec(
        slide_number=1,
        background_prompt="Test background prompt",
        background_fallback_color="#1E3A5F",
        text_boxes=[
            TextBox(
                x=0.5,
                y=2.5,
                width=9.0,
                height=1.5,
                content="Test Title",
                font_size=44,
                font_bold=True,
            )
        ],
        shapes=[],
    )


@pytest.fixture
def sample_theme() -> ThemeConfig:
    return ThemeConfig(
        primary_color="#1E3A5F",
        secondary_color="#4A90D9",
        accent_color="#F5A623",
        font_family="Arial",
        style=ThemeStyle.CORPORATE,
    )


@pytest.fixture
def sample_generate_request() -> GenerateRequest:
    return GenerateRequest(
        topic="Test Topic",
        markdown_content="# Introduction\n\n- Point 1\n- Point 2",
        slide_count=5,
    )


@pytest.fixture
def mock_llm_client():
    client = MagicMock()
    client.generate = MagicMock(return_value='{"slides": []}')
    client.health_check = AsyncMock(return_value=True)
    return client


@pytest.fixture
def mock_image_client():
    client = MagicMock()
    client.generate_image = AsyncMock(return_value=b"fake_image_bytes")
    client.health_check = AsyncMock(return_value=True)
    return client


@pytest.fixture
def mock_file_client():
    client = MagicMock()
    client.upload_pptx = AsyncMock(return_value="http://example.com/test.pptx")
    client.health_check = AsyncMock(return_value=True)
    return client
