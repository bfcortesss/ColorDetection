from io import BytesIO
from unittest import TestCase

from PIL import Image

from palette import MAX_BYTES, extract_palette, load_image


class PaletteTests(TestCase):
    def test_counts_pixels_and_sorts_by_coverage(self):
        image = Image.new("RGB", (40, 20), (0, 0, 255))
        image.paste((255, 0, 0), (0, 0, 30, 20))
        dominant, secondary = extract_palette(image, 2)
        self.assertEqual(dominant.percentage, 75)
        self.assertEqual(secondary.percentage, 25)
        self.assertEqual(dominant.hex_code[1:3], "FF")
        self.assertGreater(int(secondary.hex_code[-2:], 16), 245)

    def test_handles_single_color(self):
        image = Image.new("RGB", (40, 20), "white")
        swatches = extract_palette(image, 8)
        self.assertEqual(len(swatches), 1)
        self.assertEqual(swatches[0].percentage, 100)

    def test_seeded_sampling_is_repeatable(self):
        image = Image.new("RGB", (150, 100), "red")
        image.paste("blue", (80, 0, 150, 100))
        self.assertEqual(extract_palette(image, 5), extract_palette(image, 5))

    def test_reads_upload_and_composites_transparent_pixels(self):
        image = Image.new("RGBA", (4, 3), (8, 9, 10, 0))
        encoded = BytesIO()
        image.save(encoded, format="PNG")
        opened = load_image(encoded.getvalue())
        self.assertEqual(opened.size, (4, 3))
        self.assertEqual(opened.getpixel((0, 0)), (255, 255, 255))

    def test_refuses_invalid_and_oversized_uploads(self):
        with self.assertRaisesRegex(ValueError, "Could not read"):
            load_image(b"not an image")
        with self.assertRaisesRegex(ValueError, "under 8 MB"):
            load_image(b"a" * (MAX_BYTES + 1))
        encoded = BytesIO()
        Image.new("1", (2_001, 2_000)).save(encoded, format="PNG")
        with self.assertRaisesRegex(ValueError, "4 million"):
            load_image(encoded.getvalue())
