from app.models.slide_spec import LayoutSpec, Shape, TextBox
from app.services.pptx_builder import PPTXBuilder


class TestPPTXBuilder:
    def test_hex_to_rgb(self):
        builder = PPTXBuilder()
        rgb = builder._hex_to_rgb("#1E3A5F")
        assert rgb[0] == 0x1E
        assert rgb[1] == 0x3A
        assert rgb[2] == 0x5F

    def test_hex_to_rgb_no_hash(self):
        builder = PPTXBuilder()
        rgb = builder._hex_to_rgb("FFFFFF")
        assert rgb[0] == 255
        assert rgb[1] == 255
        assert rgb[2] == 255

    def test_build_creates_presentation(self, sample_theme):
        builder = PPTXBuilder()
        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[
                    TextBox(
                        x=0.5,
                        y=2.5,
                        width=9.0,
                        height=1.5,
                        content="Test Title",
                        font_size=44,
                        font_bold=True,
                    )
                ],
                shapes=[],
            )
        ]

        result = builder.build(layouts, sample_theme)
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_build_with_background_image(self, sample_theme):
        builder = PPTXBuilder()
        fake_image = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
            b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
        )

        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[],
                shapes=[],
            )
        ]

        result = builder.build(layouts, sample_theme, {1: fake_image})
        assert isinstance(result, bytes)

    def test_build_with_shapes(self, sample_theme):
        builder = PPTXBuilder()
        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[],
                shapes=[
                    Shape(
                        type="rectangle",
                        x=0,
                        y=0,
                        width=10,
                        height=1,
                        fill_color="#1E3A5F",
                    )
                ],
            )
        ]

        result = builder.build(layouts, sample_theme)
        assert isinstance(result, bytes)

    def test_build_multiple_slides(self, sample_theme):
        builder = PPTXBuilder()
        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[TextBox(x=0.5, y=2.5, width=9, height=1.5, content="T1")],
                shapes=[],
            ),
            LayoutSpec(
                slide_number=2,
                background_prompt="test",
                text_boxes=[TextBox(x=0.5, y=1, width=9, height=5, content="T2")],
                shapes=[],
            ),
        ]

        result = builder.build(layouts, sample_theme)
        assert isinstance(result, bytes)

    def test_text_alignment(self, sample_theme):
        builder = PPTXBuilder()

        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[
                    TextBox(
                        x=0, y=0, width=10, height=1, content="Left", alignment="left"
                    ),
                    TextBox(
                        x=0,
                        y=1,
                        width=10,
                        height=1,
                        content="Center",
                        alignment="center",
                    ),
                    TextBox(
                        x=0, y=2, width=10, height=1, content="Right", alignment="right"
                    ),
                ],
                shapes=[],
            )
        ]

        result = builder.build(layouts, sample_theme)
        assert isinstance(result, bytes)

    def test_shape_types(self, sample_theme):
        builder = PPTXBuilder()
        layouts = [
            LayoutSpec(
                slide_number=1,
                background_prompt="test",
                text_boxes=[],
                shapes=[
                    Shape(type="rectangle", x=0, y=0, width=1, height=1),
                    Shape(type="circle", x=1, y=0, width=1, height=1),
                ],
            )
        ]

        result = builder.build(layouts, sample_theme)
        assert isinstance(result, bytes)
