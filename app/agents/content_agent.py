import json
from typing import Optional
from app.services.llm_client import llm_client
from app.models.slide_spec import SlideContent, SlideType


CONTENT_SYSTEM_PROMPT = """You are an expert presentation content designer. Your task is to transform markdown content into structured slide content.

Given markdown content and a target slide count, you must:
1. Parse and understand the markdown structure
2. Distribute content across the specified number of slides
3. Assign appropriate slide types:
   - "title" for the opening slide (only 1)
   - "content_bullets" for standard content with bullet points
   - "content_two_column" for comparison or parallel content
   - "conclusion" for the final slide with key takeaways

Output ONLY valid JSON matching this structure:
{
  "slides": [
    {
      "slide_number": 1,
      "slide_type": "title",
      "title": "Main Presentation Title",
      "subtitle": "Optional subtitle",
      "bullets": null,
      "left_column": null,
      "right_column": null,
      "image_url": null,
      "speaker_notes": "Optional notes"
    }
  ]
}

Rules:
- First slide MUST be type "title"
- Last slide SHOULD be type "conclusion"
- Distribute content evenly across slides
- Extract key points into bullets (max 5-6 per slide)
- Keep titles concise (3-7 words)
- Preserve important details from source content"""


class ContentAgent:
    def __init__(self):
        self.client = llm_client

    def generate_slides(
        self,
        topic: str,
        markdown_content: str,
        slide_count: int,
        images: Optional[list[str]] = None,
        language: str = "en",
    ) -> list[SlideContent]:
        user_prompt = self._build_user_prompt(
            topic, markdown_content, slide_count, images, language
        )

        response = self.client.generate(
            system_prompt=CONTENT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.7,
        )

        slides = self._parse_response(response)
        return slides

    def _build_user_prompt(
        self,
        topic: str,
        markdown_content: str,
        slide_count: int,
        images: Optional[list[str]],
        language: str,
    ) -> str:
        prompt_parts = [
            f"Topic: {topic}",
            f"Target slide count: {slide_count}",
            f"Output language: {language}",
            "",
            "Markdown Content:",
            "```markdown",
            markdown_content,
            "```",
        ]

        if images:
            prompt_parts.append("")
            prompt_parts.append(
                "Available images (use image_url field if appropriate):"
            )
            for i, img_url in enumerate(images[:5], 1):
                prompt_parts.append(f"  {i}. {img_url}")

        return "\n".join(prompt_parts)

    def _parse_response(self, response: str) -> list[SlideContent]:
        try:
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            json_str = response[json_start:json_end]

            data = json.loads(json_str)
            slides = []

            for slide_data in data.get("slides", []):
                slide = SlideContent(
                    slide_number=slide_data["slide_number"],
                    slide_type=SlideType(slide_data["slide_type"]),
                    title=slide_data["title"],
                    subtitle=slide_data.get("subtitle"),
                    bullets=slide_data.get("bullets"),
                    left_column=slide_data.get("left_column"),
                    right_column=slide_data.get("right_column"),
                    image_url=slide_data.get("image_url"),
                    speaker_notes=slide_data.get("speaker_notes"),
                )
                slides.append(slide)

            return slides

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            raise ValueError(f"Failed to parse LLM response: {e}\nResponse: {response}")


content_agent = ContentAgent()
