from app.models.requests import ThemeStyle
from app.templates.background_prompts import (
    BACKGROUND_TEMPLATES,
    CONTEXT_MODIFIERS,
    generate_background_prompt,
)


class TestBackgroundPrompts:
    def test_generate_corporate_title(self):
        prompt = generate_background_prompt(
            slide_type="title",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
        )
        assert "#1E3A5F" in prompt
        assert "#4A90D9" in prompt
        assert "corporate" in prompt.lower()
        assert "16:9" in prompt

    def test_generate_creative_bullets(self):
        prompt = generate_background_prompt(
            slide_type="content_bullets",
            theme_style=ThemeStyle.CREATIVE,
            primary_color="#FF0000",
            secondary_color="#00FF00",
        )
        assert "#FF0000" in prompt
        assert "creative" in prompt.lower()

    def test_generate_minimalist_conclusion(self):
        prompt = generate_background_prompt(
            slide_type="conclusion",
            theme_style=ThemeStyle.MINIMALIST,
            primary_color="#FFFFFF",
            secondary_color="#000000",
        )
        assert "minimalist" in prompt.lower()
        assert "elegant" in prompt.lower()

    def test_context_modifiers(self):
        business_prompt = generate_background_prompt(
            slide_type="title",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
            context="business",
        )
        assert "business" in business_prompt.lower()

        tech_prompt = generate_background_prompt(
            slide_type="title",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
            context="technology",
        )
        assert "tech" in tech_prompt.lower()

    def test_unknown_context_uses_default(self):
        prompt = generate_background_prompt(
            slide_type="title",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
            context="unknown_context",
        )
        assert "versatile professional" in prompt.lower()

    def test_unknown_slide_type_uses_default(self):
        prompt = generate_background_prompt(
            slide_type="unknown_type",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
        )
        assert len(prompt) > 0
        assert "#1E3A5F" in prompt

    def test_background_templates_has_all_styles(self):
        assert ThemeStyle.CORPORATE in BACKGROUND_TEMPLATES
        assert ThemeStyle.CREATIVE in BACKGROUND_TEMPLATES
        assert ThemeStyle.MINIMALIST in BACKGROUND_TEMPLATES

    def test_background_templates_has_all_slide_types(self):
        for style in [ThemeStyle.CORPORATE, ThemeStyle.CREATIVE, ThemeStyle.MINIMALIST]:
            templates = BACKGROUND_TEMPLATES[style]
            assert "title" in templates
            assert "content_bullets" in templates
            assert "content_two_column" in templates
            assert "conclusion" in templates

    def test_context_modifiers_exist(self):
        expected_contexts = [
            "business",
            "technology",
            "finance",
            "marketing",
            "education",
            "healthcare",
            "sales",
            "default",
        ]
        for context in expected_contexts:
            assert context in CONTEXT_MODIFIERS

    def test_no_text_in_prompts(self):
        prompt = generate_background_prompt(
            slide_type="title",
            theme_style=ThemeStyle.CORPORATE,
            primary_color="#1E3A5F",
            secondary_color="#4A90D9",
        )
        assert "no text" in prompt.lower()
