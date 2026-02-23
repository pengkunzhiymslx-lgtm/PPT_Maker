import json
from unittest.mock import patch

import pytest

from app.agents.layout_agent import LayoutAgent
from app.models.slide_spec import SlideContent, SlideType


class TestLayoutAgent:
    def test_build_user_prompt(self, sample_theme):
        agent = LayoutAgent()
        slides = [
            SlideContent(
                slide_number=1,
                slide_type=SlideType.TITLE,
                title="Title Slide",
            ),
            SlideContent(
                slide_number=2,
                slide_type=SlideType.CONTENT_BULLETS,
                title="Content",
                bullets=["A", "B"],
            ),
        ]
        prompt = agent._build_user_prompt(slides, sample_theme)
        assert "Primary Color: #1E3A5F" in prompt
        assert "Style: corporate" in prompt
        assert '"slide_number": 1' in prompt
        assert '"title": "Title Slide"' in prompt

    def test_parse_response(self, sample_theme, sample_bullet_slide):
        agent = LayoutAgent()
        response = json.dumps(
            {
                "layouts": [
                    {
                        "slide_number": 1,
                        "text_boxes": [
                            {
                                "x": 0.5,
                                "y": 2.5,
                                "width": 9.0,
                                "height": 1.5,
                                "content": "Title",
                                "font_size": 44,
                                "font_bold": True,
                            }
                        ],
                        "shapes": [],
                    }
                ]
            }
        )
        slides = [sample_bullet_slide]
        layouts = agent._parse_response(response, slides, sample_theme, "technology")
        assert len(layouts) == 1
        assert layouts[0].slide_number == 1
        assert len(layouts[0].text_boxes) == 1
        assert layouts[0].text_boxes[0].content == "Title"

    def test_parse_response_with_shapes(self, sample_theme, sample_bullet_slide):
        agent = LayoutAgent()
        response = json.dumps(
            {
                "layouts": [
                    {
                        "slide_number": 1,
                        "text_boxes": [],
                        "shapes": [
                            {
                                "type": "rectangle",
                                "x": 0,
                                "y": 0,
                                "width": 10,
                                "height": 1,
                                "fill_color": "#1E3A5F",
                                "opacity": 0.9,
                            }
                        ],
                    }
                ]
            }
        )
        slides = [sample_bullet_slide]
        layouts = agent._parse_response(response, slides, sample_theme, "default")
        assert len(layouts[0].shapes) == 1
        assert layouts[0].shapes[0].type == "rectangle"

    def test_parse_response_invalid_json(self, sample_theme, sample_bullet_slide):
        agent = LayoutAgent()
        with pytest.raises(ValueError) as exc_info:
            agent._parse_response(
                "invalid", [sample_bullet_slide], sample_theme, "default"
            )
        assert "Failed to parse layout response" in str(exc_info.value)

    @patch("app.agents.layout_agent.llm_client")
    def test_design_layouts(self, mock_llm, sample_theme):
        mock_llm.generate.return_value = json.dumps(
            {
                "layouts": [
                    {
                        "slide_number": 1,
                        "text_boxes": [
                            {
                                "x": 0.5,
                                "y": 2.5,
                                "width": 9,
                                "height": 1.5,
                                "content": "T",
                            }
                        ],
                        "shapes": [],
                    }
                ]
            }
        )
        agent = LayoutAgent()
        agent.client = mock_llm

        slides = [
            SlideContent(slide_number=1, slide_type=SlideType.TITLE, title="Test")
        ]
        layouts = agent.design_layouts(slides, sample_theme, "business")
        assert len(layouts) == 1
        assert layouts[0].background_prompt is not None

    def test_background_prompt_includes_context(
        self, sample_theme, sample_bullet_slide
    ):
        agent = LayoutAgent()
        response = json.dumps(
            {"layouts": [{"slide_number": 1, "text_boxes": [], "shapes": []}]}
        )
        layouts = agent._parse_response(
            response, [sample_bullet_slide], sample_theme, "technology"
        )
        assert "tech-inspired" in layouts[0].background_prompt.lower()
