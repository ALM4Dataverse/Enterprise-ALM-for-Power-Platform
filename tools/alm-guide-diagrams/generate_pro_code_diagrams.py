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
        ("One shared identity", "Can request access to several\nenvironments if authorised", "key", AMBER_SOFT, AMBER_BORDER),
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
        ("1", "Scoped context", "Give the coding agent only the files and access needed for the task", "eye", SOFT, SOFT_BORDER, INK),
        ("2", "Proposed change", "Inspect the target, files and actions in the proposed plan", "intent", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("3", "Operator decision", "Record the reviewed plan ID and decide whether to proceed", "users", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("4", "Apply that plan", "Stop if the target changed. Review any replacement plan separately.", "terminal", NOTE, INK, INK),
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
            wrap("Keep secrets and approval permissions away from the coding agent. Give deployment its own identity.", 48),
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
        text_lines(w / 2, 622, ["Approving a configuration change does not authorise a production deployment."], 12.5, TEXT_SOFT, anchor="middle", weight="600")
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


GENERATORS = {
    "support-matrix": support_matrix,
    "confirmation-fatigue": confirmation_fatigue,
    "central-api-network-boundary": central_api_diagram,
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
