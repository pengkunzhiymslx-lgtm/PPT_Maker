import asyncio
import time
from typing import Optional
import logging

from app.models.requests import GenerateRequest, GenerateResponse, SlideSummary
from app.models.slide_spec import SlideContent, LayoutSpec
from app.agents.content_agent import content_agent
from app.agents.layout_agent import layout_agent
from app.services.image_client import image_client
from app.services.file_client import file_client
from app.services.pptx_builder import pptx_builder

logger = logging.getLogger(__name__)


class ExecutorAgent:
    def __init__(self):
        self.content_agent = content_agent
        self.layout_agent = layout_agent
        self.image_client = image_client
        self.file_client = file_client
        self.pptx_builder = pptx_builder

    async def generate(self, request: GenerateRequest) -> GenerateResponse:
        start_time = time.time()

        slides = self.content_agent.generate_slides(
            topic=request.topic,
            markdown_content=request.markdown_content,
            slide_count=request.slide_count,
            images=request.images,
            language=request.language,
        )
        logger.info(f"Generated {len(slides)} slide contents")

        layouts = self.layout_agent.design_layouts(
            slides=slides,
            theme=request.theme,
            topic_context=self._detect_context(request.topic, request.markdown_content),
        )
        logger.info(f"Designed {len(layouts)} slide layouts")

        background_images = await self._generate_backgrounds(layouts)
        logger.info(f"Generated {len(background_images)} background images")

        pptx_bytes = self.pptx_builder.build(
            layouts=layouts,
            theme=request.theme,
            background_images=background_images,
        )
        logger.info("Built PPTX file")

        filename = request.topic.replace(" ", "_").replace("/", "-").replace("\\", "-")
        pptx_url = await self.file_client.upload_pptx(
            file_content=pptx_bytes,
            filename=filename,
        )
        logger.info(f"Uploaded PPTX to: {pptx_url}")

        generation_time = time.time() - start_time

        return GenerateResponse(
            pptx_url=pptx_url,
            slides=[
                SlideSummary(number=s.slide_number, title=s.title, type=s.slide_type)
                for s in slides
            ],
            generation_time_seconds=round(generation_time, 2),
        )

    async def _generate_backgrounds(
        self, layouts: list[LayoutSpec]
    ) -> dict[int, bytes]:
        tasks = []
        for layout in layouts:
            if not layout.background_image_url:
                tasks.append(
                    self._generate_single_background(
                        layout.slide_number, layout.background_prompt
                    )
                )

        results = await asyncio.gather(*tasks, return_exceptions=True)

        background_images = {}
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                slide_num = layouts[i].slide_number
                logger.warning(
                    f"Background generation failed for slide {slide_num}: {result}"
                )
            elif result is not None:
                slide_num, image_bytes = result
                background_images[slide_num] = image_bytes

        return background_images

    async def _generate_single_background(
        self, slide_number: int, prompt: str
    ) -> Optional[tuple[int, bytes]]:
        try:
            image_bytes = await self.image_client.generate_image(prompt)
            return (slide_number, image_bytes)
        except Exception as e:
            logger.error(f"Failed to generate background for slide {slide_number}: {e}")
            return None

    def _detect_context(self, topic: str, content: str) -> str:
        combined = f"{topic} {content}".lower()

        keywords = {
            "business": ["business", "strategy", "enterprise", "corporate", "company"],
            "technology": ["technology", "software", "digital", "ai", "tech", "it"],
            "finance": ["finance", "revenue", "profit", "budget", "financial", "sales"],
            "marketing": ["marketing", "brand", "campaign", "customer", "audience"],
            "education": ["education", "learning", "training", "course", "workshop"],
            "healthcare": ["healthcare", "medical", "health", "hospital", "patient"],
        }

        for context, words in keywords.items():
            if any(word in combined for word in words):
                return context

        return "default"


executor_agent = ExecutorAgent()
