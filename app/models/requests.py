from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class SlideType(str, Enum):
    TITLE = "title"
    CONTENT_BULLETS = "content_bullets"
    CONTENT_TWO_COLUMN = "content_two_column"
    CONCLUSION = "conclusion"


class ThemeStyle(str, Enum):
    CORPORATE = "corporate"
    CREATIVE = "creative"
    MINIMALIST = "minimalist"


class ThemeConfig(BaseModel):
    primary_color: str = Field(
        default="#1E3A5F", description="Primary brand color (hex)"
    )
    secondary_color: str = Field(
        default="#4A90D9", description="Secondary brand color (hex)"
    )
    accent_color: str = Field(
        default="#F5A623", description="Accent color for highlights"
    )
    font_family: str = Field(default="Arial", description="Font family name")
    style: ThemeStyle = Field(
        default=ThemeStyle.CORPORATE, description="Visual style theme"
    )


class GenerateRequest(BaseModel):
    topic: str = Field(..., description="Main topic/title for the presentation")
    markdown_content: str = Field(..., description="Markdown formatted content")
    images: Optional[list[str]] = Field(
        default=None, description="List of image URLs to include"
    )
    slide_count: int = Field(
        default=5, ge=2, le=50, description="Number of slides to generate"
    )
    theme: ThemeConfig = Field(
        default_factory=ThemeConfig, description="Theme configuration"
    )
    language: str = Field(default="en", description="Output language code")


class SlideSummary(BaseModel):
    number: int
    title: str
    type: SlideType


class GenerateResponse(BaseModel):
    pptx_url: str
    slides: list[SlideSummary]
    generation_time_seconds: float


class HealthResponse(BaseModel):
    status: str
    llm_connected: bool
    image_gen_connected: bool
