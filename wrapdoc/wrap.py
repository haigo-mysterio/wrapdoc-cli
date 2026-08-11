"""Paragraph wrapping that respects fenced and indented code blocks."""

from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path

from .store import DEFAULT_DB, list_presets, load_preset, save_preset

MIN_WIDTH = 10
FENCES = ("```", "~~~")


def wrap_paragraph(lines, width):
    """Join soft-wrapped lines and re-wrap them to width."""
    joined = " ".join(part.strip() for part in lines)
    return textwrap.wrap(
        joined,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
    )


def is_protected(line):
    """Return True for headings and indented code lines."""
    stripped = line.lstrip()
    if stripped.startswith("#"):
        return True
    return line.startswith("    ") or line.startswith("\t")


def wrap_text(text, width=88):
    """Wrap prose paragraphs in text, leaving code blocks untouched."""
    if width < MIN_WIDTH:
        raise ValueError(f"width must be at least {MIN_WIDTH}")
    output = []
    paragraph = []

    def flush():
        if paragraph:
            output.extend(wrap_paragraph(paragraph, width))
            paragraph.clear()

    fence = None
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if fence is not None:
            output.append(line)
            if stripped.startswith(fence):
                fence = None
            continue
        marker = next((item for item in FENCES if stripped.startswith(item)), None)
        if marker is not None:
            flush()
            fence = marker
            output.append(line)
            continue
        if not stripped:
            flush()
            output.append("")
            continue
        if is_protected(line):
            flush()
            output.append(line)
            continue
        paragraph.append(stripped)
    flush()
    body = "\n".join(output).rstrip("\n")
    return body + "\n" if body else ""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="wrapdoc",
        description="Wrap markdown paragraphs to a target width.",
    )
    parser.add_argument("path", nargs="?", type=Path, help="markdown file to wrap")
    parser.add_argument("-w", "--width", type=int, default=88, help="target width")
    parser.add_argument("-i", "--in-place", action="store_true", help="rewrite the file")
    parser.add_argument("--preset", help="read the width from a saved preset")
    parser.add_argument("--save-preset", metavar="NAME", help="store the width under NAME")
    parser.add_argument("--list-presets", action="store_true", help="print saved presets")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="preset database path")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.list_presets:
        for name, width in list_presets(args.db):
            print(f"{name}\t{width}")
        return 0
    width = args.width
    if args.preset:
        stored = load_preset(args.db, args.preset)
        if stored is None:
            print(f"unknown preset: {args.preset}", file=sys.stderr)
            return 2
        width = stored
    if args.save_preset:
        save_preset(args.db, args.save_preset, width)
        print(f"saved preset {args.save_preset} at width {width}")
        if args.path is None:
            return 0
    if args.path is None:
        print("no input file given", file=sys.stderr)
        return 2
    try:
        source = args.path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"cannot read {args.path}: {exc}", file=sys.stderr)
        return 1
    result = wrap_text(source, width)
    if args.in_place:
        args.path.write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
