"""Regression checks for legacy GIF compatibility and shared pad previews."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from smx_animation import encode_gif, read_gif, write_preview


SIZE = (23, 24)
RED = (170, 20, 10)
BLUE = (15, 30, 190)


def gif_bytes(color, *, interlace):
    frame = Image.new("P", SIZE)
    frame.putpalette([0, 0, 0, *RED, *BLUE] + [0] * 759)
    frame.putpixel((0, 0), color)
    data = BytesIO()
    frame.save(data, format="GIF", duration=80, interlace=interlace, optimize=False)
    return data.getvalue()


class InterlaceTests(unittest.TestCase):
    def test_first_interlaced_frame_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"Frame 1 is interlaced"):
            read_gif(BytesIO(gif_bytes(1, interlace=True)))

    def test_later_interlaced_frame_is_rejected(self):
        first = gif_bytes(1, interlace=False)
        second = gif_bytes(2, interlace=True)
        # Join the image blocks from two valid GIFs with the same global palette.
        first_block = 13 + 3 * (2 << (second[10] & 7))
        data = first[:-1] + second[first_block:]
        with Image.open(BytesIO(data)) as gif:
            self.assertEqual(gif.n_frames, 2)
        with self.assertRaisesRegex(ValueError, r"Frame 2 is interlaced"):
            read_gif(BytesIO(data))

    def test_single_frame_encoder_writes_sequential_rows(self):
        frame = Image.new("RGBA", SIZE)
        frame.putpixel((0, 0), (*RED, 255))
        frame.putpixel((0, 23), (255, 255, 255, 255))
        frames, delays, loop = read_gif(BytesIO(encode_gif([frame], [160], 0)))
        self.assertEqual(delays, [160])
        self.assertEqual(loop, 0)
        self.assertEqual(frames[0].tobytes(), frame.tobytes())


class PreviewTests(unittest.TestCase):
    def test_both_layouts_keep_colors_timing_and_orientation(self):
        for size in ((23, 24), (14, 15)):
            with self.subTest(size=size), TemporaryDirectory() as folder:
                first = Image.new("RGBA", size)
                first.putpixel((0, 0), (*RED, 255))
                first.putpixel((size[0] - 1, size[1] - 2), (*BLUE, 255))
                second = first.copy()
                second.putpixel((0, 0), (0, 0, 0, 0))
                for rotated in (False, True):
                    path = Path(folder) / f"preview-{rotated}.gif"
                    write_preview(path, [first, second], [80, 130], 2, rotate_180=rotated)
                    red_position, blue_position = (26, 26), (298, 298)
                    if rotated:
                        red_position, blue_position = (297, 297), (25, 25)
                    with Image.open(path) as gif:
                        self.assertEqual(gif.n_frames, 2)
                        self.assertEqual(gif.info["loop"], 2)
                        self.assertEqual(gif.info["duration"], 80)
                        self.assertEqual(gif.convert("RGB").getpixel(red_position), RED)
                        self.assertEqual(gif.convert("RGB").getpixel(blue_position), BLUE)
                        gif.seek(1)
                        self.assertEqual(gif.info["duration"], 130)
                        self.assertEqual(gif.convert("RGB").getpixel(red_position), (0, 0, 0))

    def test_marker_only_frames_keep_their_display_time(self):
        first = Image.new("RGBA", SIZE)
        second = first.copy()
        second.putpixel((0, 23), (255, 255, 255, 255))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "preview.gif"
            write_preview(path, [first, second], [80, 130], None)
            with Image.open(path) as gif:
                self.assertEqual(gif.n_frames, 1)
                self.assertEqual(gif.info["duration"], 210)
                self.assertIsNone(gif.info.get("loop"))


if __name__ == "__main__":
    unittest.main()
