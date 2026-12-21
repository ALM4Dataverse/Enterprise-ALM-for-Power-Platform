#!/usr/bin/env python3
"""Generate the hand-composed Modern Technical Press lifecycle diagram for the ALM guide."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_icons import PATHS as ICON_PATHS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"
OUTPUT = OUTPUT_DIR / "alm-lifecycle.svg"


def _guide_version() -> str:
    version_file = ROOT / "VERSION"
    if version_file.is_file():
        version = version_file.read_text(encoding="utf-8").strip()
        if version:
            return version
    return "2.2.0"

INK = "#10233f"
LINE = "#10233f"
SOFT = "#f1f5f4"
SOFT_BORDER = "#b8c7cd"
PAPER = "#f7f9f8"
NOTE = "#ffffff"
MUTED = "#60707e"
TEXT_SOFT = "#2d3f56"
RED = "#c47a1a"
RED_DEEP = "#9a5b0e"
HILITE = "#0d7668"
HILITE_SOFT = "#e3f2ef"
HILITE_BORDER = "#b7d9d2"
HILITE_TEXT = "#085c51"
SERIF = "Georgia, 'Times New Roman', serif"
PEN = "#2d3f56"
MONO = "'Cascadia Mono', Consolas, 'Courier New', monospace"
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
    width = 200
    height = 202
    fill = INK if accent_card else NOTE
    border = INK
    title_color = "#ffffff" if accent_card else INK
    body_color = "#dbe8ec" if accent_card else TEXT_SOFT
    icon_color = "#a7d9d0" if accent_card else INK
    icon_bg = "#ffffff" if accent_card else SOFT
    icon_bg_opacity = "0.12" if accent_card else "1"
    step_color = "#a7d9d0" if accent_card else HILITE
    border_soft = "#6f93a8" if accent_card else SOFT_BORDER

    body_lines = wrap(body, 24)
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" stroke="{border}" stroke-width="2"/>',
        f'<rect x="{x + 14}" y="{y + 14}" width="36" height="36" fill="{icon_bg}" fill-opacity="{icon_bg_opacity}" stroke="{border_soft}" stroke-width="1.2"/>',
        icon_use(icon, x + 21, y + 21, 22, icon_color),
        f'<text x="{x + 58}" y="{y + 29}" font-family="{MONO}" font-size="10" font-weight="700" fill="{step_color}" letter-spacing="0.4">STEP {number}</text>',
        f'<text x="{x + 14}" y="{y + 73}" font-family="{MONO}" font-size="15.5" font-weight="700" fill="{title_color}">{escape(title)}</text>',
    ]
    for index, line in enumerate(body_lines[:4]):
        parts.append(
            f'<text x="{x + 14}" y="{y + 101 + index * 21}" font-family="{BODY}" font-size="13.5" fill="{body_color}">{escape(line)}</text>'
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
    width = 452
    height = 286
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="none" stroke="#9fb0c7" stroke-width="1.5" stroke-dasharray="6 5"/>',
        f'<text x="{x + width / 2}" y="{y + 31}" font-family="{MONO}" font-size="15.5" font-weight="700" fill="{INK}" text-anchor="middle">{number} / {escape(name)}</text>',
        f'<text x="{x + width / 2}" y="{y + 51}" font-family="{BODY}" font-size="12.5" fill="{MUTED}" text-anchor="middle">{escape(subtitle)}</text>',
    ]
    for index, (title, body, icon) in enumerate(cards):
        card_x = x + 18 + index * 216
        parts.append(
            stage_card(
                card_x,
                y + 68,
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
            86,
            156,
            "01",
            "Shape",
            "Frame and review",
            [
                ("Intent & scope", "Define change, owner and acceptance criteria.", "intent"),
                ("Review in Git", "Branch, policy and pull request review.", "branch"),
            ],
        ),
        phase_lane(
            582,
            156,
            "02",
            "Prove",
            "Build and validate",
            [
                ("Build once", "Pin tools and produce a numbered build.", "package"),
                ("Validate", "Static checks, import test and targeted tests.", "validate"),
            ],
        ),
        phase_lane(
            582,
            486,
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
            86,
            486,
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
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 880" width="1100" height="880" role="img" aria-labelledby="title desc">
  <title id="title">The Power Platform ALM lifecycle</title>
  <desc id="desc">A systems blueprint diagram of four phases: shape intent and review in Git; prove with an immutable build and validation; release through approval and deployment with target settings; learn from observation and feed the next reviewed change back to the start. Evidence at each gate includes the reviewed commit, immutable build, approval record and deployment result.</desc>
  <defs>
    <marker id="arrow-ink" markerWidth="9" markerHeight="9" refX="5" refY="4.5" orient="auto" markerUnits="strokeWidth">
      <path d="M 0 0 L 7 4.5 L 0 9 z" fill="{PEN}"/>
    </marker>
    <marker id="arrow-red" markerWidth="9" markerHeight="9" refX="5" refY="4.5" orient="auto" markerUnits="strokeWidth">
      <path d="M 0 0 L 7 4.5 L 0 9 z" fill="{RED}"/>
    </marker>
  </defs>

  <rect width="1100" height="880" fill="{PAPER}"/>
  <rect x="0" y="0" width="8" height="880" fill="{HILITE}"/>
  <text x="86" y="34" font-family="{MONO}" font-size="10" font-weight="700" fill="{HILITE}" letter-spacing="0.6">ENTERPRISE ALM FOR POWER PLATFORM</text>
  <text x="1034" y="34" font-family="{MONO}" font-size="10" font-weight="700" fill="{MUTED}" letter-spacing="0.6" text-anchor="end">VERSION {escape(_guide_version())} / 2026</text>
  <text x="86" y="87" font-family="{SERIF}" font-size="40" font-weight="700" fill="{INK}">The ALM lifecycle</text>
  <text x="86" y="121" font-family="{BODY}" font-size="14.5" fill="{MUTED}">A repeatable path from change intent to production evidence - and back again.</text>

  <rect x="948" y="58" width="86" height="24" fill="{HILITE_SOFT}" stroke="{HILITE_BORDER}" stroke-width="1"/>
  <text x="991" y="74" font-family="{MONO}" font-size="8.5" font-weight="700" fill="{HILITE_TEXT}" text-anchor="middle" letter-spacing="0.4">SYSTEMS</text>

  {''.join(lanes)}

  <path d="M 538 301 H 578" fill="none" stroke="{PEN}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 808 442 V 482" fill="none" stroke="{PEN}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 582 631 H 542" fill="none" stroke="{PEN}" stroke-width="2.2" marker-end="url(#arrow-ink)"/>
  <path d="M 86 631 H 72 V 301 H 82" fill="none" stroke="{RED}" stroke-width="2.2" stroke-dasharray="6 5" marker-end="url(#arrow-red)"/>

  <rect x="86" y="798" width="948" height="52" fill="{HILITE_SOFT}" stroke="{HILITE_BORDER}" stroke-width="1.5"/>
  <text x="560" y="829" font-family="{BODY}" font-size="13.5" font-weight="600" fill="{HILITE_TEXT}" text-anchor="middle">Feedback becomes the next reviewed change · Evidence: reviewed commit, immutable build, approval record, deployment result</text>
</svg>
'''


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(build(), encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
