import pytest
from pydantic import ValidationError

from app.models.requests import (
    GenerateRequest,
    HealthResponse,
    SlideSummary,
    ThemeConfig,
    ThemeStyle,
)
from app.models.slide_spec import LayoutSpec, Shape, SlideContent, SlideType, TextBox


class TestSlideContent:
    def test_create_title_slide(self):
        slide = SlideContent(
            slide_number=1,
            slide_type=SlideType.TITLE,
            title="Main Title",
            subtitle="Subtitle",
        )
        assert slide.slide_number == 1
        assert slide.slide_type == SlideType.TITLE
        assert slide.title == "Main Title"
        assert slide.subtitle == "Subtitle"
        assert slide.bullets is None

    def test_create_bullet_slide(self):
        slide = SlideContent(
            slide_number=2,
            slide_type=SlideType.CONTENT_BULLETS,
            title="Content",
            bullets=["Point 1", "Point 2", "Point 3"],
        )
        assert slide.slide_type == SlideType.CONTENT_BULLETS
        assert len(slide.bullets) == 3

    def test_create_two_column_slide(self):
        slide = SlideContent(
            slide_number=3,
            slide_type=SlideType.CONTENT_TWO_COLUMN,
            title="Comparison",
            left_column=["Left 1", "Left 2"],
            right_column=["Right 1", "Right 2"],
        )
        assert slide.slide_type == SlideType.CONTENT_TWO_COLUMN
        assert len(slide.left_column) == 2
        assert len(slide.right_column) == 2

    def test_slide_type_enum_values(self):
        assert SlideType.TITLE.value == "title"
        assert SlideType.CONTENT_BULLETS.value == "content_bullets"
        assert SlideType.CONTENT_TWO_COLUMN.value == "content_two_column"
        assert SlideType.CONCLUSION.value == "conclusion"


class TestTextBox:
    def test_create_text_box(self):
        tb = TextBox(
            x=0.5,
            y=1.0,
            width=9.0,
            height=1.5,
            content="Test content",
        )
        assert tb.x == 0.5
        assert tb.y == 1.0
        assert tb.width == 9.0
        assert tb.height == 1.5
        assert tb.content == "Test content"
        assert tb.font_size == 18
        assert tb.font_bold is False
        assert tb.font_color == "#000000"
        assert tb.alignment == "left"

    def test_text_box_custom_font(self):
        tb = TextBox(
            x=0,
            y=0,
            width=5,
            height=1,
            content="Styled",
            font_size=24,
            font_bold=True,
            font_color="#FFFFFF",
            alignment="center",
        )
        assert tb.font_size == 24
        assert tb.font_bold is True
        assert tb.font_color == "#FFFFFF"
        assert tb.alignment == "center"


class TestShape:
    def test_create_shape(self):
        shape = Shape(
            type="rectangle",
            x=0,
            y=0,
            width=10,
            height=7.5,
            fill_color="#1E3A5F",
        )
        assert shape.type == "rectangle"
        assert shape.fill_color == "#1E3A5F"
        assert shape.opacity == 1.0

    def test_shape_opacity_validation(self):
        shape = Shape(type="circle", x=0, y=0, width=1, height=1, opacity=0.5)
        assert shape.opacity == 0.5


class TestLayoutSpec:
    def test_create_layout(self):
        layout = LayoutSpec(
            slide_number=1,
            background_prompt="Test prompt",
            text_boxes=[],
            shapes=[],
        )
        assert layout.slide_number == 1
        assert layout.background_fallback_color == "#FFFFFF"

    def test_layout_with_elements(self):
        tb = TextBox(x=0, y=0, width=5, height=1, content="Test")
        shape = Shape(type="rectangle", x=0, y=0, width=1, height=1)
        layout = LayoutSpec(
            slide_number=1,
            background_prompt="Prompt",
            text_boxes=[tb],
            shapes=[shape],
        )
        assert len(layout.text_boxes) == 1
        assert len(layout.shapes) == 1


class TestThemeConfig:
    def test_default_theme(self):
        theme = ThemeConfig()
        assert theme.primary_color == "#1E3A5F"
        assert theme.secondary_color == "#4A90D9"
        assert theme.accent_color == "#F5A623"
        assert theme.font_family == "Arial"
        assert theme.style == ThemeStyle.CORPORATE

    def test_custom_theme(self):
        theme = ThemeConfig(
            primary_color="#FF0000",
            style=ThemeStyle.CREATIVE,
        )
        assert theme.primary_color == "#FF0000"
        assert theme.style == ThemeStyle.CREATIVE

    def test_theme_style_enum(self):
        assert ThemeStyle.CORPORATE.value == "corporate"
        assert ThemeStyle.CREATIVE.value == "creative"
        assert ThemeStyle.MINIMALIST.value == "minimalist"


class TestGenerateRequest:
    def test_create_request(self):
        request = GenerateRequest(
            topic="Test Topic",
            markdown_content="# Content",
        )
        assert request.topic == "Test Topic"
        assert request.markdown_content == "# Content"
        assert request.slide_count == 5
        assert request.language == "en"

    def test_request_with_theme(self, sample_theme):
        request = GenerateRequest(
            topic="Topic",
            markdown_content="Content",
            theme=sample_theme,
        )
        assert request.theme.primary_color == "#1E3A5F"

    def test_slide_count_validation(self):
        with pytest.raises(ValidationError):
            GenerateRequest(topic="Test", markdown_content="Content", slide_count=1)

        with pytest.raises(ValidationError):
            GenerateRequest(topic="Test", markdown_content="Content", slide_count=100)


class TestSlideSummary:
    def test_create_summary(self):
        summary = SlideSummary(
            number=1,
            title="Test Title",
            type=SlideType.TITLE,
        )
        assert summary.number == 1
        assert summary.title == "Test Title"
        assert summary.type == SlideType.TITLE


class TestHealthResponse:
    def test_create_health_response(self):
        response = HealthResponse(
            status="healthy",
            llm_connected=True,
            image_gen_connected=True,
        )
        assert response.status == "healthy"
        assert response.llm_connected is True
        assert response.image_gen_connected is True

    def test_degraded_status(self):
        response = HealthResponse(
            status="degraded",
            llm_connected=True,
            image_gen_connected=False,
        )
        assert response.status == "degraded"
