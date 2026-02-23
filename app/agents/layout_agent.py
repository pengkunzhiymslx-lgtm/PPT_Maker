import json
from app.services.llm_client import llm_client
from app.models.slide_spec import SlideContent, LayoutSpec, TextBox, Shape, SlideType
from app.models.requests import ThemeConfig, ThemeStyle
from app.templates.background_prompts import generate_background_prompt


LAYOUT_SYSTEM_PROMPT = """You are an expert presentation layout designer. Design the visual layout for each slide.

Given slide content and theme configuration, output a JSON layout specification for each slide.

Output ONLY valid JSON matching this structure:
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
          "content": "Title text here",
          "font_size": 44,
          "font_bold": true,
          "font_color": "#FFFFFF",
          "alignment": "center"
        }
      ],
      "shapes": [
        {
          "type": "rectangle",
          "x": 0,
          "y": 0,
          "width": 10,
          "height": 1.2,
          "fill_color": "#1E3A5F",
          "opacity": 0.9
        }
      ]
    }
  ]
}

Layout guidelines by slide type:
- TITLE: Large centered title (y=2.5, h=1.5), subtitle below (y=4.0, h=0.8), centered alignment
- CONTENT_BULLETS: Title at top (y=0.3, h=0.8), bullets below (y=1.3, h=4.5), left aligned
- CONTENT_TWO_COLUMN: Title top, left column (x=0.5, w=4.5), right column (x=5.5, w=4.5)
- CONCLUSION: Large centered title, key points below, centered or left aligned

Coordinates are in inches, slide size is 10" x 7.5" (16:9).
Leave 0.5" margins on edges.
Use theme colors for shapes and text."""


class LayoutAgent:
    def __init__(self):
        self.client = llm_client

    def design_layouts(
        self,
        slides: list[SlideContent],
        theme: ThemeConfig,
        topic_context: str = "default",
    ) -> list[LayoutSpec]:
        user_prompt = self._build_user_prompt(slides, theme)

        response = self.client.generate(
            system_prompt=LAYOUT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.5,
        )

        layouts = self._parse_response(response, slides, theme, topic_context)
        return layouts

    def _build_user_prompt(self, slides: list[SlideContent], theme: ThemeConfig) -> str:
        slides_json = json.dumps(
            [
                {
                    "slide_number": s.slide_number,
                    "slide_type": s.slide_type.value,
                    "title": s.title,
                    "subtitle": s.subtitle,
                    "bullets": s.bullets,
                    "left_column": s.left_column,
                    "right_column": s.right_column,
                }
                for s in slides
            ],
            indent=2,
        )

        return f"""Theme Configuration:
- Primary Color: {theme.primary_color}
- Secondary Color: {theme.secondary_color}
- Accent Color: {theme.accent_color}
- Font Family: {theme.font_family}
- Style: {theme.style.value}

Slides to design:
{slides_json}"""

    def _parse_response(
        self,
        response: str,
        slides: list[SlideContent],
        theme: ThemeConfig,
        topic_context: str,
    ) -> list[LayoutSpec]:
        try:
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            json_str = response[json_start:json_end]

            data = json.loads(json_str)
            layouts = []

            for i, layout_data in enumerate(data.get("layouts", [])):
                slide = slides[i] if i < len(slides) else slides[-1]

                background_prompt = generate_background_prompt(
                    slide_type=slide.slide_type.value,
                    theme_style=theme.style,
                    primary_color=theme.primary_color,
                    secondary_color=theme.secondary_color,
                    context=topic_context,
                )

                text_boxes = []
                for tb_data in layout_data.get("text_boxes", []):
                    tb = TextBox(
                        x=tb_data["x"],
                        y=tb_data["y"],
                        width=tb_data["width"],
                        height=tb_data["height"],
                        content=tb_data.get("content", ""),
                        font_size=tb_data.get("font_size", 18),
                        font_bold=tb_data.get("font_bold", False),
                        font_color=tb_data.get("font_color", "#000000"),
                        alignment=tb_data.get("alignment", "left"),
                    )
                    text_boxes.append(tb)

                shapes = []
                for shape_data in layout_data.get("shapes", []):
                    shape = Shape(
                        type=shape_data["type"],
                        x=shape_data["x"],
                        y=shape_data["y"],
                        width=shape_data["width"],
                        height=shape_data["height"],
                        fill_color=shape_data.get("fill_color"),
                        line_color=shape_data.get("line_color"),
                        opacity=shape_data.get("opacity", 1.0),
                    )
                    shapes.append(shape)

                layout = LayoutSpec(
                    slide_number=layout_data["slide_number"],
                    background_prompt=background_prompt,
                    background_image_url=slide.image_url,
                    background_fallback_color=theme.primary_color,
                    text_boxes=text_boxes,
                    shapes=shapes,
                )
                layouts.append(layout)

            return layouts

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            raise ValueError(
                f"Failed to parse layout response: {e}\nResponse: {response}"
            )


layout_agent = LayoutAgent()
