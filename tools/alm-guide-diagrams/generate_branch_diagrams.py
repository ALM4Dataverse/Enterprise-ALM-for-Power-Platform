#!/usr/bin/env python3
"""Generate the field-notebook Git branch strategy diagrams for the ALM guide.

Each branch row pairs a branch line with the development environment assigned
to it. Protected branches show release tags rather than ordinary commits.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_icons import PATHS as ICON_PATHS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"

WIDTH = 1100
ROW_TOP = 112
ROW_HEIGHT = 202
ROW_BOTTOM = 188
CARD_LEFT = 100
CARD_WIDTH = 246
CARD_HEIGHT = 62
CARD_TOP_OFFSET = 78
CARD_RIGHT = CARD_LEFT + CARD_WIDTH
LINE_OFFSET = 109
LINE_START = 372
LINE_END = 1002
LEFT_ROUTE_X = 358
TEST_CHIP_TOP_OFFSET = 152
TEST_CHIP_HEIGHT = 26
RELEASE_HEIGHT = 30

INK = "#1c2f54"
PEN = "#46658f"
PAPER = "#fbf8ea"
NOTE = "#fffdf4"
MUTED = "#5f6776"
TEXT_SOFT = "#364563"
RED = "#c8493c"
RED_DEEP = "#a63a2f"
HILITE = "#f0d95a"
HILITE_SOFT = "#fff3b8"
HILITE_BORDER = "#cbb55a"
HILITE_TEXT = "#4d421a"
LANE_BORDER = "#9fb0c7"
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
    return lines or [""]


def text_width_estimate(text: str, size: float) -> float:
    return len(text) * size * 0.58


def icon_use(name: str, x: float, y: float, size: float, color: str) -> str:
    return (
        f'<g transform="translate({x:g} {y:g}) scale({size / 24:.4f})" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICON_PATHS[name]}</g>'
    )


def env_badge(
    x: float,
    y: float,
    title: str,
    lines: list[str],
    kind: str,
    icon: str,
) -> str:
    palettes = {
        "gold": (HILITE_SOFT, HILITE_BORDER, HILITE_TEXT, "#6b5a26"),
        "warn": ("#fff0ed", RED, "#5a1f18", RED_DEEP),
        "soft": (NOTE, LANE_BORDER, INK, TEXT_SOFT),
    }
    fill, border, title_color, body_color = palettes[kind]
    parts = [
        f'<rect x="{x + 3:g}" y="{y + 3:g}" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" '
        f'fill="{INK}" opacity="0.10"/>',
        f'<rect x="{x:g}" y="{y:g}" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" '
        f'fill="{fill}" stroke="{border}" stroke-width="1.6"/>',
        f'<rect x="{x + 11:g}" y="{y + 15:g}" width="32" height="32" '
        f'fill="{NOTE}" fill-opacity="0.65" stroke="{border}" stroke-width="1"/>',
        icon_use(icon, x + 17, y + 21, 20, title_color),
        f'<text x="{x + 52:g}" y="{y + 23:g}" font-family="{MONO}" font-size="12" '
        f'font-weight="700" fill="{title_color}">{escape(title)}</text>',
    ]
    for index, line in enumerate(lines[:2]):
        parts.append(
            f'<text x="{x + 52:g}" y="{y + 39 + index * 14:g}" font-family="{BODY}" '
            f'font-size="10.4" fill="{body_color}">{escape(line)}</text>'
        )
    return "\n".join(parts)


def actor_chips(top: float, actors: list[str]) -> str:
    if not actors:
        return ""
    chip_h = 26
    gap = 8
    widths = [28 + text_width_estimate(label, 10.5) + 10 for label in actors]
    total = sum(widths) + gap * (len(widths) - 1)
    x = CARD_LEFT + (CARD_WIDTH - total) / 2
    y = top + 34
    parts: list[str] = []
    for label, width in zip(actors, widths):
        parts.append(
            f'<rect x="{x + 2:g}" y="{y + 2:g}" width="{width:g}" height="{chip_h}" '
            f'fill="{INK}" opacity="0.08"/>'
        )
        parts.append(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{chip_h}" '
            f'fill="{NOTE}" stroke="{LANE_BORDER}" stroke-width="1.2"/>'
        )
        parts.append(icon_use("users", x + 8, y + 6, 14, PEN))
        parts.append(
            f'<text x="{x + 28:g}" y="{y + 17.5:g}" font-family="{BODY}" font-size="10.5" '
            f'font-weight="600" fill="{INK}">{escape(label)}</text>'
        )
        center_x = x + width / 2
        parts.append(
            f'<line x1="{center_x:g}" y1="{y + chip_h:g}" x2="{center_x:g}" '
            f'y2="{top + CARD_TOP_OFFSET - 2:g}" stroke="{PEN}" stroke-width="1.4" '
            'marker-end="url(#arrow-pen)"/>'
        )
        x += width + gap
    return "\n".join(parts)


def test_target_chip(top: float, line_y: float, env_name: str) -> str:
    """Draw the branch's own optional test target below the branch line."""
    title = f"{env_name} (optional)"
    detail = " · deploy during development"
    width = 38 + text_width_estimate(title, 10.2) + text_width_estimate(detail, 9.6) + 10
    x = LINE_START
    y = top + TEST_CHIP_TOP_OFFSET
    connector_x = LINE_START + 42
    return "\n".join(
        [
            f'<line x1="{connector_x:g}" y1="{line_y:g}" x2="{connector_x:g}" '
            f'y2="{y - 2:g}" stroke="{PEN}" stroke-width="1.4" stroke-dasharray="4 4" '
            'marker-end="url(#arrow-pen)"/>',
            f'<rect x="{x + 2:g}" y="{y + 2:g}" width="{width:g}" height="{TEST_CHIP_HEIGHT}" '
            f'fill="{INK}" opacity="0.07"/>',
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{TEST_CHIP_HEIGHT}" '
            f'fill="{NOTE}" stroke="{LANE_BORDER}" stroke-width="1.2" stroke-dasharray="4 3"/>',
            icon_use("test", x + 9, y + 6, 14, PEN),
            f'<text x="{x + 30:g}" y="{y + 17.5:g}" font-family="{BODY}" font-size="10.5" '
            f'fill="{INK}"><tspan font-weight="600">{escape(title)}</tspan>'
            f'<tspan font-weight="400" font-size="9.6" fill="{TEXT_SOFT}">{escape(detail)}</tspan></text>',
        ]
    )


