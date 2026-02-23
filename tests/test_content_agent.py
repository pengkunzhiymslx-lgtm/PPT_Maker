import json
from unittest.mock import patch

import pytest

from app.agents.content_agent import ContentAgent
from app.models.slide_spec import SlideType


class TestContentAgent:
    def test_build_user_prompt_basic(self):
        agent = ContentAgent()
        prompt = agent._build_user_prompt(
            topic="Test Topic",
            markdown_content="# Heading\n\nContent here",
            slide_count=5,
            images=None,
            language="en",
        )
        assert "Topic: Test Topic" in prompt
        assert "Target slide count: 5" in prompt
        assert "Output language: en" in prompt
        assert "# Heading" in prompt

    def test_build_user_prompt_with_images(self):
        agent = ContentAgent()
        prompt = agent._build_user_prompt(
            topic="Test",
            markdown_content="Content",
            slide_count=3,
            images=["http://example.com/img1.jpg", "http://example.com/img2.jpg"],
            language="en",
        )
        assert "Available images" in prompt
        assert "http://example.com/img1.jpg" in prompt

    def test_parse_response_valid(self):
        agent = ContentAgent()
        response = json.dumps(
            {
                "slides": [
                    {
                        "slide_number": 1,
                        "slide_type": "title",
                        "title": "Main Title",
                        "subtitle": "Subtitle",
                    },
                    {
                        "slide_number": 2,
                        "slide_type": "content_bullets",
                        "title": "Content",
                        "bullets": ["Point 1", "Point 2"],
                    },
                ]
            }
        )
        slides = agent._parse_response(response)
        assert len(slides) == 2
        assert slides[0].slide_type == SlideType.TITLE
        assert slides[1].slide_type == SlideType.CONTENT_BULLETS
        assert len(slides[1].bullets) == 2

    def test_parse_response_with_extra_text(self):
        agent = ContentAgent()
        response = 'Here is the result: {"slides": [{"slide_number": 1, "slide_type": "title", "title": "Test"}]} Done.'
        slides = agent._parse_response(response)
        assert len(slides) == 1
        assert slides[0].title == "Test"

    def test_parse_response_invalid_json(self):
        agent = ContentAgent()
        with pytest.raises(ValueError) as exc_info:
            agent._parse_response("not valid json")
        assert "Failed to parse LLM response" in str(exc_info.value)

    def test_parse_response_missing_fields(self):
        agent = ContentAgent()
        with pytest.raises(ValueError):
            agent._parse_response('{"slides": [{"slide_number": 1}]}')

    @patch("app.agents.content_agent.llm_client")
    def test_generate_slides(self, mock_llm):
        mock_llm.generate.return_value = json.dumps(
            {
                "slides": [
                    {
                        "slide_number": 1,
                        "slide_type": "title",
                        "title": "Generated Title",
                        "subtitle": None,
                    }
                ]
            }
        )
        agent = ContentAgent()
        agent.client = mock_llm

        slides = agent.generate_slides(
            topic="Test",
            markdown_content="# Test",
            slide_count=1,
        )
        assert len(slides) == 1
        assert slides[0].title == "Generated Title"
        mock_llm.generate.assert_called_once()
