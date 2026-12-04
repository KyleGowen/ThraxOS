"""Create a center-out starburst loop for a 25-LED StepManiaX pad."""

import argparse
from io import BytesIO
from itertools import groupby
from math import cos, exp, hypot, pi
from pathlib import Path
import re

from PIL import Image, ImageDraw

from smx_animation import PANELS, layout, read_gif


SIZE = (23, 24)
CARDINALS = ("up", "left", "right", "down")
# Sample the 1.58-second loop at 24 phases with GIF's 10 ms delay resolution.
DELAYS = [60 if (i + 1) * 10 // 24 > i * 10 // 24 else 70 for i in range(24)]


def rgb(value):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise argparse.ArgumentTypeError("expected a #RRGGBB color")
    return tuple(bytes.fromhex(value[1:]))


def make_frames(base, pulse, accent, accent_panels):
    stride, leds = layout(SIZE)
    colors = [(0, 0, 0), base]
    for peak in (pulse, accent):
        for level in range(1, 12):
            colors.append(tuple(round(low + (high - low) * level / 11)
                                for low, high in zip(base, peak)))
    palette = [channel for color in colors for channel in color]
    palette += [0] * (768 - len(palette))

    frames = []
    for phase in range(len(DELAYS)):
        radius = phase * 5.55 / 22
        fade = (1 + cos(pi * min(1, max(0, (radius - 4) / 1.6)))) / 2
        frame = Image.new("P", SIZE)
        frame.putpalette(palette)
        for panel, (px, py) in PANELS.items():
            ramp = 11 if panel in accent_panels else 0
            for x, y in leds:
                distance = hypot(x - 3, y - 3)
                strength = fade * exp(-((distance - radius) / 0.70) ** 2)
                level = round(strength * 11)
                index = 1 + ramp + level if level else 1
                frame.putpixel((px * stride + x, py * stride + y), index)
        frames.append(frame)
    return frames


def encode(frames):
    stream = BytesIO()
    frames[0].save(stream, format="GIF", save_all=True, append_images=frames[1:],
                   duration=DELAYS, loop=0, disposal=1, optimize=False)
    stream.seek(0)
    decoded, delays, loop = read_gif(stream)

    # Pillow can merge adjacent identical images. Verify the displayed timeline.
    expected = [(pixels, sum(delay for _, delay in group))
                for pixels, group in groupby(zip(
                    (frame.convert("RGBA").tobytes() for frame in frames), DELAYS,
                ), key=lambda item: item[0])]
    actual = [(frame.tobytes(), delay) for frame, delay in zip(decoded, delays)]
    if actual != expected or loop != 0:
        raise ValueError("Encoding changed the starburst frames or timing")
    return stream.getvalue(), decoded, delays


def write_preview(path, frames, delays):
    stride, leds = layout(SIZE)
    previews = []
    for frame in frames:
        preview = Image.new("RGB", (324, 324), (9, 12, 23))
        draw = ImageDraw.Draw(preview)
        for px, py in PANELS.values():
            left, top = px * 108 + 4, py * 108 + 4
            draw.rounded_rectangle((left, top, left + 100, top + 100), radius=9,
                                   fill=(14, 18, 33), outline=(44, 54, 75), width=2)
            for x, y in leds:
                u, v = left + 14 + x * 12, top + 14 + y * 12
                color = frame.getpixel((px * stride + x, py * stride + y))[:3]
                draw.ellipse((u - 4, v - 4, u + 4, v + 4), fill=color)
        previews.append(preview)
    with path.open("xb") as handle:
        previews[0].save(handle, format="GIF", save_all=True, append_images=previews[1:],
                         duration=delays, loop=0, disposal=1, optimize=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New 23×24 device GIF")
    parser.add_argument("--preview", type=Path, help="New 324×324 animated review GIF")
    parser.add_argument("--base", type=rgb, default="#000037", metavar="#RRGGBB")
    parser.add_argument("--pulse", type=rgb, default="#0000FF", metavar="#RRGGBB")
    parser.add_argument("--accent", type=rgb, default="#CD2370", metavar="#RRGGBB")
    parser.add_argument("--accent-panel", action="append", choices=PANELS,
                        help="Repeat for specific accent panels. Default: four cardinal arrows.")
    args = parser.parse_args()

    try:
        if args.preview and args.preview.resolve() == args.output.resolve():
            raise ValueError("The device GIF and preview require separate paths")
        for path in (path for path in (args.output, args.preview) if path is not None):
            if path.exists():
                raise FileExistsError(f"Output exists: {path}")
        frames = make_frames(args.base, args.pulse, args.accent, args.accent_panel or CARDINALS)
        data, decoded, delays = encode(frames)
        with args.output.open("xb") as handle:
            handle.write(data)
        if args.preview:
            write_preview(args.preview, decoded, delays)
        print(f"Validated {len(decoded)} frames at 23×24, {sum(delays)} ms in the GIF")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