def render(spec: dict) -> str:
    lanes = spec["lanes"]
    positions: list[tuple[dict, float]] = []
    for index, lane in enumerate(lanes):
        positions.append((lane, ROW_TOP + index * ROW_HEIGHT))
    last_bottom = positions[-1][1] + ROW_BOTTOM
    footer_text = spec["footer"]
    footer_lines = wrap(footer_text, 112)
    footer_height = 40 if len(footer_lines) == 1 else 58
    footer_top = last_bottom + 28
    height = int(footer_top + footer_height + 26)

    node_at: dict[tuple[str, str], tuple[float, float]] = {}

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'width="{WIDTH}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(spec["title"])}</title>',
        f'<desc id="desc">{escape(spec["desc"])}</desc>',
        "<defs>",
        '<marker id="arrow-ink" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
        f'orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker>',
        '<marker id="arrow-red" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
        f'orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{RED}"/></marker>',
        '<marker id="arrow-pen" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
        f'orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{PEN}"/></marker>',
        '<marker id="arrow-muted" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
        f'orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{MUTED}"/></marker>',
        "</defs>",
        f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
    ]

    hole_y = 70
    while hole_y < height - 36:
        out.append(
            f'<circle cx="28" cy="{hole_y}" r="7.5" fill="#e9e1cb" '
            'stroke="#9aa8bb" stroke-width="1.2"/>'
        )
        hole_y += 160
    out.append(
        f'<line x1="64" y1="0" x2="64" y2="{height}" stroke="{RED}" '
        'stroke-width="1.5" opacity="0.9"/>'
    )

    title = spec["title"]
    title_x = WIDTH / 2
    title_size = 29
    while title_size > 22 and text_width_estimate(title, title_size) > WIDTH - 110:
        title_size -= 1
    out.append(
        f'<text x="{title_x:g}" y="49" font-family="{BODY}" font-size="{title_size:g}" '
        f'font-weight="800" fill="{INK}" text-anchor="middle">{escape(title)}</text>'
    )
    underline_w = max(150, min(WIDTH - 180, text_width_estimate(title, title_size)))
    out.append(
        f'<rect x="{title_x - underline_w / 2:g}" y="58" width="{underline_w:g}" '
        f'height="7" fill="{HILITE}" opacity="0.92"/>'
    )
    out.append(
        f'<text x="{title_x:g}" y="86" font-family="{BODY}" font-size="13" '
        f'fill="{TEXT_SOFT}" text-anchor="middle">{escape(spec["subtitle"])}</text>'
    )

    for index, (lane, top) in enumerate(positions):
        line_y = top + LINE_OFFSET
        hotfix_lane = lane.get("variant") == "hotfix"
        line_color = RED if hotfix_lane else INK
        if index:
            out.append(
                f'<line x1="{CARD_LEFT}" y1="{top - 7:g}" x2="{LINE_END}" '
                f'y2="{top - 7:g}" stroke="{LANE_BORDER}" stroke-width="0.8" '
                'stroke-dasharray="2 6" opacity="0.7"/>'
            )
        # Branch label.
        name_color = RED_DEEP if hotfix_lane else INK
        out.append(
            f'<text x="{CARD_LEFT}" y="{top + 22:g}" font-family="{MONO}" font-size="14" '
            f'font-weight="700" fill="{name_color}">{escape(lane["name"])}'
            f'<tspan dx="9" font-family="{BODY}" font-size="11" font-weight="400" '
            f'fill="{TEXT_SOFT}">{escape(lane["role"])}</tspan></text>'
        )
        card = lane["env"]
        out.append(actor_chips(top, lane.get("actors", [])))
        out.append(
            env_badge(
                CARD_LEFT,
                top + CARD_TOP_OFFSET,
                card["title"],
                card["lines"],
                card["kind"],
                card["icon"],
            )
        )
        # Branch line, starting at the environment badge that owns it.
        out.append(
            f'<line x1="{LINE_START:g}" y1="{line_y:g}" x2="{LINE_END}" y2="{line_y:g}" '
            f'stroke="{line_color}" stroke-width="2.4" stroke-linecap="round"/>'
        )

        for node in lane["nodes"]:
            x = node["x"]
            kind = node.get("kind", "commit")
            node_at[(lane["id"], node["id"])] = (x, line_y)
            if kind == "point":
                continue
            if kind == "release":
                caption = node.get("caption")
                if caption:
                    out.append(
                        f'<text x="{x:g}" y="{line_y - 24:g}" font-family="{BODY}" '
                        f'font-size="10.5" fill="{TEXT_SOFT}" text-anchor="middle">'
                        f'{escape(caption)}</text>'
                    )
                size = 9
                out.append(
                    f'<rect x="{x - size:g}" y="{line_y - size:g}" width="{size * 2:g}" '
                    f'height="{size * 2:g}" transform="rotate(45 {x:g} {line_y:g})" '
                    f'fill="{HILITE}" stroke="{INK}" stroke-width="1.4"/>'
                )
                continue
            caption = node.get("caption")
            if caption:
                caption_pos = node.get("caption_pos", "below")
                if caption_pos == "left":
                    cap_x, cap_y, anchor = x - 22, line_y + 3.8, "end"
                else:
                    cap_x, cap_y, anchor = x, line_y + 28, "middle"
                out.append(
                    f'<text x="{cap_x:g}" y="{cap_y:g}" font-family="{BODY}" '
                    f'font-size="10.5" fill="{TEXT_SOFT}" text-anchor="{anchor}">'
                    f'{escape(caption)}</text>'
                )
            out.append(
                f'<circle cx="{x:g}" cy="{line_y:g}" r="12" fill="{line_color}" '
                f'stroke="{PAPER}" stroke-width="2"/>'
            )
            out.append(
                f'<text x="{x:g}" y="{line_y + 3.8:g}" font-family="{MONO}" '
                f'font-size="10.5" font-weight="700" fill="#fffdf4" '
                f'text-anchor="middle">{escape(node["label"])}</text>'
            )

        if lane.get("test_env"):
            out.append(test_target_chip(top, line_y, lane["test_env"]))

    for edge in spec.get("edges", []):
        x1, y1 = node_at[tuple(edge["from"])]
        x2, y2 = node_at[tuple(edge["to"])]
        style = edge.get("style", "fork")
        route = edge.get("route")
        if style == "fork":
            stroke, marker, width, dash = PEN, "arrow-pen", 1.9, ""
        elif style == "back":
            stroke, marker, width, dash = MUTED, "arrow-muted", 1.9, ' stroke-dasharray="6 5"'
        elif style == "urgent":
            stroke, marker, width, dash = RED, "arrow-red", 2.0, ""
        else:
            stroke, marker, width, dash = INK, "arrow-ink", 2.0, ""

        target_offset = 11 if edge.get("to_kind") == "release" else 13
        if route == "left":
            path = (
                f"M {x1:g} {y1:g} "
                f"C {x1 - 26:g} {y1 + 22:g}, {LEFT_ROUTE_X:g} {y1 + 26:g}, {LEFT_ROUTE_X:g} {y1 + 68:g} "
                f"L {LEFT_ROUTE_X:g} {y2 - 44:g} "
                f"C {LEFT_ROUTE_X:g} {y2 - 16:g}, {LEFT_ROUTE_X + 34:g} {y2:g}, {x2 - 46:g} {y2:g} "
                f"L {x2 - 16:g} {y2:g}"
            )
        elif y2 > y1:
            path = (
                f"M {x1:g} {y1 + 13:g} "
                f"C {x1:g} {y1 + 44:g}, {x2:g} {y2 - 44:g}, {x2:g} {y2 - target_offset:g}"
            )
        else:
            path = (
                f"M {x1:g} {y1 - 13:g} "
                f"C {x1:g} {y1 - 44:g}, {x2:g} {y2 + 44:g}, {x2:g} {y2 + target_offset:g}"
            )
        out.append(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width:g}"{dash} '
            f'marker-end="url(#{marker})"/>'
        )
        if edge.get("label"):
            lx, ly = edge["label_xy"]
            text = edge["label"]
            pill_w = text_width_estimate(text, 10.5) + 14
            if style == "urgent":
                text_color = RED
            elif style == "back":
                text_color = MUTED
            elif style == "fork":
                text_color = PEN
            else:
                text_color = INK
            out.append(
                f'<rect x="{lx - pill_w / 2:g}" y="{ly - 9:g}" width="{pill_w:g}" height="18" '
                f'fill="{NOTE}" stroke="{PAPER}" stroke-width="1"/>'
            )
            out.append(
                f'<text x="{lx:g}" y="{ly + 3.8:g}" font-family="{BODY}" font-size="10.5" '
                f'font-weight="600" fill="{text_color}" text-anchor="middle">{escape(text)}</text>'
            )

    # Small release path close to the main branch line: main builds move
    # through optional build validation to UAT and Production.
    release_label_y = ROW_TOP + 16
    release_y = ROW_TOP + 26
    out.append(
        f'<text x="{LINE_START}" y="{release_label_y:g}" font-family="{MONO}" '
        f'font-size="9.5" font-weight="700" fill="{MUTED}" letter-spacing="0.4">'
        'RELEASE PATH FROM MAIN</text>'
    )
    release_cards = [
        ("From main", "source"),
        ("Build validation (optional)", "validation"),
        ("UAT", "test"),
        ("Production", "prod"),
    ]
    cursor_x = LINE_START
    first_card_center = 0.0
    for index, (label, kind) in enumerate(release_cards):
        card_w = text_width_estimate(label, 10.5) + 26
        if kind == "source":
            fill, stroke, text_color, dash = NOTE, INK, INK, ""
        elif kind == "validation":
            fill, stroke, text_color, dash = NOTE, LANE_BORDER, TEXT_SOFT, ' stroke-dasharray="5 4"'
        elif kind == "test":
            fill, stroke, text_color, dash = HILITE_SOFT, HILITE_BORDER, HILITE_TEXT, ""
        else:
            fill, stroke, text_color, dash = INK, INK, "#fffdf4", ""
        if index == 0:
            first_card_center = cursor_x + card_w / 2
        out.append(
            f'<rect x="{cursor_x:g}" y="{release_y:g}" width="{card_w:g}" '
            f'height="{RELEASE_HEIGHT}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{dash}/>'
        )
        out.append(
            f'<text x="{cursor_x + card_w / 2:g}" y="{release_y + 19:g}" font-family="{BODY}" '
            f'font-size="10.5" font-weight="600" fill="{text_color}" text-anchor="middle">'
            f'{escape(label)}</text>'
        )
        if index < len(release_cards) - 1:
            arrow_start = cursor_x + card_w + 5
            arrow_end = cursor_x + card_w + 23
            out.append(
                f'<line x1="{arrow_start:g}" y1="{release_y + RELEASE_HEIGHT / 2:g}" '
                f'x2="{arrow_end:g}" y2="{release_y + RELEASE_HEIGHT / 2:g}" stroke="{INK}" '
                'stroke-width="1.7" marker-end="url(#arrow-ink)"/>'
            )
            cursor_x += card_w + 28
        else:
            cursor_x += card_w
    # Tether the release path to the main branch line directly below it.
    out.append(
        f'<line x1="{first_card_center:g}" y1="{release_y + RELEASE_HEIGHT:g}" '
        f'x2="{first_card_center:g}" y2="{ROW_TOP + LINE_OFFSET:g}" stroke="{MUTED}" '
        'stroke-width="1.2" stroke-dasharray="3 4"/>'
    )
    out.append(
        f'<circle cx="{first_card_center:g}" cy="{ROW_TOP + LINE_OFFSET:g}" r="2.6" fill="{MUTED}"/>'
    )

    out.append(
        f'<rect x="{CARD_LEFT}" y="{footer_top:g}" width="{LINE_END - CARD_LEFT}" '
        f'height="{footer_height}" fill="{HILITE_SOFT}" stroke="{HILITE_BORDER}" stroke-width="1.4"/>'
    )
    first_baseline = footer_top + (footer_height / 2) - (len(footer_lines) - 1) * 9 + 4.5
    for index, line in enumerate(footer_lines):
        out.append(
            f'<text x="{(CARD_LEFT + LINE_END) / 2:g}" y="{first_baseline + index * 17:g}" '
            f'font-family="{BODY}" font-size="13" font-weight="600" fill="{HILITE_TEXT}" '
            f'text-anchor="middle">{escape(line)}</text>'
        )

    out.append("</svg>")
    return "\n".join(out) + "\n"


