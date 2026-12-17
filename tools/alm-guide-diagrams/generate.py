#!/usr/bin/env python3
"""Render the ALM guide D2 diagrams into documentation SVG assets.

Requires D2 v0.11.0 or newer on PATH, or set D2_BIN to the executable path.

Run from the repository root:

    python tools/alm-guide-diagrams/generate.py

Each `*.d2` file in this directory produces a matching `*.svg` file in
`docs/assets/diagrams/`.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SOURCE_DIR.parents[1] / "docs/assets/diagrams"
D2_ARGS = ["--layout", "dagre", "--pad", "36", "--theme", "104", "--omit-version"]

# D2 theme 104 is a close structural base, but the guide uses its own navy and
# brass palette. Node classes set these colors directly; this map also replaces
# the theme defaults that remain in D2's generated SVG styles and arrowheads.
SVG_COLOR_MAP = {
    "#FFFFFF": "#fbf8ea",
    "#048E63": "#f0d95a",
    "#170206": "#1c2f54",
    "#0A0F25": "#1c2f54",
    "#535152": "#5f6776",
    "#ECEBEB": "#ddd7c4",
    "#787777": "#7b8495",
    "#3d4574": "#1c2f54",
    "#023324": "#15223e",
    "#0f7252": "#1c2f54",
    "#147a58": "#1c2f54",
    "#0a3d2e": "#1c2f54",
    "#8be5c0": "#aeb9c9",
    "#102a23": "#1c2f54",
    "#3e5b52": "#364563",
    "#556d65": "#5f6776",
    "#78918a": "#7b8495",
    "#b7791f": "#cbb55a",
    "#fff7e8": "#fff3b8",
    "#3d2a0b": "#4d421a",
    "#fdecea": "#fff0ed",
    "#b42318": "#c8493c",
    "#4a1511": "#5a1f18",
    "#6b4414": "#8a5b1b",
    "#f4f7f6": "#f7f2e2",
    "#1c2324": "#1c2f54",
    "#233136": "#1c2f54",
    "#c9472b": "#cbb55a",
    "#fbf8f0": "#fbf8ea",
}


def apply_color_map(svg: str) -> str:
    for old, new in SVG_COLOR_MAP.items():
        svg = svg.replace(old, new)
        svg = svg.replace(old.lower(), new)
    return svg


def center_d2_title(svg: str) -> str:
    """Center title text and avoid clipping when fallback fonts render wider.

    D2 computes the markdown title block width from its embedded font. Some SVG
    renderers use a wider fallback and clip the right edge. Centering both text
    runs and allowing overflow keeps the title complete and centered.
    """

    pattern = re.compile(
        r'<svg x="(?P<x>[^"]+)" y="-111" width="(?P<width>\d+)" height="91" '
        r'viewBox="0 0 (?P=width) 91" overflow="hidden">(?P<body>.*?)</svg>',
        re.DOTALL,
    )

    def callback(match: re.Match[str]) -> str:
        width = int(match.group("width"))

        def center_text(text_match: re.Match[str]) -> str:
            attrs = re.sub(r'\s+x="[^"]*"', "", text_match.group(1))
            attrs = re.sub(r'\s+text-anchor="[^"]*"', "", attrs)
            return (
                f'<text x="{width / 2:g}"{attrs} text-anchor="middle">'
                f"{text_match.group(2)}</text>"
            )

        body = re.sub(
            r"<text\b([^>]*)>(.*?)</text>",
            center_text,
            match.group("body"),
            flags=re.DOTALL,
        )
        return (
            f'<svg x="{match.group("x")}" y="-111" width="{width}" height="91" '
            f'viewBox="0 0 {width} 91" overflow="visible">{body}</svg>'
        )

    return pattern.sub(callback, svg)


def apply_notebook_style(svg: str) -> str:
    """Add the field-notebook graph paper, margin line, holes and title marker."""

    view = re.search(
        r'<svg class="d2-[^"]+" width="(?P<w>\d+)" height="(?P<h>\d+)" '
        r'viewBox="(?P<vx>[^ ]+) (?P<vy>[^ ]+) (?P<vw>[^ ]+) (?P<vh>[^"]+)">',
        svg,
    )
    if not view:
        return svg
    x = float(view.group("vx"))
    y = float(view.group("vy"))
    w = float(view.group("vw"))
    h = float(view.group("vh"))

    root_start = svg.index("<svg")
    root_end = svg.index(">", root_start) + 1
    defs = (
        '<defs><pattern id="alm-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<path d="M 24 0 L 0 0 0 24" fill="none" stroke="#4e6f9b" '
        'stroke-opacity="0.16" stroke-width="1"/></pattern></defs>'
    )
    svg = svg[:root_end] + defs + svg[root_end:]

    bg = re.search(
        r'<rect x="[^"]+" y="[^"]+" width="[^"]+" height="[^"]+" fill="#fbf8ea"[^>]*/>',
        svg,
    )
    if bg:
        notebook = (
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="url(#alm-grid)"/>'
            '<g opacity="0.9">'
            f'<line x1="{x + 17:g}" y1="{y + 14:g}" x2="{x + 17:g}" y2="{y + h - 14:g}" '
            'stroke="#c8493c" stroke-width="1.2"/>'
        )
        for percent in (0.25, 0.5, 0.75):
            notebook += (
                f'<circle cx="{x + 8:g}" cy="{y + h * percent:g}" r="3.8" '
                'fill="#e9e1cb" stroke="#9aa8bb"/>'
            )
        notebook += "</g>"
        svg = svg[: bg.end()] + notebook + svg[bg.end() :]

    svg = svg.replace('fill="#f8f4df"', 'fill="url(#alm-grid)"')
    svg = re.sub(
        r'<rect x="0" y="50" width="(\d+)" height="1" rx="0" class="fill-B2" fill="#f0d95a"/>',
        r'<rect x="0" y="44" width="\1" height="8" rx="0" class="fill-B2" fill="#f0d95a" opacity="0.9"/>',
        svg,
    )
    return svg


def find_d2() -> str:
    configured = os.environ.get("D2_BIN", "").strip()
    if configured:
        return configured
    executable = shutil.which("d2")
    if not executable:
        raise SystemExit(
            "D2 was not found. Install D2 (https://d2lang.com) or set D2_BIN to the executable."
        )
    return executable


def main() -> int:
    d2 = find_d2()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted(SOURCE_DIR.glob("*.d2"))
    if not sources:
        print("No D2 diagram sources found.", file=sys.stderr)
        return 1
    for source in sources:
        output = OUTPUT_DIR / f"{source.stem}.svg"
        result = subprocess.run(
            [d2, *D2_ARGS, str(source), str(output)],
            text=True,
            capture_output=True,
        )
        if result.returncode != 0:
            print(f"Failed to render {source.name}:\n{result.stdout}\n{result.stderr}", file=sys.stderr)
            return result.returncode
        svg = apply_color_map(output.read_text(encoding="utf-8"))
        svg = center_d2_title(svg)
        svg = apply_notebook_style(svg)
        output.write_text(svg, encoding="utf-8", newline="\n")
        print(f"Rendered {output.relative_to(OUTPUT_DIR.parents[1])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
