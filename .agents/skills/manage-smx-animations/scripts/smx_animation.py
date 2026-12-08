"""Validate, preview, or recolor a StepManiaX LED GIF."""

import argparse
from contextlib import nullcontext
from io import BytesIO
from itertools import groupby
from os import PathLike
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageSequence


PANELS = dict(zip(
    ("up-left", "up", "up-right", "left", "center", "right", "down-left", "down", "down-right"),
    ((x, y) for y in range(3) for x in range(3)),
))
TRANSPARENT = (0, 0, 0, 0)
PANEL_SIZE = 108
# The LEDs occupy about half of each panel on the photographed Gen4 stage.
LED_SPAN = 56
PREVIEW_SIZE = (3 * PANEL_SIZE,) * 2
PREVIEW_BACKGROUND = (0, 0, 0)
PANEL_SURFACE = (7, 7, 10)
PANEL_OUTLINE = (50, 50, 59)


def layout(size):
    if size == (23, 24):
        return 8, [(x, y) for y in range(7) for x in range(7) if x % 2 == y % 2]
    if size == (14, 15):
        return 5, [(x, y) for y in range(4) for x in range(4)]
    raise ValueError("Expected a 23×24 (25 LED) or 14×15 (16 LED) GIF")


def led_positions(size, panel):
    stride, offsets = layout(size)
    px, py = PANELS[panel]
    return [(px * stride + x, py * stride + y) for x, y in offsets]


def normalize_pixel(pixel):
    return pixel if pixel[3] else TRANSPARENT


def visible_pixels(image):
    pixels = iter(image.tobytes())
    return [normalize_pixel(pixel) for pixel in zip(pixels, pixels, pixels, pixels)]


def skip_color_table(stream, flags):
    if flags & 0x80:
        stream.seek(6 << (flags & 7), 1)


def check_interlace(stream):
    """Inspect each GIF image descriptor before the general-purpose decoder."""
    stream.seek(0)
    header = stream.read(13)
    if len(header) != 13 or header[:6] not in (b"GIF87a", b"GIF89a"):
        raise ValueError("Expected a GIF file")
    skip_color_table(stream, header[10])

    frame = 0
    while True:
        block = stream.read(1)
        if block == b";":
            return
        if block == b",":
            descriptor = stream.read(9)
            if len(descriptor) != 9:
                raise ValueError("Truncated GIF image descriptor")
            frame += 1
            flags = descriptor[8]
            if flags & 0x40:
                raise ValueError(
                    f"Frame {frame} is interlaced. Re-export without interlacing for SMXConfig."
                )
            skip_color_table(stream, flags)
            stream.read(1)  # LZW minimum code size
        elif block == b"!":
            stream.read(1)  # Extension label
        else:
            raise ValueError("Invalid or truncated GIF block")

        # Both image data and extensions end with a zero-length sub-block.
        while True:
            length = stream.read(1)
            if length == b"\0":
                break
            if not length or len(stream.read(length[0])) != length[0]:
                raise ValueError("Truncated GIF data")


def read_gif(source):
    source_file = open(source, "rb") if isinstance(source, (str, bytes, PathLike)) else nullcontext(source)
    with source_file as stream:
        check_interlace(stream)
        with Image.open(stream) as gif:
            size = gif.size
            layout(size)
            if not 1 <= gif.n_frames <= 32:
                raise ValueError("Expected 1–32 frames for one idle or pressed animation")
            loop = gif.info.get("loop")
            frames, durations = [], []
            for frame in ImageSequence.Iterator(gif):
                duration = frame.info.get("duration", 0)
                if not 0 < duration <= 8500:
                    raise ValueError("Frame delays must be positive and fit in 255 hardware ticks")
                durations.append(duration)
                frames.append(frame.convert("RGBA"))

    for panel in PANELS:
        palette = set()
        for frame in frames:
            for position in led_positions(size, panel):
                pixel = frame.getpixel(position)
                if pixel[3]:
                    palette.add(pixel[:3])
        if len(palette) > 15:
            raise ValueError(f"{panel} uses {len(palette)} opaque colors, above the 15-color limit")
    return frames, durations, loop


def encode_gif(frames, durations, loop):
    pixels = [visible_pixels(frame) for frame in frames]
    colors = [TRANSPARENT] + sorted(set().union(*map(set, pixels)) - {TRANSPARENT})
    if len(colors) > 256:
        raise ValueError("The output exceeds the GIF palette limit")
    indices = {pixel: index for index, pixel in enumerate(colors)}
    palette = [channel for rgb in colors for channel in rgb[:3]]
    palette += [0] * (768 - len(palette))
    indexed_frames = []
    for frame_pixels in pixels:
        indexed = Image.new("P", frames[0].size)
        indexed.putdata([indices[pixel] for pixel in frame_pixels])
        indexed.putpalette(palette)
        indexed_frames.append(indexed)
    stream = BytesIO()
    options = {"loop": loop} if loop is not None else {}
    indexed_frames[0].save(
        stream, format="GIF", save_all=True, append_images=indexed_frames[1:],
        duration=durations, transparency=0, interlace=False, optimize=False, disposal=2, **options,
    )
    stream.seek(0)
    decoded, actual_durations, actual_loop = read_gif(stream)
    if actual_durations != durations or actual_loop != loop:
        raise ValueError("Encoding changed frame timing or loop metadata")
    for before, after in zip(pixels, decoded):
        if before != visible_pixels(after):
            raise ValueError("Encoding changed visible pixels or the hardware loop marker")
    return stream.getvalue()