DIAGRAMS = [
    {
        "slug": "branching-single-main",
        "title": "Start with a shared environment (single branch with no isolation)",
        "subtitle": "One environment mixes parallel work before it reaches main",
        "desc": "A single main branch line beside one red Dev-main environment badge. Maker A and Maker B both point into Dev-main, and commits show change A, then A mixed with in-progress B. An optional Test-main target below the branch line shows the development branch can deploy during development. Above main, a release path runs from main through optional build validation and UAT to Production.",
        "footer": "With one branch and one environment, there's nowhere to keep parallel changes apart.",
        "lanes": [
            {
                "id": "main",
                "name": "main",
                "role": "the only branch, unprotected",
                "actors": ["Maker A", "Maker B"],
                "test_env": "Test-main",
                "env": {
                    "title": "Dev-main",
                    "lines": ["Shared by every maker", "No isolation possible"],
                    "kind": "warn",
                    "icon": "users",
                },
                "nodes": [
                    {"id": "m1", "x": 500, "label": "1", "caption": "change A"},
                    {"id": "m2", "x": 710, "label": "2", "caption": "A + in-progress B"},
                    {"id": "m3", "x": 920, "label": "3", "caption": "later export"},
                ],
            }
        ],
        "edges": [],
    },
    {
        "slug": "branching-develop-main",
        "title": "Add pull-request review (develop and main)",
        "subtitle": "Review protects main; one shared Dev environment still mixes work",
        "desc": "Git branch diagram with protected main above develop. Main has no development environment and shows release tags only. Maker A and Maker B both point into the shared Dev-shared environment. Develop forks from a release tag, carries changes A, B and C, and merges to main through pull-request review and checks. Develop has its own optional Test-develop target for deployments during development. Above main, a release path runs from main through optional build validation and UAT to Production.",
        "footer": "PR review gates source; the shared Dev environment still mixes parallel edits.",
        "lanes": [
            {
                "id": "main",
                "name": "main",
                "role": "protected, releasable",
                "env": {
                    "title": "No dev environment",
                    "lines": ["Protected by review", "CI builds releases"],
                    "kind": "soft",
                    "icon": "lock",
                },
                "nodes": [
                    {"id": "m0", "x": 500, "kind": "release", "caption": "released"},
                    {"id": "m1", "x": 920, "kind": "release", "caption": "next release"},
                ],
            },
            {
                "id": "develop",
                "name": "develop",
                "role": "integration branch",
                "actors": ["Maker A", "Maker B"],
                "test_env": "Test-develop",
                "env": {
                    "title": "Dev-shared",
                    "lines": ["One environment for develop", "Concurrent edits mix on export"],
                    "kind": "gold",
                    "icon": "users",
                },
                "nodes": [
                    {"id": "d1", "x": 500, "label": "A", "caption": "change A"},
                    {"id": "d2", "x": 710, "label": "B", "caption": "change B"},
                    {"id": "d3", "x": 920, "label": "C", "caption": "ready for review"},
                ],
            },
        ],
        "edges": [
            {
                "from": ("main", "m0"),
                "to": ("develop", "d1"),
                "style": "fork",
                "to_kind": "commit",
                "label": "branch",
                "label_xy": (500, 270),
            },
            {
                "from": ("develop", "d3"),
                "to": ("main", "m1"),
                "style": "merge",
                "to_kind": "release",
                "label": "PR review + checks",
                "label_xy": (920, 270),
            },
        ],
    },
    {
        "slug": "branching-hotfix-streams",
        "title": "Run a parallel hotfix stream (develop, hotfix and main)",
        "subtitle": "Two streams, each with its own development environment",
        "desc": "Git branch diagram with protected main above develop and hotfix. The development team points into Dev-develop, while an on-call developer points into a separate Dev-hotfix. Hotfix branches from a released tag, merges urgently to main, then merges back into develop before the next normal release. Develop has its own optional Test-develop target and hotfix has its own optional Test-hotfix target for deployments during development. Above main, a release path runs from main through optional build validation and UAT to Production.",
        "footer": "Two streams, two environments: merge the fix back so the next release keeps it.",
        "lanes": [
            {
                "id": "main",
                "name": "main",
                "role": "protected, releasable",
                "env": {
                    "title": "No dev environment",
                    "lines": ["Protected by review", "CI builds releases"],
                    "kind": "soft",
                    "icon": "lock",
                },
                "nodes": [
                    {"id": "m0", "x": 500, "kind": "release", "caption": "released"},
                    {"id": "m1", "x": 850, "kind": "release", "caption": "urgent release"},
                    {"id": "m2", "x": 950, "kind": "release", "caption": "next release"},
                ],
            },
            {
                "id": "develop",
                "name": "develop",
                "role": "ongoing work",
                "actors": ["Development team"],
                "test_env": "Test-develop",
                "env": {
                    "title": "Dev-develop",
                    "lines": ["Normal work and integration", "One stream at a time"],
                    "kind": "gold",
                    "icon": "branch",
                },
                "nodes": [
                    {"id": "d1", "x": 500, "label": "A", "caption": "normal work"},
                    {"id": "d2", "x": 660, "label": "B", "caption": "more work"},
                    {"id": "d3", "x": 810, "label": "C", "caption": "ready"},
                    {"id": "d4", "x": 950, "label": "D"},
                ],
            },
            {
                "id": "hotfix",
                "name": "hotfix",
                "role": "from the released tag",
                "variant": "hotfix",
                "actors": ["On-call developer"],
                "test_env": "Test-hotfix",
                "env": {
                    "title": "Dev-hotfix",
                    "lines": ["From released source", "Urgent fix only"],
                    "kind": "gold",
                    "icon": "warning",
                },
                "nodes": [
                    {"id": "h1", "x": 640, "label": "F", "caption": "urgent fix"},
                    {"id": "h2", "x": 850, "label": "F2", "caption": "ready"},
                ],
            },
        ],
        "edges": [
            {
                "from": ("main", "m0"),
                "to": ("develop", "d1"),
                "style": "fork",
                "to_kind": "commit",
                "label": "branch",
                "label_xy": (500, 270),
            },
            {
                "from": ("main", "m0"),
                "to": ("hotfix", "h1"),
                "style": "fork",
                "route": "left",
                "to_kind": "commit",
                "label": "branch for hotfix",
                "label_xy": (425, 502),
            },
            {
                "from": ("hotfix", "h2"),
                "to": ("main", "m1"),
                "style": "urgent",
                "to_kind": "release",
                "label": "urgent PR + checks",
                "label_xy": (820, 270),
            },
            {
                "from": ("hotfix", "h2"),
                "to": ("develop", "d4"),
                "style": "back",
                "to_kind": "commit",
                "label": "merge fix back",
                "label_xy": (920, 470),
            },
            {
                "from": ("develop", "d4"),
                "to": ("main", "m2"),
                "style": "merge",
                "to_kind": "release",
                "label": "normal PR + checks",
                "label_xy": (955, 270),
            },
        ],
    },
    {
        "slug": "branching-feature-isolation",
        "title": "Isolate every change (feature branches with full isolation)",
        "subtitle": "One branch and one environment per change; merge through review",
        "desc": "Git branch diagram with protected main above two independent feature branches, feature/a and feature/b. Maker A points into Dev-feature/a and Maker B points into Dev-feature/b. Each feature merges back to main through pull-request review and checks; main shows release tags only. Feature/a has its own optional Test-feature/a target and feature/b has its own optional Test-feature/b target for deployments during development. Above main, a release path runs from main through optional build validation and UAT to Production.",
        "footer": "Each active branch gets its own environment; merge by PR, then retire both.",
        "lanes": [
            {
                "id": "main",
                "name": "main",
                "role": "protected, releasable",
                "env": {
                    "title": "No dev environment",
                    "lines": ["Protected by review", "CI builds releases"],
                    "kind": "soft",
                    "icon": "lock",
                },
                "nodes": [
                    {"id": "m0", "x": 500, "kind": "release", "caption": "released"},
                    {"id": "m1", "x": 740, "kind": "release", "caption": "change A merged"},
                    {"id": "m2", "x": 940, "kind": "release", "caption": "change B merged"},
                ],
            },
            {
                "id": "feature-a",
                "name": "feature/a",
                "role": "short-lived branch for change A",
                "actors": ["Maker A"],
                "test_env": "Test-feature/a",
                "env": {
                    "title": "Dev-feature/a",
                    "lines": ["Isolated to change A", "Retire after merge"],
                    "kind": "gold",
                    "icon": "branch",
                },
                "nodes": [
                    {"id": "a1", "x": 560, "label": "A", "caption": "change A"},
                    {"id": "a2", "x": 740, "label": "A2", "caption": "ready"},
                ],
            },
            {
                "id": "feature-b",
                "name": "feature/b",
                "role": "short-lived branch for change B",
                "actors": ["Maker B"],
                "test_env": "Test-feature/b",
                "env": {
                    "title": "Dev-feature/b",
                    "lines": ["Isolated to change B", "Retire after merge"],
                    "kind": "gold",
                    "icon": "branch",
                },
                "nodes": [
                    {"id": "b1", "x": 630, "label": "B", "caption": "change B"},
                    {"id": "b2", "x": 940, "label": "B2", "caption": "ready"},
                ],
            },
        ],
        "edges": [
            {
                "from": ("main", "m0"),
                "to": ("feature-a", "a1"),
                "style": "fork",
                "to_kind": "commit",
                "label": "branch for feature/a",
                "label_xy": (580, 270),
            },
            {
                "from": ("main", "m0"),
                "to": ("feature-b", "b1"),
                "style": "fork",
                "route": "left",
                "to_kind": "commit",
                "label": "branch for feature/b",
                "label_xy": (430, 404),
            },
            {
                "from": ("feature-a", "a2"),
                "to": ("main", "m1"),
                "style": "merge",
                "to_kind": "release",
                "label": "PR + checks",
                "label_xy": (740, 270),
            },
            {
                "from": ("feature-b", "b2"),
                "to": ("main", "m2"),
                "style": "merge",
                "to_kind": "release",
                "label": "PR + checks",
                "label_xy": (940, 270),
            },
        ],
    },
]


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in DIAGRAMS:
        output = OUTPUT_DIR / f"{spec['slug']}.svg"
        output.write_text(render(spec), encoding="utf-8", newline="\n")
        print(f"Wrote {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
