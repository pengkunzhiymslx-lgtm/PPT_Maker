from app.models.requests import ThemeStyle


BACKGROUND_TEMPLATES = {
    ThemeStyle.CORPORATE: {
        "title": "Clean professional gradient from {primary_color} to {secondary_color}, minimalist corporate design, subtle geometric patterns, high quality, no text",
        "content_bullets": "Soft {primary_color} gradient background, clean minimalist style, corporate professional, ample white space on right side, subtle abstract shapes, no text",
        "content_two_column": "Split gradient background, {primary_color} on left third, transitioning to neutral tones, clean professional, no text",
        "conclusion": "Bold inspiring gradient from {primary_color} to {secondary_color}, corporate modern style, forward-looking atmosphere, no text",
    },
    ThemeStyle.CREATIVE: {
        "title": "Vibrant abstract design with {primary_color} and {secondary_color}, dynamic flowing shapes, modern creative style, no text",
        "content_bullets": "Artistic background with {primary_color} accents, creative modern design, organic flowing elements, no text",
        "content_two_column": "Creative split design, {primary_color} geometric shapes on one side, {secondary_color} accents, modern artistic, no text",
        "conclusion": "Energetic creative design with bold {primary_color}, inspiring modern aesthetic, dynamic composition, no text",
    },
    ThemeStyle.MINIMALIST: {
        "title": "Ultra clean minimalist background, subtle {primary_color} tint, pure simple design, lots of negative space, no text",
        "content_bullets": "Minimalist soft {primary_color} background, extremely clean, subtle gradient, zen simplicity, no text",
        "content_two_column": "Minimalist split, subtle {primary_color} wash on left, clean neutral on right, pure simplicity, no text",
        "conclusion": "Minimalist elegant conclusion background, soft {primary_color} undertones, clean and refined, no text",
    },
}

CONTEXT_MODIFIERS = {
    "business": "professional business atmosphere, subtle corporate elements",
    "technology": "tech-inspired subtle digital elements, modern sleek feel",
    "finance": "subtle financial charts motif, professional trustworthy",
    "marketing": "creative vibrant energy, engaging visual appeal",
    "education": "clean academic feel, knowledge-inspired subtle elements",
    "healthcare": "clean medical professional feel, trustworthy calming",
    "sales": "growth-oriented subtle upward elements, energetic professional",
    "default": "versatile professional background, clean modern aesthetic",
}


def generate_background_prompt(
    slide_type: str,
    theme_style: ThemeStyle,
    primary_color: str,
    secondary_color: str,
    context: str = "default",
) -> str:
    base_template = BACKGROUND_TEMPLATES.get(
        theme_style, BACKGROUND_TEMPLATES[ThemeStyle.CORPORATE]
    )
    base_prompt = base_template.get(slide_type, base_template["content_bullets"])

    base_prompt = base_prompt.format(
        primary_color=primary_color,
        secondary_color=secondary_color,
    )

    context_modifier = CONTEXT_MODIFIERS.get(context, CONTEXT_MODIFIERS["default"])

    return f"{base_prompt}, {context_modifier}, high resolution 16:9 aspect ratio"
