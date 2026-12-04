"""Validate a StepManiaX LED GIF or tint moving blue highlights without changing timing."""

import argparse
from io import BytesIO
from pathlib import Path
import re

from PIL import Image, ImageSequence


PANELS = dict(zip(
    ("up-left", "up", "up-right", "left", "center", "right", "down-left", "down", "down-right"),
    ((x, y) for y in range(3) for x in range(3)),
))
TRANSPARENT = (0, 0, 0, 0)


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


def read_gif(source):
    with Image.open(source) as gif:
        if gif.format != "GIF":
            raise ValueError("Expected a GIF file")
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
        duration=durations, transparency=0, optimize=False, disposal=2, **options,
    )
    stream.seek(0)
    decoded, actual_durations, actual_loop = read_gif(stream)
    if actual_durations != durations or actual_loop != loop:
        raise ValueError("Encoding changed frame timing or loop metadata")
    for before, after in zip(pixels, decoded):
        if before != visible_pixels(after):
            raise ValueError("Encoding changed visible pixels or the hardware loop marker")
    return stream.getvalue()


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
    tint = commands.add_parser("recolor")
    tint.add_argument("source", type=Path)
    tint.add_argument("output", type=Path)
    tint.add_argument("--panel", action="append", choices=PANELS, required=True)
    tint.add_argument("--accent", required=True, metavar="#RRGGBB")
    tint.add_argument("--minimum-blue", type=int, default=145)
    args = parser.parse_args()

    try:
        frames, durations, loop = read_gif(args.source)
        if args.action == "recolor":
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
