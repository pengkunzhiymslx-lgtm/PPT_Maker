from enum import Enum

from pydantic import BaseModel, Field


class SlideType(str, Enum):
    TITLE = "title"
    CONTENT_BULLETS = "content_bullets"
    CONTENT_TWO_COLUMN = "content_two_column"
    CONCLUSION = "conclusion"


class TextBox(BaseModel):
    x: float = Field(..., description="Left position in inches")
    y: float = Field(..., description="Top position in inches")
    width: float = Field(..., description="Width in inches")
    height: float = Field(..., description="Height in inches")
    content: str = Field(..., description="Text content")
    font_size: int = Field(default=18, description="Font size in points")
    font_bold: bool = Field(default=False)
    font_color: str = Field(default="#000000")
    alignment: str = Field(default="left")


class Shape(BaseModel):
    type: str = Field(..., description="Shape type: rectangle, circle, line")
    x: float
    y: float
    width: float
    height: float
    fill_color: str | None = None
    line_color: str | None = None
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)


class SlideContent(BaseModel):
    slide_number: int
    slide_type: SlideType
    title: str
    subtitle: str | None = None
    bullets: list[str] | None = None
    left_column: list[str] | None = None
    right_column: list[str] | None = None
    image_url: str | None = None
    speaker_notes: str | None = None


class LayoutSpec(BaseModel):
    slide_number: int
    background_prompt: str
    background_image_url: str | None = None
    background_fallback_color: str = "#FFFFFF"
    text_boxes: list[TextBox]
    shapes: list[Shape] = Field(default_factory=list)