def frame_timeline(pixels, durations):
    """Combine adjacent copies of the same visible state."""
    return [(state, sum(delay for _, delay in group))
            for state, group in groupby(zip(pixels, durations), key=lambda item: item[0])]


def preview_positions(size, rotate_180):
    stride, offsets = layout(size)
    extent = stride - 2
    for px, py in PANELS.values():
        for x, y in offsets:
            u = px * PANEL_SIZE + PANEL_SIZE // 2 + round((x / extent - 0.5) * LED_SPAN)
            v = py * PANEL_SIZE + PANEL_SIZE // 2 + round((y / extent - 0.5) * LED_SPAN)
            if rotate_180:
                u, v = PREVIEW_SIZE[0] - 1 - u, PREVIEW_SIZE[1] - 1 - v
            yield (px * stride + x, py * stride + y), (u, v)


def preview_color(pixel):
    return pixel[:3] if pixel[3] else (0, 0, 0)


def write_preview(path, frames, durations, loop, *, rotate_180=False):
    """Render decoded device frames as an enlarged GIF with physical panel gaps."""
    positions = list(preview_positions(frames[0].size, rotate_180))
    colors = {PREVIEW_BACKGROUND, PANEL_SURFACE, PANEL_OUTLINE}
    colors.update(preview_color(frame.getpixel(point)) for frame in frames for point, _ in positions)
    indices = {color: index for index, color in enumerate(sorted(colors))}
    palette = [channel for color in indices for channel in color]
    palette += [0] * (768 - len(palette))
    background = Image.new("P", PREVIEW_SIZE, indices[PREVIEW_BACKGROUND])
    background.putpalette(palette)
    draw = ImageDraw.Draw(background)
    for px, py in PANELS.values():
        left, top = px * PANEL_SIZE, py * PANEL_SIZE
        draw.rounded_rectangle((left + 3, top + 3, left + PANEL_SIZE - 4, top + PANEL_SIZE - 4),
                               radius=7, fill=indices[PANEL_SURFACE], outline=indices[PANEL_OUTLINE])

    previews = []
    for frame in frames:
        preview = background.copy()
        draw = ImageDraw.Draw(preview)
        for point, (u, v) in positions:
            color = preview_color(frame.getpixel(point))
            draw.ellipse((u - 4, v - 4, u + 4, v + 4), fill=indices[color])
        previews.append(preview)

    stream = BytesIO()
    options = {"loop": loop} if loop is not None else {}
    previews[0].save(stream, format="GIF", save_all=True, append_images=previews[1:],
                     duration=durations, disposal=1, interlace=False, optimize=False, **options)
    expected = frame_timeline((frame.convert("RGB").tobytes() for frame in previews), durations)
    with Image.open(stream) as result:
        actual = [(frame.convert("RGB").tobytes(), frame.info.get("duration", 0))
                  for frame in ImageSequence.Iterator(result)]
        if actual != expected or result.info.get("loop") != loop:
            raise ValueError("Encoding changed the preview pixels, frame timing, or loop")
    with path.open("xb") as handle:
        handle.write(stream.getvalue())


def recolor(frames, panels, accent, minimum_blue):
    positions = [position for panel in panels for position in led_positions(frames[0].size, panel)]
    for frame in frames:
        for position in positions:
            red, green, blue, alpha = frame.getpixel(position)
            if alpha and red == green == 0 and blue >= minimum_blue:
                weight = (blue - minimum_blue + 1) / (256 - minimum_blue)
                rgb = tuple(round(old * (1 - weight) + new * weight)
                            for old, new in zip((red, green, blue), accent))
                frame.putpixel(position, (*rgb, alpha))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("source", type=Path)
    preview = commands.add_parser("preview", help="Render a device GIF on the physical panel layout")
    preview.add_argument("source", type=Path)
    preview.add_argument("output", type=Path)
    preview.add_argument("--rotate-180", action="store_true", help="Rotate the preview only")
    tint = commands.add_parser("recolor")
    tint.add_argument("source", type=Path)
    tint.add_argument("output", type=Path)
    tint.add_argument("--panel", action="append", choices=PANELS, required=True)
    tint.add_argument("--accent", required=True, metavar="#RRGGBB")
    tint.add_argument("--minimum-blue", type=int, default=145)
    args = parser.parse_args()

    try:
        frames, durations, loop = read_gif(args.source)
        if args.action == "preview":
            write_preview(args.output, frames, durations, loop, rotate_180=args.rotate_180)
            print(f"Wrote {PREVIEW_SIZE[0]}×{PREVIEW_SIZE[1]} preview to {args.output}")
        elif args.action == "recolor":
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", args.accent) or not 1 <= args.minimum_blue <= 255:
                raise ValueError("Provide a #RRGGBB accent and a minimum blue value of 1–255")
            accent = bytes.fromhex(args.accent[1:])
            recolor(frames, dict.fromkeys(args.panel), accent, args.minimum_blue)
            output = encode_gif(frames, durations, loop)
            with args.output.open("xb") as handle:
                handle.write(output)
        print(f"Validated {len(frames)} frames at {frames[0].width}×{frames[0].height}, {sum(durations)} ms in the GIF")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
