"""Prepare and verify a color-only import for legacy SMXConfig."""

import argparse
import json
from pathlib import Path
import re


PANELS = dict(zip(
    ("up-left", "up", "up-right", "left", "center", "right", "down-left", "down", "down-right"),
    range(9),
))
LEGACY_LIGHTS_SCALE = 0.6666659712791443  # Float32 value of 0.666666f in SMXConfig.


def color(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Expected a #RRGGBB color, got {value!r}")
    return value.upper()


def read_config(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("panelColors"), list):
        raise ValueError(f"Missing panelColors array in {path}")
    if len(data["panelColors"]) != len(PANELS):
        raise ValueError(f"Expected all nine panel colors in {path}")
    data["panelColors"] = [color(value) for value in data["panelColors"]]
    return data


def color_changes(assignments):
    changes = {}
    for assignment in assignments:
        panel, _, value = assignment.partition("=")
        if panel not in PANELS or panel in changes:
            raise ValueError(f"Unknown or repeated panel: {panel!r}")
        changes[panel] = color(value)
    return changes


def expected_readback(value):
    # SMXConfig 2020-04-03-01 rounds to 0–170 and back, then snaps 253–255 to 255.
    rounded = []
    for index in (1, 3, 5):
        channel = int(value[index:index + 2], 16)
        stored = round(channel * LEGACY_LIGHTS_SCALE)
        display = round(min(255, stored / LEGACY_LIGHTS_SCALE))
        rounded.append(255 if display >= 253 else display)
    return "#" + bytes(rounded).hex().upper()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "verify"))
    parser.add_argument("before", type=Path, help="Fresh SMXConfig export")
    parser.add_argument("target", type=Path, help="New import path or post-change export")
    parser.add_argument("--set", dest="assignments", action="append", required=True,
                        metavar="PANEL=#RRGGBB")
    args = parser.parse_args()

    try:
        before = read_config(args.before)
        changes = color_changes(args.assignments)
        expected = before["panelColors"].copy()
        for panel, value in changes.items():
            expected[PANELS[panel]] = value if args.action == "prepare" else expected_readback(value)

        if args.action == "prepare":
            # Omit sensitivity fields and view flags. The legacy importer misreads false.
            with args.target.open("x", encoding="utf-8") as handle:
                json.dump({"panelColors": expected}, handle, separators=(",", ":"))
            print(f"Prepared {args.target}")
        else:
            after = read_config(args.target)
            if after.pop("panelColors") != expected:
                raise ValueError("Panel colors differ from the requested legacy readback")
            del before["panelColors"]
            if before != after:
                changed = sorted(
                    key for key in before.keys() | after.keys()
                    if key not in before or key not in after or before[key] != after[key]
                )
                raise ValueError(f"Other exported settings changed: {', '.join(changed)}")
            print("Verified the requested press colors and all other exported settings.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
