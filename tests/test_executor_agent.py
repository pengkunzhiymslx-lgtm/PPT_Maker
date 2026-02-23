from unittest.mock import AsyncMock, MagicMock

import pytest

from app.agents.executor_agent import ExecutorAgent
from app.models.slide_spec import LayoutSpec, SlideContent, SlideType


class TestExecutorAgent:
    def test_detect_context_business(self):
        agent = ExecutorAgent()
        context = agent._detect_context(
            "Business Strategy", "Enterprise growth and corporate planning"
        )
        assert context == "business"

    def test_detect_context_technology(self):
        agent = ExecutorAgent()
        context = agent._detect_context(
            "AI Technology", "Software development and digital transformation"
        )
        assert context == "technology"

    def test_detect_context_finance(self):
        agent = ExecutorAgent()
        context = agent._detect_context(
            "Finance Report", "Budget and financial overview"
        )
        assert context == "finance"

    def test_detect_context_education(self):
        agent = ExecutorAgent()
        context = agent._detect_context(
            "Education Course", "Learning and course content"
        )
        assert context == "education"

    def test_detect_context_default(self):
        agent = ExecutorAgent()
        context = agent._detect_context("Random Topic", "Some content")
        assert context == "default"

    @pytest.mark.asyncio
    async def test_generate_single_background_success(self):
        agent = ExecutorAgent()
        agent.image_client = MagicMock()
        agent.image_client.generate_image = AsyncMock(return_value=b"image_bytes")

        result = await agent._generate_single_background(1, "test prompt")
        assert result == (1, b"image_bytes")

    @pytest.mark.asyncio
    async def test_generate_single_background_failure(self):
        agent = ExecutorAgent()
        agent.image_client = MagicMock()
        agent.image_client.generate_image = AsyncMock(side_effect=Exception("Error"))

        result = await agent._generate_single_background(1, "test prompt")
        assert result is None

    @pytest.mark.asyncio
    async def test_generate_backgrounds(self):
        agent = ExecutorAgent()
        agent._generate_single_background = AsyncMock(
            side_effect=[
                (1, b"img1"),
                (2, b"img2"),
            ]
        )

        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="prompt1",
                text_boxes=[],
            ),
            LayoutSpec(
                slide_number=2,
                background_prompt="prompt2",
                text_boxes=[],
            ),
        ]

        result = await agent._generate_backgrounds(layouts)
        assert result[1] == b"img1"
        assert result[2] == b"img2"

    @pytest.mark.asyncio
    async def test_generate_backgrounds_with_failure(self):
        agent = ExecutorAgent()
        agent._generate_single_background = AsyncMock(
            side_effect=[
                (1, b"img1"),
                Exception("Failed"),
            ]
        )

        layouts = [
            LayoutSpec(slide_number=1, background_prompt="p1", text_boxes=[]),
            LayoutSpec(slide_number=2, background_prompt="p2", text_boxes=[]),
        ]

        result = await agent._generate_backgrounds(layouts)
        assert 1 in result
        assert 2 not in result

    @pytest.mark.asyncio
    async def test_generate_full_pipeline(self, sample_generate_request):
        agent = ExecutorAgent()

        agent.content_agent = MagicMock()
        agent.content_agent.generate_slides.return_value = [
            SlideContent(slide_number=1, slide_type=SlideType.TITLE, title="Test")
        ]

        agent.layout_agent = MagicMock()
        agent.layout_agent.design_layouts.return_value = [
            LayoutSpec(slide_number=1, background_prompt="prompt", text_boxes=[])
        ]

        agent._generate_backgrounds = AsyncMock(return_value={1: b"img"})
        agent.pptx_builder = MagicMock()
        agent.pptx_builder.build.return_value = b"pptx_bytes"
        agent.file_client = MagicMock()
        agent.file_client.upload_pptx = AsyncMock(
            return_value="http://example.com/test.pptx"
        )

        result = await agent.generate(sample_generate_request)

        assert result.pptx_url == "http://example.com/test.pptx"
        assert len(result.slides) == 1
        assert result.generation_time_seconds >= 0
