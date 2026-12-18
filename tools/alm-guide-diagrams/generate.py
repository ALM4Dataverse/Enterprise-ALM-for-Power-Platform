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

# D2 theme 104 is a close structural base, but the guide uses the Modern Technical
# Press navy, teal and amber palette. Node classes set these colors directly; this map
# also replaces the theme defaults that remain in D2's generated SVG styles and arrowheads.
SVG_COLOR_MAP = {
    "#FFFFFF": "#ffffff",
    "#048E63": "#0d7668",
    "#170206": "#10233f",
    "#0A0F25": "#10233f",
    "#535152": "#60707e",
    "#ECEBEB": "#d7e0e3",
    "#787777": "#8a9aa8",
    "#3d4574": "#10233f",
    "#023324": "#0a1b31",
    "#0f7252": "#10233f",
    "#147a58": "#0d7668",
    "#0a3d2e": "#10233f",
    "#8be5c0": "#a7d9d0",
    "#102a23": "#10233f",
    "#3e5b52": "#2d3f56",
    "#556d65": "#60707e",
    "#78918a": "#8a9aa8",
    "#b7791f": "#e3c18a",
    "#fff7e8": "#e3f2ef",
    "#3d2a0b": "#085c51",
    "#fdecea": "#fbf2e2",
    "#b42318": "#c47a1a",
    "#4a1511": "#7a4d0c",
    "#6b4414": "#8a5410",
    "#f4f7f6": "#f1f5f4",
    "#1c2324": "#10233f",
    "#233136": "#10233f",
    "#c9472b": "#e3c18a",
    "#fbf8f0": "#ffffff",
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
