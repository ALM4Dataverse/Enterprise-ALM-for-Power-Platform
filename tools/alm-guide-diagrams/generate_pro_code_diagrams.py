#!/usr/bin/env python3
"""Generate the Modern Technical Press briefing infographics for the ALM guide.

The five diagrams in this module are composed directly as SVG because they use
visual structures - a support matrix, a check ladder, a review funnel, a staged
roadmap and a measure grid - that are clearer than a generic graph layout. They
share the guide's navy, teal and amber palette and its Georgia/Segoe UI type.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_icons import PATHS as ICON_PATHS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"

INK = "#10233f"
PEN = "#0d7668"
PAPER = "#f7f9f8"
NOTE = "#ffffff"
SOFT = "#f1f5f4"
SOFT_BORDER = "#b8c7cd"
MUTED = "#60707e"
TEXT_SOFT = "#2d3f56"
AMBER = "#c47a1a"
AMBER_SOFT = "#fbf2e2"
AMBER_BORDER = "#ead2a8"
AMBER_TEXT = "#7a4d0c"
TEAL_SOFT = "#e3f2ef"
TEAL_BORDER = "#b7d9d2"
TEAL_TEXT = "#085c51"
LANE_BORDER = "#b8c7cd"
SERIF = "Georgia, 'Times New Roman', serif"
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


def icon_use(name: str, x: float, y: float, size: float, color: str) -> str:
    return (
        f'<g transform="translate({x:g} {y:g}) scale({size / 24:.4f})" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f"{ICON_PATHS[name]}</g>"
    )


def text_lines(
    x: float,
    y: float,
    lines: list[str],
    size: float = 14,
    fill: str = TEXT_SOFT,
    anchor: str = "start",
    weight: str = "400",
    family: str = BODY,
    leading: float | None = None,
) -> str:
    step = leading if leading is not None else size * 1.35
    return "".join(
        f'<text x="{x:g}" y="{y + i * step:g}" font-family="{family}" font-size="{size:g}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )


def frame(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">',
        f"<title>{escape(title)}</title>",
        f"<desc>{escape(subtitle)}</desc>",
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<text x="{width / 2:g}" y="50" font-family="{SERIF}" font-size="29" font-weight="700" fill="{INK}" text-anchor="middle">{escape(title)}</text>',
        f'<line x1="{width / 2 - 34:g}" y1="62" x2="{width / 2 + 34:g}" y2="62" stroke="{PEN}" stroke-width="3"/>',
        f'<text x="{width / 2:g}" y="88" font-family="{BODY}" font-size="13.5" fill="{TEXT_SOFT}" text-anchor="middle">{escape(subtitle)}</text>',
    ]


def rounded_card(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = NOTE,
    stroke: str = INK,
    stroke_width: float = 2,
    radius: float = 8,
    shadow: bool = True,
) -> list[str]:
    parts: list[str] = []
    if shadow:
        parts.append(
            f'<rect x="{x + 3:g}" y="{y + 4:g}" width="{w:g}" height="{h:g}" rx="{radius:g}" fill="{INK}" opacity="0.10"/>'
        )
    parts.append(
        f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius:g}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width:g}"/>'
    )
    return parts


def support_matrix() -> str:
    w, h = 1040, 690
    parts = frame(w, h, "Match support to experience and impact", "Use support as a moving scaffold, not a permanent label on a person")
    left, top = 150, 150
    cell_w, cell_h = 390, 205
    gap = 16
    cells = [
        (
            left,
            top,
            TEAL_SOFT,
            TEAL_BORDER,
            TEAL_TEXT,
            "New to pro-code · higher impact",
            "Break the change down, pair with an owner and agree validation and recovery before starting.",
            "mentor",
        ),
        (
            left + cell_w + gap,
            top,
            NOTE,
            INK,
            INK,
            "Experienced · higher impact",
            "Normal workflow plus risk-based review and validation. Use the change as a teaching example.",
            "users",
        ),
        (
            left,
            top + cell_h + gap,
            NOTE,
            INK,
            INK,
            "New to pro-code · lower impact",
            "Guided template, plain-language checks, a branch and practice in a non-production environment.",
            "folder",
        ),
        (
            left + cell_w + gap,
            top + cell_h + gap,
            SOFT,
            SOFT_BORDER,
            INK,
            "Experienced · lower impact",
            "Standard checks and review. Free up support time for a contributor who needs it.",
            "gear",
        ),
    ]
    for x, y, fill, stroke, text_color, title, body, icon_name in cells:
        parts.extend(rounded_card(x, y, cell_w, cell_h, fill, stroke, 2))
        parts.append(icon_use(icon_name, x + 20, y + 20, 26, text_color))
        parts.append(text_lines(x + 56, y + 36, wrap(title, 32), 16, text_color, weight="700"))
        parts.append(text_lines(x + 20, y + 92, wrap(body, 46), 14, text_color, leading=20))
    # Axis labels.
    parts.append(
        f'<text x="{left + cell_w + gap / 2:g}" y="124" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle" letter-spacing="0.6">HIGHER POTENTIAL IMPACT</text>'
    )
    parts.append(
        f'<text x="{left + cell_w + gap / 2:g}" y="{top + cell_h * 2 + gap + 42:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle" letter-spacing="0.6">LOWER POTENTIAL IMPACT</text>'
    )
    parts.append(
        f'<text x="40" y="{top + cell_h + gap / 2 + 4:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 40 {top + cell_h + gap / 2:g})" letter-spacing="0.6">EXPERIENCE WITH PRO-CODE</text>'
    )
    parts.append(
        f'<text x="{left + 88:g}" y="{top + cell_h * 2 + gap + 76:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle" letter-spacing="0.6">NEWER</text>'
    )
    parts.append(
        f'<text x="{left + cell_w * 2 + gap - 88:g}" y="{top + cell_h * 2 + gap + 76:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle" letter-spacing="0.6">MORE EXPERIENCED</text>'
    )
    parts.append(
        f'<rect x="{left:g}" y="{top + cell_h * 2 + gap + 96:g}" width="{cell_w * 2 + gap:g}" height="42" rx="6" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(
        text_lines(
            left + (cell_w * 2 + gap) / 2,
            top + cell_h * 2 + gap + 122,
            ["The support should move with the person and the change."],
            14,
            AMBER_TEXT,
            anchor="middle",
            weight="700",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def guardrail_ladder() -> str:
    w, h = 1160, 760
    parts = frame(
        w,
        h,
        "Layered checks, cheapest first",
        "Each layer answers a different question; no single layer proves a release works",
    )
    rows = [
        ("1", "FAST", "Static analysis and linting", "Known bad patterns in source, quickly and deterministically", "Business logic or deployability", "code", NOTE, INK),
        ("2", "FAST", "Unit tests and test doubles", "Business logic and edge cases without a shared environment", "Real security roles, query limits or target behaviour", "test", NOTE, INK),
        ("3", "FAST", "Repository and configuration warnings", "Missing mappings, unsupported settings, advisory dependencies", "That the environment is ready or the release is approved", "warning", TEAL_SOFT, TEAL_BORDER),
        ("4", "FAST", "Pull-request build validation", "The change builds and passes checks before merge", "Deployment success or user outcome", "validate", NOTE, INK),
        ("5", "PACKAGE", "Solution Checker and package checks", "Component and registration best practice in the packed solution", "Your business logic or target configuration", "package", NOTE, INK),
        ("6", "SLOW", "Deployment validation and environment tests", "Import, upgrade, integration and user journeys on real targets", "That every production condition has been covered", "database", AMBER_SOFT, AMBER_BORDER),
        ("7", "JUDGEMENT", "Human approval and observation", "Whether risk is acceptable and the outcome is healthy", "A guarantee against every defect or incident", "approval", INK, INK),
    ]
    x = 50
    y = 122
    row_h = 76
    gap = 8
    for number, speed, title, catches, misses, icon_name, fill, stroke in rows:
        dark = fill == INK
        title_color = "#ffffff" if dark else INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        muted_color = "#a7d9d0" if dark else MUTED
        parts.extend(rounded_card(x, y, w - 100, row_h, fill, stroke, 1.8, 8, shadow=not dark))
        icon_color = "#a7d9d0" if dark else INK
        parts.append(icon_use(icon_name, x + 18, y + 22, 26, icon_color))
        parts.append(
            f'<text x="{x + 54:g}" y="{y + 28:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{muted_color}" letter-spacing="0.5">{number} · {speed}</text>'
        )
        parts.append(text_lines(x + 54, y + 50, wrap(title, 38), 14.5, title_color, weight="700", leading=17))
        # catches and misses columns
        col2 = x + 390
        col3 = x + 760
        parts.append(text_lines(col2 - 30, y + 16, ["CATCHES"], 9.5, muted_color, weight="700", family=MONO, leading=12))
        parts.append(text_lines(col3 - 30, y + 16, ["CANNOT PROVE"], 9.5, muted_color, weight="700", family=MONO, leading=12))
        parts.append(text_lines(col2, y + 36, wrap(catches, 42), 12.5, body_color, leading=16))
        parts.append(text_lines(col3, y + 36, wrap(misses, 36), 12.5, body_color, leading=16))
        y += row_h + gap
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def review_funnel() -> str:
    w, h = 1100, 660
    parts = frame(
        w,
        h,
        "Review funnel at agent speed",
        "Checks handle repeatable verification so people can focus on intent, design and risk",
    )
    cx = 430
    bands = [
        (136, 700, 92, SOFT, SOFT_BORDER, INK, "MANY PROPOSED CHANGES", "Branches, drafts and pull requests from people and agents", "agent"),
        (236, 590, 92, TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "AUTOMATED CHECKS", "Static analysis · unit tests with test doubles · configuration warnings · PR build validation · package checks", "validate"),
        (336, 455, 104, NOTE, INK, INK, "HUMAN REVIEW", "Intent, design, blast radius, ownership and whether the evidence is sufficient", "eye"),
        (448, 300, 112, INK, INK, "#ffffff", "APPROVAL, DEPLOY AND OBSERVE", "Risk accepted · same build promoted · production health checked", "flag"),
    ]
    for y, width, height, fill, stroke, text_color, label, body, icon_name in bands:
        top_w = width
        bottom_w = width * 0.82
        top_y = y
        bottom_y = y + height
        pts = [
            (cx - top_w / 2, top_y),
            (cx + top_w / 2, top_y),
            (cx + bottom_w / 2, bottom_y),
            (cx - bottom_w / 2, bottom_y),
        ]
        points = " ".join(f"{px:g},{py:g}" for px, py in pts)
        parts.append(f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        light = text_color == "#ffffff"
        sub_color = "#dbe8ec" if light else TEXT_SOFT
        label_color = "#a7d9d0" if light else (TEAL_TEXT if fill == TEAL_SOFT else MUTED)
        parts.append(icon_use(icon_name, cx - width / 2 + 24, top_y + 24, 28, "#a7d9d0" if light else INK))
        parts.append(
            f'<text x="{cx:g}" y="{top_y + 34:g}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{label_color}" text-anchor="middle" letter-spacing="0.7">{label}</text>'
        )
        body_lines = wrap(body, 72 if width > 500 else 48)
        parts.append(text_lines(cx, top_y + 58, body_lines, 13 if width > 400 else 12, sub_color, anchor="middle", leading=17))
    # Side notes.
    notes = [
        (188, "Fast, repeatable and detached from shared environments"),
        (300, "Scarce reviewer attention goes to substance, not syntax"),
        (424, "A green build is evidence, not approval"),
    ]
    for y, label in notes:
        parts.append(
            f'<line x1="800" y1="{y:g}" x2="846" y2="{y:g}" stroke="{SOFT_BORDER}" stroke-width="1.5" stroke-dasharray="4 4"/>'
        )
        parts.append(
            text_lines(858, y - 16, wrap(label, 26), 12.5, TEXT_SOFT, leading=17)
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def adoption_roadmap() -> str:
    w, h = 1140, 590
    parts = frame(
        w,
        h,
        "A staged path, not a big-bang change",
        "Build evidence with one team, then scale through the shared implementation",
    )
    stages = [
        ("1", "Agree source and baseline", "Pick one application. Name the authoritative source and its owner. Map the current route and recovery plan.", "Evidence: rebuildable source and a known route", "scale", NOTE, INK),
        ("2", "Add fast checks and support rails", "Static analysis, tests, pull-request validation, templates, guided setup and plain-language feedback.", "Evidence: checks fail for the right reasons", "validate", TEAL_SOFT, TEAL_BORDER),
        ("3", "Pilot with one team", "Make real changes through a non-production path. Pair with contributors who are new to pro-code and learn where support strains.", "Evidence: the team can review, deploy and recover", "mentor", AMBER_SOFT, AMBER_BORDER),
        ("4", "Scale through shared implementation", "Keep application repositories thin and pinned to shared templates. Improve defaults and review team signals.", "Evidence: more teams supported without bespoke pipelines", "pipeline", INK, INK),
    ]
    card_w = 250
    gap = 18
    x = 42
    y = 150
    card_h = 302
    line_y = 132
    parts.append(f'<line x1="60" y1="{line_y}" x2="{w - 60}" y2="{line_y}" stroke="{SOFT_BORDER}" stroke-width="2"/>')
    for number, title, body, evidence, icon_name, fill, stroke in stages:
        dark = fill == INK
        title_color = "#ffffff" if dark else INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        muted_color = "#a7d9d0" if dark else MUTED
        parts.extend(rounded_card(x, y, card_w, card_h, fill, stroke, 2, 8, shadow=not dark))
        cx = x + card_w / 2
        parts.append(f'<circle cx="{cx:g}" cy="{line_y:g}" r="15" fill="{PEN if not dark else INK}" stroke="{PAPER}" stroke-width="3"/>')
        parts.append(
            f'<text x="{cx:g}" y="{line_y + 4:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="#ffffff" text-anchor="middle">{number}</text>'
        )
        parts.append(icon_use(icon_name, cx - 14, y + 18, 28, "#a7d9d0" if dark else INK))
        parts.append(
            f'<text x="{cx:g}" y="{y + 66:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{muted_color}" text-anchor="middle" letter-spacing="0.5">STAGE {number}</text>'
        )
        parts.append(text_lines(cx, y + 92, wrap(title, 24), 15, title_color, anchor="middle", weight="700", leading=19))
        parts.append(text_lines(x + 18, y + 150, wrap(body, 32), 12.5, body_color, leading=18))
        parts.append(
            f'<line x1="{x + 18:g}" y1="{y + card_h - 72:g}" x2="{x + card_w - 18:g}" y2="{y + card_h - 72:g}" stroke="{stroke}" stroke-width="1" opacity="0.45"/>'
        )
        parts.append(text_lines(x + 18, y + card_h - 48, wrap(evidence, 29), 11.5, muted_color, weight="700", leading=16))
        x += card_w + gap
    parts.append(
        text_lines(
            w / 2,
            520,
            ["No fixed calendar: each stage produces evidence that the next stage can build on."],
            13.5,
            TEXT_SOFT,
            anchor="middle",
            weight="600",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def team_measures() -> str:
    w, h = 1120, 670
    parts = frame(
        w,
        h,
        "Six signals to watch over time",
        "Use trends to find bottlenecks and support needs, not to rank individuals",
    )
    measures = [
        ("Change lead time", "Accepted change to production, and where work waits.", "clock", NOTE, INK),
        ("Review turnaround", "Waiting pull requests and reviewer load.", "eye", TEAL_SOFT, TEAL_BORDER),
        ("First-pass check success", "How often changes pass without rework or confusing failures.", "validate", NOTE, INK),
        ("Escaped defects and recovery", "Failed deployments, incidents, near misses and restore drills.", "recover", AMBER_SOFT, AMBER_BORDER),
        ("Active suppressions", "Count, scope, age and justification of warnings being ignored.", "warning", NOTE, INK),
        ("Onboarding and confidence", "Time to a first safe change, and whether newcomers get help.", "mentor", NOTE, INK),
    ]
    start_x, start_y = 46, 132
    card_w, card_h = 326, 208
    gap_x, gap_y = 18, 16
    for index, (title, body, icon_name, fill, stroke) in enumerate(measures):
        col = index % 3
        row = index // 3
        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        parts.extend(rounded_card(x, y, card_w, card_h, fill, stroke, 1.8))
        parts.append(icon_use(icon_name, x + 20, y + 20, 26, INK))
        parts.append(
            f'<text x="{x + card_w - 20:g}" y="{y + 36:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{MUTED}" text-anchor="end" letter-spacing="0.5">{index + 1:02d}</text>'
        )
        parts.append(text_lines(x + 20, y + 76, wrap(title, 28), 16.5, INK, weight="700", leading=20))
        parts.append(text_lines(x + 20, y + 126, wrap(body, 38), 13.5, TEXT_SOFT, leading=18))
    parts.append(
        f'<rect x="46" y="{start_y + 2 * (card_h + gap_y) + 8:g}" width="{w - 92:g}" height="40" rx="6" fill="{TEAL_SOFT}" stroke="{TEAL_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(
        text_lines(
            w / 2,
            start_y + 2 * (card_h + gap_y) + 34,
            ["Signals are conversation starters. Avoid turning them into an individual performance league table."],
            13.5,
            TEAL_TEXT,
            anchor="middle",
            weight="700",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def agent_authority_matrix() -> str:
    w, h = 1120, 720
    parts = frame(w, h, "Who may do what with AI tooling", "Authority is explicit: an assistant cannot approve its own work or inherit deployment rights")
    left = 70
    action_w = 270
    col_w = 245
    gap = 12
    top = 132
    header_h = 70
    row_h = 62
    row_gap = 8
    actors = [
        ("AI assistant or agent", "agent"),
        ("Human operator or team", "users"),
        ("Deployment pipeline", "pipeline"),
    ]
    parts.append(
        f'<text x="{left:g}" y="{top + 42:g}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{MUTED}" letter-spacing="0.6">ACTION</text>'
    )
    for index, (name, icon_name) in enumerate(actors):
        x = left + action_w + gap + index * (col_w + gap)
        parts.extend(rounded_card(x, top, col_w, header_h, NOTE, INK, 1.8, 8, shadow=False))
        parts.append(icon_use(icon_name, x + 14, top + 21, 24, INK))
        parts.append(
            f'<text x="{x + 48:g}" y="{top + 34:g}" font-family="{BODY}" font-size="15" font-weight="700" fill="{INK}">{escape(name)}</text>'
        )
    # status styles: (label, detail, fill, stroke, text colour)
    yes = ("APPLIED", "Within scoped access", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT)
    human = ("HUMAN DECISION", "Explicit approval or entry", INK, INK, "#ffffff")
    no = ("NO", "Not delegated to this actor", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT)
    rows = [
        (
            "Read task-scoped context",
            ("SCOPED READ", "Only files and state the task needs", NOTE, INK, INK),
            human,
            no,
        ),
        (
            "Propose a validated plan",
            ("PROPOSED", "From registered actions only", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
            ("REVIEW", "Accept, change or reject", NOTE, INK, INK),
            no,
        ),
        (
            "Edit repository source",
            ("PROPOSAL ONLY", "Prepare a branch or pull request", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
            ("REVIEW & MERGE", "Code owner reviews the diff", INK, INK, "#ffffff"),
            ("REVIEWED AS SOURCE", "Generated files stay machine-managed", NOTE, INK, INK),
        ),
        (
            "Approve plan or repo edit",
            no,
            ("HUMAN ONLY", "High-risk steps and file edits confirmed", INK, INK, "#ffffff"),
            no,
        ),
        (
            "Access secrets or credentials",
            ("NEVER IN PROMPT", "Secrets stay out of plans and logs", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT),
            ("MANUAL ENTRY", "Operator enters values into the real store", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
            ("SCOPED SECRET STORE", "Short-lived, per-environment access", NOTE, INK, INK),
        ),
        (
            "Deploy to a target",
            no,
            ("APPROVE, NOT DEPLOY", "Risk acceptance before release", NOTE, INK, INK),
            ("YES - APPROVED BUILD", "Target settings and environment identity", INK, INK, "#ffffff"),
        ),
    ]
    y = top + header_h + 12
    for action, ai_cell, human_cell, pipeline_cell in rows:
        parts.extend(rounded_card(left, y, action_w, row_h, SOFT, SOFT_BORDER, 1.4, 6, shadow=False))
        parts.append(text_lines(left + 16, y + 35, wrap(action, 30), 14, INK, weight="700"))
        for index, cell in enumerate((ai_cell, human_cell, pipeline_cell)):
            x = left + action_w + gap + index * (col_w + gap)
            label, detail, fill, stroke, text_color = cell
            parts.extend(rounded_card(x, y, col_w, row_h, fill, stroke, 1.5, 6, shadow=False))
            light = text_color == "#ffffff"
            label_color = "#a7d9d0" if light else (TEAL_TEXT if label in ("APPLIED", "PROPOSED", "PROPOSAL ONLY", "SCOPED READ", "MANUAL ENTRY") else text_color)
            detail_color = "#dbe8ec" if light else TEXT_SOFT
            parts.append(
                f'<text x="{x + 14:g}" y="{y + 23:g}" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{label_color}" letter-spacing="0.4">{escape(label)}</text>'
            )
            parts.append(text_lines(x + 14, y + 43, wrap(detail, 31), 12, detail_color))
        y += row_h + row_gap
    parts.append(
        text_lines(
            w / 2,
            y + 28,
            ["Review the matrix with your team whenever an assistant, agent or MCP endpoint is enabled."],
            13.5,
            TEXT_SOFT,
            anchor="middle",
            weight="600",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def confirmation_fatigue() -> str:
    w, h = 1160, 700
    parts = frame(
        w,
        h,
        "Why approval prompts are not a security control",
        "When people cannot judge every generated action, design must limit the harm of a wrong click",
    )
    # Left panel: prompt-only safety under pressure.
    lx, ly, lw, lh = 52, 126, 492, 486
    parts.extend(rounded_card(lx, ly, lw, lh, NOTE, AMBER_BORDER, 2, 8))
    parts.append(
        f'<rect x="{lx:g}" y="{ly:g}" width="{lw:g}" height="42" rx="8" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("warning", lx + 16, ly + 10, 22, AMBER_TEXT))
    parts.append(
        text_lines(lx + 46, ly + 27, ["Prompts alone under delivery pressure"], 15, AMBER_TEXT, weight="700")
    )
    steps = [
        ("Many actions ask for approval", "Tool calls, source edits, setup changes and deployments", "agent"),
        ("Context is thin and repetitive", "Allow this? Continue? Approve again? The prompt looks like the last one", "clock"),
        ("Attention drops", "People who cannot assess the output learn to click through it", "eye"),
        ("A plausible wrong action passes", "A broad scope, hidden dependency or wrong target looks normal", "warning"),
        ("Security becomes hope", "Safety now depends on every person catching every subtle case", "approval"),
    ]
    sy = ly + 58
    step_h = 80
    for index, (title, detail, icon_name) in enumerate(steps):
        last = index == len(steps) - 1
        fill = AMBER_SOFT if last else SOFT
        border = AMBER_BORDER if last else SOFT_BORDER
        parts.extend(rounded_card(lx + 20, sy, lw - 40, step_h - 12, fill, border, 1.4, 6, shadow=False))
        parts.append(icon_use(icon_name, lx + 32, sy + 10, 22, AMBER_TEXT if last else INK))
        parts.append(
            f'<text x="{lx + lw - 30:g}" y="{sy + 25:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{MUTED}" text-anchor="end">{index + 1:02d}</text>'
        )
        parts.append(text_lines(lx + 66, sy + 22, wrap(title, 35), 13.5, AMBER_TEXT if last else INK, weight="700"))
        parts.append(text_lines(lx + 66, sy + 43, wrap(detail, 46), 11.5, TEXT_SOFT))
        if not last:
            parts.append(
                f'<path d="M {lx + lw / 2:g} {sy + step_h - 12:g} v 10" stroke="{AMBER}" stroke-width="2" marker-end="url(#arrow-amber)"/>'
            )
        sy += step_h
    # Right panel: controls that do not depend on perfect vigilance.
    rx, ry, rw, rh = 600, 126, 508, 486
    parts.extend(rounded_card(rx, ry, rw, rh, TEAL_SOFT, TEAL_BORDER, 2, 8))
    parts.append(
        f'<rect x="{rx:g}" y="{ry:g}" width="{rw:g}" height="42" rx="8" fill="{TEAL_SOFT}" stroke="{TEAL_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("validate", rx + 16, ry + 10, 22, TEAL_TEXT))
    parts.append(
        text_lines(rx + 46, ry + 27, ["Controls that work without perfect vigilance"], 15, TEAL_TEXT, weight="700")
    )
    controls = [
        ("Limit what can happen", "Scoped tools and identities; no standing secrets; safe defaults", "lock"),
        ("Verify automatically", "Analyzers, tests with fakes, pull-request checks and deployment validation", "validate"),
        ("Make high-risk steps deliberate", "Named owner, paired review, staged rollout and explicit environment approval", "approval"),
        ("Detect and recover", "Audit logs, monitoring, drift checks and a tested recovery plan", "recover"),
    ]
    cy = ry + 58
    card_h = 88
    for title, detail, icon_name in controls:
        parts.extend(rounded_card(rx + 20, cy, rw - 40, card_h, NOTE, TEAL_BORDER, 1.4, 6, shadow=False))
        parts.append(icon_use(icon_name, rx + 34, cy + 14, 24, TEAL_TEXT))
        parts.append(text_lines(rx + 72, cy + 28, wrap(title, 38), 14, INK, weight="700"))
        parts.append(text_lines(rx + 72, cy + 50, wrap(detail, 48), 12, TEXT_SOFT, leading=16))
        cy += card_h + 10
    # Bottom note.
    parts.append(
        f'<rect x="52" y="632" width="{w - 104}" height="44" rx="6" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(
        text_lines(
            w / 2,
            658,
            ["Use a prompt where a person can genuinely judge the decision. Design away the rest."],
            14,
            AMBER_TEXT,
            anchor="middle",
            weight="700",
        )
    )
    parts.insert(
        3,
        f'<defs><marker id="arrow-amber" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{AMBER}"/></marker></defs>',
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def spectrum_diagram() -> str:
    w, h = 1160, 640
    parts = frame(
        w,
        h,
        "Low-code and pro-code coexist",
        "A spectrum of authoring styles inside one delivery estate",
    )
    parts.append(
        f'<line x1="90" y1="146" x2="1070" y2="146" stroke="{SOFT_BORDER}" stroke-width="3"/>'
    )
    parts.append(f'<circle cx="90" cy="146" r="7" fill="{PEN}"/>')
    parts.append(f'<circle cx="1070" cy="146" r="7" fill="{INK}"/>')
    parts.append(
        f'<text x="90" y="128" font-family="{MONO}" font-size="12" font-weight="700" fill="{MUTED}" letter-spacing="0.6">MORE VISUAL</text>'
    )
    parts.append(
        f'<text x="1070" y="128" font-family="{MONO}" font-size="12" font-weight="700" fill="{MUTED}" text-anchor="end" letter-spacing="0.6">MORE CODE-FIRST</text>'
    )
    cards = [
        ("Visual makers", "Canvas apps, cloud flows and solutions edited in the portal", "gear", NOTE, INK, INK),
        ("Mixed authoring", "Agents authored in the portal or YAML; makers adding scripts", "sliders", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("Code-first projects", "Power Apps Code Apps, plug-ins, PCF controls, web resources", "code", NOTE, INK, INK),
        ("Platform as code", "Agent definitions through CLI and YAML; Bicep, Terraform, PnP templates", "terminal", NOTE, INK, INK),
        ("AI coding agents", "Speed authoring and help contributors new to pro-code join in", "agent", INK, INK, "#ffffff"),
    ]
    x = 56
    y = 190
    card_w = 194
    gap = 12
    for index, (title, body, icon_name, fill, stroke, title_color) in enumerate(cards):
        dark = fill == INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(x, y, card_w, 285, fill, stroke, 2, 8, shadow=not dark))
        parts.append(
            f'<text x="{x + 14:g}" y="{y + 26:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{"#a7d9d0" if dark else MUTED}" letter-spacing="0.4">{index + 1:02d}</text>'
        )
        parts.append(icon_use(icon_name, x + 78, y + 46, 36, "#a7d9d0" if dark else (title_color if fill == TEAL_SOFT else INK)))
        parts.append(
            text_lines(x + card_w / 2, y + 122, wrap(title, 18), 15, title_color, anchor="middle", weight="700", leading=19)
        )
        parts.append(
            text_lines(x + card_w / 2, y + 164, wrap(body, 24), 12, body_color, anchor="middle", leading=17)
        )
        x += card_w + gap
    parts.append(
        f'<rect x="56" y="510" width="{w - 112:g}" height="62" rx="8" fill="{SOFT}" stroke="{SOFT_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("layers", 76, 529, 26, INK))
    parts.append(
        text_lines(
            116,
            534,
            ["ONE SHARED RELEASE CONTRACT"],
            10.5,
            MUTED,
            weight="700",
            family=MONO,
        )
    )
    parts.append(
        text_lines(
            116,
            556,
            ["Reviewed source - build once - target settings - approval - evidence and recovery"],
            14,
            INK,
            weight="700",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def safe_onramp() -> str:
    w, h = 1160, 760
    parts = frame(
        w,
        h,
        "A safe pro-code on-ramp",
        "Small steps, clear support rails and fast feedback for contributors new to pro-code",
    )
    steps = [
        ("1", "Contributor and agent propose a small change", "Start with low-impact, well-owned work in a branch.", "agent"),
        ("2", "Work in a pull request", "The real diff and checks are visible from the first edit.", "branch"),
        ("3", "Fast checks explain problems", "Plain-language static analysis, tests and configuration warnings.", "validate"),
        ("4", "Pair or owner review of intent", "Review diff, design and risk; invite questions and explain concerns.", "mentor"),
        ("5", "Validate in a non-production environment", "Practise against realistic data with a disposable or shared-safe target.", "test"),
        ("6", "Approve and release with normal controls", "Production observation and tested recovery complete the path.", "approval"),
    ]
    positions = [
        (56, 128),
        (610, 128),
        (610, 240),
        (56, 240),
        (56, 352),
        (610, 352),
    ]
    card_w, card_h = 494, 94
    for (x, y), (number, title, body, icon_name) in zip(positions, steps):
        fill = TEAL_SOFT if number == "3" else (NOTE if number != "6" else INK)
        stroke = TEAL_BORDER if number == "3" else INK
        dark = fill == INK
        title_color = "#ffffff" if dark else INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(x, y, card_w, card_h, fill, stroke, 1.8, 8, shadow=not dark))
        parts.append(icon_use(icon_name, x + 18, y + 26, 28, "#a7d9d0" if dark else INK))
        parts.append(
            f'<text x="{x + 60:g}" y="{y + 24:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{"#a7d9d0" if dark else MUTED}" letter-spacing="0.5">STEP {number}</text>'
        )
        parts.append(text_lines(x + 60, y + 44, wrap(title, 48), 14, title_color, weight="700"))
        parts.append(text_lines(x + 60, y + 67, wrap(body, 58), 12, body_color))
    # Snake flow arrows.
    arrow = f'stroke="{INK}" stroke-width="2.4" fill="none" marker-end="url(#flow-arrow)"'
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker></defs>'
    )
    parts.append(f'<line x1="550" y1="175" x2="600" y2="175" {arrow}/>')
    parts.append(f'<line x1="857" y1="222" x2="857" y2="236" {arrow}/>')
    parts.append(f'<line x1="610" y1="287" x2="560" y2="287" {arrow}/>')
    parts.append(f'<line x1="303" y1="334" x2="303" y2="348" {arrow}/>')
    parts.append(f'<line x1="550" y1="399" x2="600" y2="399" {arrow}/>')
    # Support rails band.
    band_y = 493
    parts.extend(rounded_card(56, band_y, w - 112, 166, SOFT, SOFT_BORDER, 1.6, 8, shadow=False))
    parts.append(
        f'<text x="80" y="{band_y + 32:g}" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" letter-spacing="0.6">SUPPORT RAILS UNDER EVERY STEP</text>'
    )
    rails = [
        ("Templates and guided setup", "folder"),
        ("Pairing and a clear help route", "mentor"),
        ("Safe non-production practice", "database"),
        ("Named owner and shared glossary", "users"),
    ]
    rx = 80
    rail_w = 236
    gap = 18
    for title, icon_name in rails:
        parts.extend(rounded_card(rx, band_y + 52, rail_w, 86, NOTE, INK, 1.6, 6, shadow=False))
        parts.append(icon_use(icon_name, rx + 16, band_y + 78, 26, INK))
        parts.append(text_lines(rx + 52, band_y + 88, wrap(title, 24), 13, INK, weight="700", leading=17))
        rx += rail_w + gap
    parts.append(
        text_lines(w / 2, 718, ["Support should move with the person and the change; it is not a permanent label."], 13, TEXT_SOFT, anchor="middle", weight="600")
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def mixed_release() -> str:
    w, h = 1160, 680
    parts = frame(
        w,
        h,
        "One release path for mixed surfaces",
        "Different authoring surfaces still produce one reviewed source and one promoted artefact",
    )
    # Authoring lane.
    parts.extend(rounded_card(52, 122, w - 104, 162, SOFT, SOFT_BORDER, 1.6, 8, shadow=False))
    parts.append(
        f'<text x="76" y="150" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" letter-spacing="0.6">AUTHORING SURFACES IN ONE APPLICATION</text>'
    )
    surfaces = [
        ("Solutions and connectors", "Security roles\nCustom connectors\nConfiguration", "layers"),
        ("Code projects", "Code Apps · plug-ins\nPCF controls\nWeb resources", "code"),
        ("Agents and runtime apps", "Copilot Studio definitions\nHarness sources\nCMR apps", "agent"),
        ("Data, assets and hooks", "Fabric · Bicep\nPnP templates\nData and scripts", "database"),
    ]
    sx = 76
    sw = 240
    gap = 18
    for title, body, icon_name in surfaces:
        parts.extend(rounded_card(sx, 164, sw, 104, NOTE, INK, 1.5, 6, shadow=False))
        parts.append(icon_use(icon_name, sx + 14, 178, 24, INK))
        parts.append(text_lines(sx + 48, 194, wrap(title, 25), 13.5, INK, weight="700"))
        parts.append(text_lines(sx + 14, 222, body.split("\n"), 11.5, TEXT_SOFT, leading=15))
        sx += sw + gap
    # Flow arrow into release path.
    arrow = f'stroke="{INK}" stroke-width="2.4" fill="none" marker-end="url(#flow-arrow)"'
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker></defs>'
    )
    parts.append(f'<line x1="580" y1="284" x2="580" y2="308" {arrow}/>')
    parts.append(
        text_lines(596, 302, ["reviewed source"], 11, MUTED, weight="600")
    )
    stages = [
        ("1", "Reviewed source in Git", "One authoritative source per component", "branch", NOTE, INK, INK),
        ("2", "Pinned build once", "Pack, map and validate with locked inputs", "package", NOTE, INK, INK),
        ("3", "Immutable numbered artefact", "Dependency lock, metadata and evidence", "package", INK, INK, "#ffffff"),
        ("4", "Validate and approve", "Checks, validation and risk-based gate", "approval", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("5", "Promote and verify", "Same artefact, target settings, identity and recovery", "deploy", NOTE, INK, INK),
    ]
    stage_x = 52
    stage_w = 196
    stage_gap = 20
    stage_y = 322
    stage_h = 216
    for index, (number, title, body, icon_name, fill, stroke, text_color) in enumerate(stages):
        dark = fill == INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(stage_x, stage_y, stage_w, stage_h, fill, stroke, 1.8, 8, shadow=not dark))
        parts.append(icon_use(icon_name, stage_x + 16, stage_y + 18, 26, "#a7d9d0" if dark else (text_color if fill == TEAL_SOFT else INK)))
        parts.append(
            f'<text x="{stage_x + stage_w - 16:g}" y="{stage_y + 34:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{"#a7d9d0" if dark else MUTED}" text-anchor="end">{number}</text>'
        )
        parts.append(text_lines(stage_x + 16, stage_y + 78, wrap(title, 20), 14.5, text_color, weight="700", leading=18))
        parts.append(text_lines(stage_x + 16, stage_y + 146, wrap(body, 24), 12, body_color, leading=16))
        if index < len(stages) - 1:
            ax = stage_x + stage_w + 2
            parts.append(f'<line x1="{ax:g}" y1="{stage_y + stage_h / 2:g}" x2="{ax + stage_gap - 4:g}" y2="{stage_y + stage_h / 2:g}" {arrow}/>')
        stage_x += stage_w + stage_gap
    parts.append(
        f'<rect x="52" y="584" width="{w - 104:g}" height="56" rx="8" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("warning", 72, 599, 24, AMBER_TEXT))
    parts.append(
        text_lines(
            108,
            606,
            ["Established routes such as Package Deployer can remain explicit, owned exceptions."],
            13.5,
            AMBER_TEXT,
            weight="700",
        )
    )
    parts.append(
        text_lines(
            108,
            626,
            ["They do not replace the shared contract: review source, build once, approve and verify the promoted artefact."],
            12.5,
            AMBER_TEXT,
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def ai_supply_chain() -> str:
    w, h = 1160, 640
    parts = frame(
        w,
        h,
        "Supply chain of AI-assisted delivery",
        "Models, assistants, tools and dependencies all enter the path to production",
    )
    parts.append(
        f'<text x="56" y="132" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" letter-spacing="0.6">WHAT REACHES YOUR DELIVERY PATH</text>'
    )
    top = [
        ("Model and assistant", "Hosted model or BYOK endpoint\nClient helper", "agent", NOTE, INK),
        ("Tools and MCP servers", "Local helpers, remote tools\nScripts and extensions", "terminal", NOTE, INK),
        ("Dependencies and packages", "NuGet, npm, actions, CLIs\nRuntime images", "package", NOTE, INK),
        ("Build and release", "Source, hooks, artefacts\nTargets", "deploy", INK, INK),
    ]
    controls = [
        ("Select and review", "Approve models, MCP tools and extensions deliberately", "compass"),
        ("Scope access and secrets", "Limit reach; keep credentials out of prompts, code and logs", "key"),
        ("Pin and verify", "Exact versions, checksums, provenance and signed releases", "validate"),
        ("Watch and update", "Review tool calls, advisories and dependency changes", "eye"),
    ]
    x = 52
    card_w = 248
    gap = 20
    top_y, top_h = 148, 112
    for index, (title, body, icon_name, fill, stroke) in enumerate(top):
        dark = fill == INK
        title_color = "#ffffff" if dark else INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(x, top_y, card_w, top_h, fill, stroke, 1.8, 8, shadow=not dark))
        parts.append(icon_use(icon_name, x + 14, top_y + 14, 24, "#a7d9d0" if dark else INK))
        parts.append(text_lines(x + 48, top_y + 32, wrap(title, 22), 13.5, title_color, weight="700", leading=17))
        parts.append(text_lines(x + 14, top_y + 72, body.split("\n"), 11.5, body_color, leading=15))
        if index < len(top):
            pass
        if index < len(top) - 1:
            parts.append(
                f'<path d="M {x + card_w:g} {top_y + top_h / 2:g} h {gap - 4:g}" stroke="{INK}" stroke-width="2.2" marker-end="url(#flow-arrow)"/>'
            )
        x += card_w + gap
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker></defs>'
    )
    # Vertical control links.
    x = 52
    for index in range(4):
        cx = x + card_w / 2
        parts.append(
            f'<line x1="{cx:g}" y1="{top_y + top_h + 6:g}" x2="{cx:g}" y2="332" stroke="{SOFT_BORDER}" stroke-width="1.8" stroke-dasharray="5 4"/>'
        )
        x += card_w + gap
    parts.append(
        f'<text x="56" y="318" font-family="{MONO}" font-size="11" font-weight="700" fill="{TEAL_TEXT}" letter-spacing="0.6">CONTROLS AT EACH LAYER</text>'
    )
    x = 52
    control_y, control_h = 346, 146
    for title, body, icon_name in controls:
        parts.extend(rounded_card(x, control_y, card_w, control_h, TEAL_SOFT, TEAL_BORDER, 1.6, 8, shadow=False))
        parts.append(icon_use(icon_name, x + 14, control_y + 16, 26, TEAL_TEXT))
        parts.append(text_lines(x + 48, control_y + 34, wrap(title, 22), 13.5, TEAL_TEXT, weight="700", leading=17))
        parts.append(text_lines(x + 14, control_y + 76, wrap(body, 29), 12, TEXT_SOFT, leading=16))
        x += card_w + gap
    parts.append(
        f'<rect x="52" y="548" width="{w - 104:g}" height="54" rx="8" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("warning", 72, 561, 22, AMBER_TEXT))
    parts.append(
        text_lines(
            106,
            575,
            ["A tool that was safe for reading files is not automatically safe when it can call an environment."],
            13,
            AMBER_TEXT,
            weight="700",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def central_api_diagram() -> str:
    w, h = 1160, 670
    parts = frame(
        w,
        h,
        "Network controls do not replace scoped identity",
        "The central Power Platform API endpoint looks the same for every environment",
    )
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker></defs>'
    )
    # Network panel.
    parts.extend(rounded_card(52, 122, w - 104, 224, SOFT, SOFT_BORDER, 1.6, 8, shadow=False))
    parts.append(
        f'<text x="76" y="150" font-family="{MONO}" font-size="11" font-weight="700" fill="{MUTED}" letter-spacing="0.6">WHAT A FIREWALL OR NETWORK SEGMENT CAN SEE</text>'
    )
    net_cards = [
        ("Developer, agent or pipeline", "Connects from a laptop,\nrunner or hosted job", "users", NOTE, INK),
        ("Central Power Platform API host", "One service endpoint;\nthe request chooses the environment", "terminal", INK, INK),
        ("Dataverse environments", "Development, test and production\nshare the same host route", "database", AMBER_SOFT, AMBER_BORDER),
    ]
    card_w = 316
    gap = 24
    x = 76
    for index, (title, body, icon_name, fill, stroke) in enumerate(net_cards):
        dark = fill == INK
        title_color = "#ffffff" if dark else (AMBER_TEXT if fill == AMBER_SOFT else INK)
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(x, 170, card_w, 112, fill, stroke, 1.7, 8, shadow=not dark))
        parts.append(icon_use(icon_name, x + 14, 184, 24, "#a7d9d0" if dark else (AMBER_TEXT if fill == AMBER_SOFT else INK)))
        parts.append(text_lines(x + 48, 202, wrap(title, 28), 14, title_color, weight="700"))
        parts.append(text_lines(x + 14, 240, body.split("\n"), 12, body_color, leading=16))
        if index < 2:
            parts.append(
                f'<line x1="{x + card_w + 4:g}" y1="226" x2="{x + card_w + gap - 4:g}" y2="226" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
            )
        x += card_w + gap
    parts.append(
        text_lines(76, 322, ["A firewall can allow the central host; it cannot select development, test or production."], 13, TEXT_SOFT, weight="600")
    )
    # Identity panel.
    parts.extend(rounded_card(52, 366, w - 104, 224, TEAL_SOFT, TEAL_BORDER, 1.6, 8, shadow=False))
    parts.append(
        f'<text x="76" y="394" font-family="{MONO}" font-size="11" font-weight="700" fill="{TEAL_TEXT}" letter-spacing="0.6">WHAT ACTUALLY DECIDES THE TARGET</text>'
    )
    id_cards = [
        ("One broad token or identity", "Valid in every environment\nwhere that principal has roles", "key", AMBER_SOFT, AMBER_BORDER),
        ("Application user and roles", "Decide which operations\nare allowed in each environment", "lock", NOTE, INK),
        ("Separate principal per environment", "An agent or person gets only\nthe targets its job needs", "validate", NOTE, INK),
    ]
    x = 76
    for index, (title, body, icon_name, fill, stroke) in enumerate(id_cards):
        parts.extend(rounded_card(x, 414, card_w, 112, fill, stroke, 1.7, 8, shadow=False))
        parts.append(icon_use(icon_name, x + 14, 428, 24, AMBER_TEXT if fill == AMBER_SOFT else INK))
        parts.append(text_lines(x + 48, 446, wrap(title, 28), 14, AMBER_TEXT if fill == AMBER_SOFT else INK, weight="700"))
        parts.append(text_lines(x + 14, 484, body.split("\n"), 12, TEXT_SOFT, leading=16))
        if index < 2:
            parts.append(
                f'<line x1="{x + card_w + 4:g}" y1="470" x2="{x + card_w + gap - 4:g}" y2="470" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
            )
        x += card_w + gap
    parts.append(
        f'<rect x="76" y="542" width="{w - 152:g}" height="40" rx="6" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.4"/>'
    )
    parts.append(
        text_lines(w / 2, 567, ["Network rules cannot bind a token to one environment. Scope identities, roles and secrets."], 13, AMBER_TEXT, anchor="middle", weight="700")
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def security_layers() -> str:
    w, h = 1160, 610
    parts = frame(
        w,
        h,
        "Controls that do not depend on perfect review",
        "Four layers protect delivery when a confirmation click is unreliable",
    )
    cards = [
        ("limit", "1", "Limit the blast radius", "Scoped tools, read-only defaults, allowlists and no standing secrets", "lock", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("verify", "2", "Verify what people cannot", "Static analysis, tests with fakes, PR validation and package checks", "validate", NOTE, INK, INK),
        ("decide", "3", "Make high-risk steps deliberate", "Named owner, paired review, staged rollout and deployment approval", "approval", NOTE, INK, INK),
        ("observe", "4", "Detect and recover", "Logs, drift comparison, monitoring and tested recovery", "monitor", INK, INK, "#ffffff"),
    ]
    x = 52
    card_w = 244
    gap = 20
    y = 128
    card_h = 250
    for index, (_key, number, title, body, icon_name, fill, stroke, text_color) in enumerate(cards):
        dark = fill == INK
        body_color = "#dbe8ec" if dark else TEXT_SOFT
        parts.extend(rounded_card(x, y, card_w, card_h, fill, stroke, 1.8, 8, shadow=not dark))
        parts.append(icon_use(icon_name, x + 16, y + 18, 28, "#a7d9d0" if dark else (text_color if fill == TEAL_SOFT else INK)))
        parts.append(
            f'<text x="{x + card_w - 16:g}" y="{y + 34:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{"#a7d9d0" if dark else MUTED}" text-anchor="end">{number}</text>'
        )
        parts.append(text_lines(x + 16, y + 86, wrap(title, 19), 15, text_color, weight="700", leading=19))
        parts.append(text_lines(x + 16, y + 160, wrap(body, 24), 12.5, body_color, leading=17))
        if index < len(cards) - 1:
            parts.append(
                f'<line x1="{x + card_w + 3:g}" y1="{y + card_h / 2:g}" x2="{x + card_w + gap - 4:g}" y2="{y + card_h / 2:g}" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
            )
        x += card_w + gap
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker></defs>'
    )
    parts.append(
        f'<rect x="52" y="410" width="{w - 104:g}" height="62" rx="8" fill="{AMBER_SOFT}" stroke="{AMBER_BORDER}" stroke-width="1.5"/>'
    )
    parts.append(icon_use("warning", 72, 428, 26, AMBER_TEXT))
    parts.append(
        text_lines(
            110,
            432,
            ["RESIDUAL RISK REMAINS"],
            10.5,
            AMBER_TEXT,
            weight="700",
            family=MONO,
        )
    )
    parts.append(
        text_lines(
            110,
            455,
            ["Accept it explicitly with an owner, scope and review date; change the guardrails when the risk changes."],
            13.5,
            AMBER_TEXT,
            weight="600",
        )
    )
    parts.append(
        text_lines(
            w / 2,
            526,
            ["Do not ask a person to catch every subtle risk at a prompt: limit the harm, verify mechanically and own the remainder."],
            13,
            TEXT_SOFT,
            anchor="middle",
            weight="600",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def agent_controls() -> str:
    w, h = 1160, 640
    parts = frame(
        w,
        h,
        "Controls around AI-assisted delivery",
        "Scoped context, validated plans, human approval and recorded evidence",
    )
    parts.append(
        f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker>'
        f'<marker id="amber-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0 0 L8 4.5 L0 9 z" fill="{AMBER}"/></marker></defs>'
    )
    steps = [
        ("1", "Scoped context", "Screen or dashboard, task-relevant files and a refreshed setup view", "eye", SOFT, SOFT_BORDER, INK),
        ("2", "Validated plan", "Proposed only from registered actions and known options", "intent", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("3", "Operator decision", "Review plan, confirm high-risk steps and enter secrets manually", "users", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("4", "Bounded execution", "Child process or isolated context with stop control and bounded loop", "terminal", NOTE, INK, INK),
    ]
    x = 52
    y = 128
    card_w = 248
    gap = 20
    card_h = 190
    for index, (number, title, body, icon_name, fill, stroke, text_color) in enumerate(steps):
        parts.extend(rounded_card(x, y, card_w, card_h, fill, stroke, 1.8, 8, shadow=False))
        parts.append(icon_use(icon_name, x + 16, y + 16, 26, text_color))
        parts.append(
            f'<text x="{x + card_w - 16:g}" y="{y + 34:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{MUTED}" text-anchor="end">{number}</text>'
        )
        parts.append(text_lines(x + 16, y + 76, wrap(title, 22), 15, text_color, weight="700"))
        parts.append(text_lines(x + 16, y + 112, wrap(body, 27), 12.5, TEXT_SOFT, leading=17))
        if index < 3:
            parts.append(
                f'<line x1="{x + card_w + 3:g}" y1="{y + card_h / 2:g}" x2="{x + card_w + gap - 4:g}" y2="{y + card_h / 2:g}" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
            )
        x += card_w + gap
    # Secrets exclusion card on the left, reached from operator decision.
    secrets_x, secrets_y, secrets_w, secrets_h = 52, 360, 372, 118
    parts.extend(rounded_card(secrets_x, secrets_y, secrets_w, secrets_h, AMBER_SOFT, AMBER_BORDER, 1.8, 8, shadow=False))
    parts.append(icon_use("lock", secrets_x + 16, secrets_y + 16, 26, AMBER_TEXT))
    parts.append(text_lines(secrets_x + 52, secrets_y + 34, ["Excluded from the assistant"], 14, AMBER_TEXT, weight="700"))
    parts.append(
        text_lines(
            secrets_x + 16,
            secrets_y + 66,
            wrap("Secret values and operator-only confirmations stay manual; no approval or execute tool. Withheld actions are recorded.", 48),
            12.5,
            AMBER_TEXT,
            leading=17,
        )
    )
    parts.append(
        f'<path d="M 712 {y + card_h:g} C 712 330, {secrets_x + secrets_w / 2:g} 326, {secrets_x + secrets_w / 2:g} {secrets_y - 2:g}" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#amber-arrow)"/>'
    )
    parts.append(
        text_lines(512, 334, ["manual entry only"], 10.5, AMBER_TEXT, weight="600")
    )
    # Evidence card right, under bounded execution.
    ev_x, ev_y, ev_w, ev_h = 444, 360, 664, 118
    parts.extend(rounded_card(ev_x, ev_y, ev_w, ev_h, INK, INK, 1.8, 8, shadow=False))
    parts.append(icon_use("book", ev_x + 16, ev_y + 16, 26, "#a7d9d0"))
    parts.append(text_lines(ev_x + 52, ev_y + 34, ["5  Recorded evidence"], 14, "#ffffff", weight="700"))
    parts.append(
        text_lines(
            ev_x + 16,
            ev_y + 68,
            wrap("Plan, confirmations and actions are recorded; tokens, secrets and personal data are redacted from logs.", 76),
            12.5,
            "#dbe8ec",
            leading=17,
        )
    )
    parts.append(
        f'<line x1="980" y1="{y + card_h + 2:g}" x2="980" y2="{ev_y - 2:g}" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
    )
    parts.append(
        f'<line x1="{secrets_x + secrets_w + 1:g}" y1="{secrets_y + secrets_h / 2:g}" x2="{ev_x - 2:g}" y2="{ev_y + ev_h / 2:g}" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#amber-arrow)"/>'
    )
    # Separate deployment path band.
    dep_y = 518
    parts.extend(rounded_card(52, dep_y, w - 104, 76, NOTE, INK, 1.8, 8, shadow=False))
    parts.append(icon_use("pipeline", 72, dep_y + 22, 30, INK))
    parts.append(
        text_lines(116, dep_y + 28, ["SEPARATE DEPLOYMENT PATH"], 10.5, MUTED, weight="700", family=MONO)
    )
    parts.append(
        text_lines(
            116,
            dep_y + 52,
            ["Reviewed source → pinned build → environment identity and deployment approval → target with verification and recovery"],
            13.5,
            INK,
            weight="700",
        )
    )
    parts.append(
        f'<line x1="980" y1="{ev_y + ev_h + 2:g}" x2="980" y2="{dep_y - 2:g}" stroke="{INK}" stroke-width="2.4" marker-end="url(#flow-arrow)"/>'
    )
    parts.append(
        text_lines(w / 2, 622, ["The assistant can propose and prepare; it never approves its own plan or holds deployment credentials."], 12.5, TEXT_SOFT, anchor="middle", weight="600")
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


GENERATORS = {
    "support-matrix": support_matrix,
    "guardrail-ladder": guardrail_ladder,
    "review-funnel": review_funnel,
    "adoption-roadmap": adoption_roadmap,
    "team-measures": team_measures,
    "agent-authority-matrix": agent_authority_matrix,
    "confirmation-fatigue": confirmation_fatigue,
    "low-code-pro-code-spectrum": spectrum_diagram,
    "safe-pro-code-onramp": safe_onramp,
    "mixed-pro-code-release": mixed_release,
    "ai-tooling-supply-chain": ai_supply_chain,
    "central-api-network-boundary": central_api_diagram,
    "security-in-depth-ai-change": security_layers,
    "agent-assisted-delivery-controls": agent_controls,
}


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, generator in GENERATORS.items():
        output = OUTPUT_DIR / f"{slug}.svg"
        output.write_text(generator(), encoding="utf-8", newline="\n")
        print(f"Wrote {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
