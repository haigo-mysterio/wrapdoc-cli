"""Paragraph wrapping that respects fenced and indented code blocks."""

from __future__ import annotations

import textwrap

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
