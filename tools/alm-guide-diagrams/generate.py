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
    "#FFFFFF": "#fbf8f0",
    "#048E63": "#c9472b",
    "#170206": "#1c2324",
    "#0A0F25": "#1c2324",
    "#535152": "#615f56",
    "#ECEBEB": "#ddd5c6",
    "#787777": "#8d877a",
    "#3d4574": "#1c2324",
    "#023324": "#111616",
    "#0f7252": "#233136",
    "#147a58": "#233136",
    "#0a3d2e": "#1c2324",
    "#8be5c0": "#c9c0ae",
    "#102a23": "#1c2324",
    "#3e5b52": "#3c4443",
    "#556d65": "#615f56",
    "#78918a": "#8d877a",
    "#b7791f": "#c9472b",
    "#fff7e8": "#fbede7",
    "#3d2a0b": "#5a2317",
    "#fdecea": "#fbe9e4",
    "#b42318": "#a52a1c",
    "#4a1511": "#501a12",
    "#6b4414": "#7a2b18",
    "#f4f7f6": "#f0ebe0",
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
        output.write_text(svg, encoding="utf-8", newline="\n")
        print(f"Rendered {output.relative_to(OUTPUT_DIR.parents[1])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
