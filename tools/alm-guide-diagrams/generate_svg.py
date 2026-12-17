#!/usr/bin/env python3
"""Generate the hand-composed SVG diagrams for the ALM guide.

The visual language matches the D2 diagrams: paper canvas, sharp ink-line cards,
vermilion accents, line icons and centered display titles.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_icons import PATHS as ICON_PATHS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"
OUTPUT = OUTPUT_DIR / "alm-lifecycle.svg"

INK = "#1c2324"
LINE = "#233136"
SOFT = "#f3ede0"
PAPER = "#fbf8f0"
LANE = "#faf6ec"
SOFT_BORDER = "#c9c0ae"
MUTED = "#615f56"
TEXT_SOFT = "#3c4443"
RED = "#c9472b"
RED_DEEP = "#a6351e"
RED_LIGHT = "#fbede7"
RED_BORDER = "#e4b1a0"
RED_TEXT = "#5a2317"
WHITE = "#ffffff"
FONT = "'Arial Narrow', 'Helvetica Neue', Arial, sans-serif"
BODY = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def wrap(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def icon_use(name: str, x: float, y: float, size: int, color: str) -> str:
    return (
        f'<g transform="translate({x} {y}) scale({size / 24:.4f})" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICON_PATHS[name]}</g>'
    )


def stage_card(
    x: float,
    y: float,
    number: str,
    title: str,
    body: str,
    icon: str,
    accent_card: bool = False,
) -> str:
    width = 198
    height = 198
    fill = INK if accent_card else WHITE
    stroke = INK if accent_card else LINE
    title_color = "#fffdf8" if accent_card else INK
    body_color = "#e3dbcd" if accent_card else MUTED
    icon_color = "#f4efe3" if accent_card else INK
    icon_bg = INK if accent_card else SOFT
    step_color = "#f08a6d" if accent_card else RED_DEEP
    border_soft = "#4a5555" if accent_card else SOFT_BORDER

    body_lines = wrap(body, 25)
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
        f'<rect x="{x + 14}" y="{y + 14}" width="34" height="34" fill="{icon_bg}" stroke="{border_soft}" stroke-width="1.2"/>',
        icon_use(icon, x + 21, y + 21, 20, icon_color),
        f'<text x="{x + 56}" y="{y + 28}" font-family="{BODY}" font-size="10.5" font-weight="700" fill="{step_color}" letter-spacing="1.2">STEP {number}</text>',
        f'<text x="{x + 14}" y="{y + 70}" font-family="{FONT}" font-size="17.5" font-weight="700" fill="{title_color}">{escape(title)}</text>',
    ]
    for index, line in enumerate(body_lines[:4]):
        parts.append(
            f'<text x="{x + 14}" y="{y + 98 + index * 21}" font-family="{BODY}" font-size="14" fill="{body_color}">{escape(line)}</text>'
        )
    return "\n".join(parts)


def phase_lane(
    x: float,
    y: float,
    number: str,
    name: str,
    subtitle: str,
    cards: list[tuple[str, str, str]],
    accent_step: int | None = None,
) -> str:
    width = 448
    height = 282
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{LANE}" stroke="{SOFT_BORDER}" stroke-width="1.5" stroke-dasharray="6 5"/>',
        f'<text x="{x + width / 2}" y="{y + 31}" font-family="{BODY}" font-size="17.5" font-weight="700" fill="{INK}" text-anchor="middle">{number} · {escape(name)}</text>',
        f'<text x="{x + width / 2}" y="{y + 51}" font-family="{BODY}" font-size="13" fill="{MUTED}" text-anchor="middle">{escape(subtitle)}</text>',
    ]
    for index, (title, body, icon) in enumerate(cards):
        card_x = x + 16 + index * 218
        parts.append(
            stage_card(
                card_x,
                y + 66,
                str(index + 1),
                title,
                body,
                icon,
                accent_card=(accent_step == index + 1),
            )
        )
    return "\n".join(parts)


def build() -> str:
    lanes = [
        phase_lane(
            44,
            134,
            "01",
            "Shape",
            "Frame and review",
            [
                ("Intent & scope", "Define change, owner and acceptance criteria.", "intent"),
                ("Review in Git", "Branch, policy and pull request review.", "branch"),
            ],
        ),
        phase_lane(
            548,
            134,
            "02",
            "Prove",
            "Build and validate",
            [
                ("Build once", "Pin tools and produce a numbered build.", "package"),
                ("Validate", "Static checks, import test and targeted tests.", "validate"),
            ],
        ),
        phase_lane(
            548,
            458,
            "03",
            "Release",
            "Approve and deploy",
            [
                ("Approve release", "Checks, reviewers, release window and risk.", "approval"),
                ("Deploy", "Apply target settings and identity; import.", "deploy"),
            ],
            accent_step=1,
        ),
        phase_lane(
            44,
            458,
            "04",
            "Learn",
            "Observe and improve",
            [
                ("Observe", "Smoke checks, health, drift and evidence.", "eye"),
                ("Learn", "Feed incidents and measures into the next change.", "recover"),
            ],
        ),
    ]

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 850" width="1040" height="850" role="img" aria-labelledby="title desc">
  <title id="title">The Power Platform ALM lifecycle</title>
  <desc id="desc">A four-phase cycle: shape intent and review in Git; prove with an immutable build and validation; release through approval and deployment with target settings; learn from observation and feed the next reviewed change back to the start. Evidence at each gate includes the reviewed commit, immutable build, approval record and deployment result.</desc>
  <defs>
    <marker id="arrow-ink" markerWidth="9" markerHeight="9" refX="5" refY="4.5" orient="auto" markerUnits="strokeWidth">
      <path d="M 0 0 L 7 4.5 L 0 9 z" fill="{LINE}"/>
    </marker>
    <marker id="arrow-red" markerWidth="9" markerHeight="9" refX="5" refY="4.5" orient="auto" markerUnits="strokeWidth">
      <path d="M 0 0 L 7 4.5 L 0 9 z" fill="{RED}"/>
    </marker>
  </defs>

  <rect width="1040" height="850" fill="{PAPER}"/>
  <text x="520" y="59" font-family="{FONT}" font-size="40" font-weight="700" fill="{INK}" text-anchor="middle">The ALM lifecycle</text>
  <rect x="330" y="75" width="380" height="2" fill="{RED}"/>
  <text x="520" y="106" font-family="{BODY}" font-size="15.5" fill="{MUTED}" text-anchor="middle">A repeatable path from change intent to production evidence — and back again.</text>

  {''.join(lanes)}

  <path d="M 492 275 H 544" fill="none" stroke="{LINE}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 772 416 V 454" fill="none" stroke="{LINE}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 544 611 H 496" fill="none" stroke="{LINE}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 44 611 H 20 Q 14 611 14 605 V 281 Q 14 275 20 275 H 40" fill="none" stroke="{RED}" stroke-width="2.2" stroke-dasharray="6 5" marker-end="url(#arrow-red)"/>

  <rect x="44" y="768" width="952" height="46" fill="{RED_LIGHT}" stroke="{RED}" stroke-width="1.5"/>
  <text x="520" y="796" font-family="{BODY}" font-size="13.5" font-weight="600" fill="{RED_TEXT}" text-anchor="middle">Feedback becomes the next reviewed change · Evidence: reviewed commit · immutable build · approval record · deployment result</text>
</svg>
'''


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(build(), encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
