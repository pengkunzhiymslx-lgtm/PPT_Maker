import io
from typing import Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RgbColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import httpx

from app.models.slide_spec import LayoutSpec, TextBox, Shape
from app.models.requests import ThemeConfig


class PPTXBuilder:
    def __init__(self):
        self.slide_width = Inches(10)
        self.slide_height = Inches(7.5)

    def build(
        self,
        layouts: list[LayoutSpec],
        theme: ThemeConfig,
        background_images: Optional[dict[int, bytes]] = None,
    ) -> bytes:
        prs = Presentation()
        prs.slide_width = self.slide_width
        prs.slide_height = self.slide_height

        blank_layout = prs.slide_layouts[6]

        for layout in layouts:
            slide = prs.slides.add_slide(blank_layout)

            bg_image = (
                background_images.get(layout.slide_number)
                if background_images
                else None
            )
            if bg_image:
                self._add_background_image(slide, bg_image)
            else:
                self._add_background_color(slide, layout.background_fallback_color)

            for shape in layout.shapes:
                self._add_shape(slide, shape)

            for text_box in layout.text_boxes:
                self._add_text_box(slide, text_box, theme)

        buffer = io.BytesIO()
        prs.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    def _add_background_image(self, slide, image_bytes: bytes):
        image_stream = io.BytesIO(image_bytes)
        slide.shapes.add_picture(
            image_stream,
            Inches(0),
            Inches(0),
            width=self.slide_width,
            height=self.slide_height,
        )

    def _add_background_color(self, slide, color_hex: str):
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0),
            Inches(0),
            self.slide_width,
            self.slide_height,
        )
        background.fill.solid()
        background.fill.fore_color.rgb = self._hex_to_rgb(color_hex)
        background.line.fill.background()

        spTree = slide.shapes._spTree
        sp = background._element
        spTree.remove(sp)
        spTree.insert(2, sp)

    def _add_shape(self, slide, shape: Shape):
        if shape.type == "rectangle":
            mso_shape = MSO_SHAPE.RECTANGLE
        elif shape.type == "circle":
            mso_shape = MSO_SHAPE.OVAL
        elif shape.type == "line":
            mso_shape = MSO_SHAPE.RECTANGLE
        else:
            mso_shape = MSO_SHAPE.RECTANGLE

        shape_obj = slide.shapes.add_shape(
            mso_shape,
            Inches(shape.x),
            Inches(shape.y),
            Inches(shape.width),
            Inches(shape.height),
        )

        if shape.fill_color:
            shape_obj.fill.solid()
            shape_obj.fill.fore_color.rgb = self._hex_to_rgb(shape.fill_color)
        else:
            shape_obj.fill.background()

        if shape.line_color:
            shape_obj.line.color.rgb = self._hex_to_rgb(shape.line_color)
        else:
            shape_obj.line.fill.background()

        if shape.opacity < 1.0:
            pass

    def _add_text_box(self, slide, text_box: TextBox, theme: ThemeConfig):
        txBox = slide.shapes.add_textbox(
            Inches(text_box.x),
            Inches(text_box.y),
            Inches(text_box.width),
            Inches(text_box.height),
        )

        tf = txBox.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = text_box.content
        p.font.size = Pt(text_box.font_size)
        p.font.bold = text_box.font_bold
        p.font.color.rgb = self._hex_to_rgb(text_box.font_color)
        p.font.name = theme.font_family

        if text_box.alignment == "center":
            p.alignment = PP_ALIGN.CENTER
        elif text_box.alignment == "right":
            p.alignment = PP_ALIGN.RIGHT
        else:
            p.alignment = PP_ALIGN.LEFT

    def _hex_to_rgb(self, hex_color: str) -> RgbColor:
        hex_color = hex_color.lstrip("#")
        return RgbColor(
            int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        )


pptx_builder = PPTXBuilder()
