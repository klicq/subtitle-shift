"""Adjust SRT timings without modifying subtitle text."""

import argparse
from fractions import Fraction
from pathlib import Path
import re

CLOCK = r"\d{2,}:[0-5]\d:[0-5]\d,\d{3}"
TIMING = re.compile(rf"({CLOCK})\s+-->\s+({CLOCK})(.*)")


def millis(clock):
    hours, mins, secs, ms = map(int, re.split("[:,]", clock))
    return ((hours * 60 + mins) * 60 + secs) * 1000 + ms


def stamp(value):
    seconds, ms = divmod(value, 1000)
    minutes, secs = divmod(seconds, 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours:02}:{mins:02}:{secs:02},{ms:03}"


def retime(text, offset=0, anchors=None):
    scale = Fraction(1)
    if anchors:
        a, target_a, b, target_b = anchors
        if a >= b or target_a >= target_b:
            raise ValueError("Both pairs of reference times must increase")
        scale = Fraction(target_b - target_a, b - a)
        offset = target_a - scale * a
    edited = []
    for block in re.split(r"\n[ \t]*\n+", text.replace("\r\n", "\n").strip()):
        lines = block.splitlines()
        timing = TIMING.fullmatch(lines[1]) if len(lines) >= 3 else None
        if not timing or not lines[0].strip().isdigit():
            raise ValueError(f"Bad subtitle block near {block[:30]!r}")
        start, end = (round(millis(clock) * scale + offset) for clock in timing.groups()[:2])
        if end <= start:
            raise ValueError("Every cue needs positive duration")
        if end <= 0:
            continue
        edited.append("\n".join([str(len(edited) + 1),
                                 f"{stamp(max(0, start))} --> {stamp(end)}{timing[3]}",
                                 *lines[2:]]))
    return "\n\n".join(edited) + ("\n" if edited else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offset", type=int, help="Signed milliseconds")
    mode.add_argument("--anchors", type=int, nargs=4, metavar=("A", "NEW_A", "B", "NEW_B"))
    args = parser.parse_args()
    try:
        data = retime(args.source.read_text(encoding="utf-8-sig"), args.offset or 0, args.anchors)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(data)
    except (ValueError, OSError) as error:
        parser.error(str(error))
