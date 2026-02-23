from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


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
    fill_color: Optional[str] = None
    line_color: Optional[str] = None
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)


class SlideContent(BaseModel):
    slide_number: int
    slide_type: SlideType
    title: str
    subtitle: Optional[str] = None
    bullets: Optional[list[str]] = None
    left_column: Optional[list[str]] = None
    right_column: Optional[list[str]] = None
    image_url: Optional[str] = None
    speaker_notes: Optional[str] = None


class LayoutSpec(BaseModel):
    slide_number: int
    background_prompt: str
    background_image_url: Optional[str] = None
    background_fallback_color: str = "#FFFFFF"
    text_boxes: list[TextBox]
    shapes: list[Shape] = Field(default_factory=list)
