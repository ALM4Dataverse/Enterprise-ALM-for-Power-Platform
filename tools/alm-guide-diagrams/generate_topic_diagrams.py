#!/usr/bin/env python3
"""Generate the hand-composed concept diagrams for ALM guide chapters.

These diagrams use the Modern Technical Press palette and Systems Blueprint layout
for stacks, ownership maps, decision grids and release flows that need predictable
proportions in web pages, PDF and EPUB. D2 remains the source for graph-shaped
diagrams and generate_sequences.py for cross-actor interactions.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_pro_code_diagrams import (
    AMBER,
    AMBER_BORDER,
    AMBER_SOFT,
    AMBER_TEXT,
    BODY,
    INK,
    MONO,
    MUTED,
    NOTE,
    PAPER,
    PEN,
    SOFT,
    SOFT_BORDER,
    TEAL_BORDER,
    TEAL_SOFT,
    TEAL_TEXT,
    TEXT_SOFT,
    frame,
    icon_use,
    rounded_card,
    text_lines,
    wrap,
)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"

DEFS = (
    f'<defs><marker id="flow-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">'
    f'<path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker>'
    f'<marker id="amber-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">'
    f'<path d="M0 0 L8 4.5 L0 9 z" fill="{AMBER}"/></marker></defs>'
)


def base(w: int, h: int, title: str, subtitle: str) -> list[str]:
    parts = frame(w, h, title, subtitle)
    parts.append(DEFS)
    return parts


def card(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str | list[str] | None = None,
    icon: str | None = None,
    fill: str = NOTE,
    stroke: str = INK,
    title_color: str = INK,
    body_color: str = TEXT_SOFT,
    title_size: float = 14,
    body_size: float = 12,
    wrap_title: int = 24,
    wrap_body: int = 30,
    icon_size: float = 24,
    number: str | None = None,
    icon_color: str | None = None,
    shadow: bool = False,
    title_align: str = "start",
) -> None:
    parts.extend(rounded_card(x, y, w, h, fill, stroke, 1.7, 8, shadow=shadow))
    if icon:
        parts.append(
            icon_use(
                icon,
                x + 14,
                y + 12,
                icon_size,
                icon_color or ("#a7d9d0" if fill == INK else title_color),
            )
        )
    tx = x + (46 if icon else 14)
    lines = wrap(title, wrap_title)
    if title_align == "center":
        tx = x + w / 2
    parts.append(
        text_lines(tx, y + 27, lines, title_size, title_color, weight="700", leading=title_size + 2, anchor=title_align)
    )
    if number:
        parts.append(
            f'<text x="{x + w - 14:g}" y="{y + 24:g}" font-family="{MONO}" font-size="10" font-weight="700" '
            f'fill="{"#a7d9d0" if fill == INK else MUTED}" text-anchor="end">{escape(number)}</text>'
        )
    if body:
        body_lines = wrap(body, wrap_body) if isinstance(body, str) else body
        by = y + 27 + len(lines) * (title_size + 2) + 9
        parts.append(
            text_lines(x + 14, by, body_lines, body_size, body_color, leading=body_size + 3)
        )


def panel(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    fill: str = SOFT,
    stroke: str = SOFT_BORDER,
    label_color: str = MUTED,
) -> None:
    parts.extend(rounded_card(x, y, w, h, fill, stroke, 1.5, 8, shadow=False))
    parts.append(
        text_lines(x + 16, y + 24, [label], 10.5, label_color, weight="700", family=MONO)
    )


def arrow(
    parts: list[str],
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    dash: bool = False,
    amber: bool = False,
    width: float = 2.2,
) -> None:
    color = AMBER if amber else INK
    marker = "amber-arrow" if amber else "flow-arrow"
    dash_attr = ' stroke-dasharray="5 4"' if dash else ""
    parts.append(
        f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{width:g}"{dash_attr} '
        f'marker-end="url(#{marker})"/>'
    )


def note_strip(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    fill: str = AMBER_SOFT,
    stroke: str = AMBER_BORDER,
    color: str = AMBER_TEXT,
    icon: str = "warning",
    wrap_chars: int = 105,
) -> None:
    parts.extend(rounded_card(x, y, w, h, fill, stroke, 1.5, 8, shadow=False))
    parts.append(icon_use(icon, x + 16, y + (h - 22) / 2, 22, color))
    lines = wrap(text, wrap_chars)
    start_y = y + h / 2 - (len(lines) - 1) * 8 + 4
    parts.append(
        text_lines(x + 48, start_y, lines, 12.5, color, weight="600", leading=16)
    )


def flow_row(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    gap: float,
    items: list[dict],
) -> None:
    cx = x
    for index, item in enumerate(items):
        card(
            parts,
            cx,
            y,
            w,
            h,
            item["title"],
            item.get("body"),
            item.get("icon"),
            fill=item.get("fill", NOTE),
            stroke=item.get("stroke", INK),
            title_color=item.get("title_color", "#ffffff" if item.get("fill") == INK else INK),
            body_color=item.get("body_color", "#dbe8ec" if item.get("fill") == INK else TEXT_SOFT),
            title_size=item.get("title_size", 13.5),
            body_size=item.get("body_size", 11.8),
            wrap_title=item.get("wrap_title", 21),
            wrap_body=item.get("wrap_body", 26),
            icon_size=item.get("icon_size", 24),
            number=item.get("number", f"{index + 1:02d}"),
        )
        if index < len(items) - 1:
            arrow(parts, cx + w + 2, y + h / 2, cx + w + gap - 3, y + h / 2)
        cx += w + gap


def solution_layer_stack() -> str:
    w, h = 1160, 720
    parts = base(w, h, "Solution layers stack per component", "Each component has its own stack; the active top layer decides what runs")
    sx, sw = 120, 650
    layers = [
        (140, 86, "UNMANAGED LAYER", "Shared by every unmanaged solution and portal edit - always sits above managed layers", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT, "warning"),
        (238, 74, "MANAGED LAYER - APP SOLUTION 1.0", "Later install or upgrade; sits above earlier managed layers", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "layers"),
        (324, 74, "MANAGED LAYER - BASE SOLUTION 1.0", "Installed first to supply shared components", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "package"),
        (410, 74, "SYSTEM / BASE LAYER", "Microsoft platform defaults beneath every customisation", SOFT, SOFT_BORDER, INK, "database"),
    ]
    for y, lh, title, body, fill, stroke, color, icon in layers:
        card(parts, sx, y, sw, lh, title, body, icon=icon, fill=fill, stroke=stroke, title_color=color, body_color=TEXT_SOFT, title_size=13.5, body_size=12, wrap_title=40, wrap_body=68, icon_color=color)
    # Active layer pointer.
    arrow(parts, 795, 183, sx + sw - 3, 183, amber=True)
    parts.append(text_lines(808, 174, ["ACTIVE LAYER"], 10.5, AMBER_TEXT, weight="700", family=MONO))
    parts.append(text_lines(808, 192, ["Highest layer holding", "this component wins"], 12, AMBER_TEXT, leading=16))
    # Right notes.
    notes = [
        ("Top layer wins", "All other components use the highest layer; only listed merge types combine layers.", "flag"),
        ("Merge exception", "Model-driven apps, forms and site maps merge layers instead of only taking the top one.", "layers"),
        ("Unmanaged shadow", "An unmanaged edit can hide a later managed update while the import still reports success.", "warning"),
        ("Per component", "Another component may have a different active layer and history in the same environment.", "eye"),
    ]
    ny = 238
    for title, body, icon in notes:
        card(parts, 808, ny, 300, 72, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.5, wrap_title=30, wrap_body=38, icon_size=20)
        ny += 78
    note_strip(parts, 120, 566, 650, 76, "Install adds or changes this solution's managed layer; upgrade places a new managed layer above; uninstall removes that solution's layer; the unmanaged layer is shared and not owned by one publisher.", wrap_chars=82)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def base_application_ownership() -> str:
    w, h = 1160, 680
    parts = base(w, h, "Base and application layer ownership", "Keep the base reusable and the application customisation in a separate layer")
    envs = [
        (52, "DEVELOPMENT", TEAL_SOFT, TEAL_BORDER, "Managed base layer\nPlatform / base owner", "Unmanaged app layer\nApplication team - editable", "Export only the app solution you own", "gold"),
        (404, "TEST", NOTE, INK, "Managed base 1.0\nBase owner", "Managed app 1.0\nApplication team", "Install base first, then app; verify", "standard"),
        (756, "PRODUCTION", NOTE, INK, "Managed base 1.0\nBase owner", "Managed app 1.0\nApplication team", "Same build, approved and verified", "standard"),
    ]
    for x, label, fill, stroke, base_label, app_label, foot, kind in envs:
        panel(parts, x, 132, 336, 316, label, fill=fill, stroke=stroke, label_color=TEAL_TEXT if fill == TEAL_SOFT else MUTED)
        # Base bottom, app/customisation top.
        app_fill = AMBER_SOFT if kind == "gold" else NOTE
        app_stroke = AMBER_BORDER if kind == "gold" else INK
        card(parts, x + 16, 206, 304, 78, app_label.split("\n")[0], app_label.split("\n")[1], fill=app_fill, stroke=app_stroke, title_size=13, body_size=11.5, wrap_title=34, wrap_body=42, icon="sliders" if kind == "gold" else "layers")
        card(parts, x + 16, 296, 304, 78, base_label.split("\n")[0], base_label.split("\n")[1], fill=NOTE, stroke=INK, title_size=13, body_size=11.5, wrap_title=34, wrap_body=42, icon="package")
        parts.append(text_lines(x + 16, 404, [foot], 11.5, TEXT_SOFT, weight="600"))
    # Build/adoption arrows between environments.
    arrow(parts, 390, 360, 401, 360)
    arrow(parts, 742, 360, 753, 360)
    parts.append(text_lines(392, 336, ["build once"], 9.5, MUTED, weight="600", anchor="middle"))
    parts.append(text_lines(742, 336, ["promote"], 9.5, MUTED, weight="600", anchor="middle"))
    note_strip(parts, 52, 482, 1040, 64, "Publisher ownership: one publisher and prefix per application, shared by base and app components. Managed properties decide whether another solution may customise a managed component.", wrap_chars=110)
    note_strip(parts, 52, 562, 1040, 64, "Avoid circular customisation between publishers; moving a component to another publisher usually means deleting and recreating it, risking data loss.", wrap_chars=112, fill=SOFT, stroke=SOFT_BORDER, color=TEXT_SOFT, icon="lock")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def component_inclusion_modes() -> str:
    w, h = 1160, 740
    parts = base(w, h, "Three ways a component enters a solution", "Root component behaviour decides which subcomponents travel - choose deliberately")
    modes = [
        (
            52,
            "Include Subcomponents",
            "Root and all child components travel together",
            "package",
            TEAL_SOFT,
            TEAL_BORDER,
            TEAL_TEXT,
            ["Table metadata", "Columns", "Forms and views", "Relationships"],
            "Fits: new table or wholly owned component",
            "Risk: can over-include existing objects",
        ),
        (
            412,
            "Do not include subcomponents",
            "Only the root component travels",
            "layers",
            NOTE,
            INK,
            INK,
            ["Table root only", "Children stay outside", "Another solution owns children", "Target must already have them"],
            "Fits: deliberate split of ownership",
            "Risk: target misses children or dependencies",
        ),
        (
            772,
            "Include As Shell Only",
            "A minimal shell or reference, not the full definition",
            "folder",
            AMBER_SOFT,
            AMBER_BORDER,
            AMBER_TEXT,
            ["Table shell", "No full metadata", "Dependency / reference use", "Verify what import creates"],
            "Fits: lightweight dependency reference",
            "Risk: not a working component on its own",
        ),
    ]
    for x, title, sub, icon, fill, stroke, color, items, fits, risk in modes:
        card(parts, x, 126, 336, 392, title, sub, icon=icon, fill=fill, stroke=stroke, title_color=color, body_color=TEXT_SOFT, title_size=14, body_size=12, wrap_title=32, wrap_body=42, icon_color=color)
        iy = 240
        for item in items:
            parts.extend(rounded_card(x + 16, iy, 304, 41, NOTE, stroke, 1.2, 5, shadow=False))
            parts.append(text_lines(x + 30, iy + 26, [item], 12.5, TEXT_SOFT, weight="600"))
            iy += 49
        parts.append(text_lines(x + 16, 462, [fits], 11.5, color, weight="700"))
        parts.append(text_lines(x + 16, 484, [risk], 11.5, AMBER_TEXT if color != AMBER_TEXT else color))
    note_strip(parts, 52, 548, 1056, 76, "For an existing table, include only changed objects (table segmentation). Check dependencies, export the solution and verify what imports before promoting; a successful package can still be incomplete.", wrap_chars=112, fill=SOFT, stroke=SOFT_BORDER, color=TEXT_SOFT, icon="validate")
    parts.append(text_lines(w / 2, 672, ["The three values are recorded as root component behaviour in solution metadata; availability can vary by component type."], 12.5, TEXT_SOFT, anchor="middle", weight="600"))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def solution_install_update_upgrade() -> str:
    w, h = 1160, 720
    parts = base(w, h, "What Dataverse does with an incoming solution", "The target's installed state decides install, update, upgrade, skip or remediation")
    card(parts, 360, 122, 440, 64, "Incoming managed package", "Publisher + solution version + build identity", icon="package", fill=INK, title_color="#ffffff", body_color="#dbe8ec", title_size=14, body_size=11.5, wrap_title=32, wrap_body=48)
    arrow(parts, 580, 188, 580, 214)
    cells = [
        ("INSTALL", "Not installed", "Adds a managed layer; check publisher, dependencies and data prerequisites", "download", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("SKIP", "Same version installed", "Target unchanged; bump the version when content changes", "clock", NOTE, INK, INK),
        ("UPDATE", "Same major and minor", "Changes that solution layer; typically additive, confirm no removals", "package", NOTE, INK, INK),
        ("UPGRADE", "Different major or minor", "Adds a new managed layer above; can remove components omitted from the package", "layers", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT),
        ("RESOLVE FIRST", "Pending upgrade staged", "Apply or deliberately remove the pending upgrade before another import", "warning", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT),
        ("REMEDIATE", "Unmanaged customisation present", "Reconcile or remove the unmanaged layer on a safe copy; do not import over drift", "warning", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT),
    ]
    x0, y0, cw, ch, gap = 52, 234, 338, 148, 18
    for i, (label, state, body, icon, fill, stroke, color) in enumerate(cells):
        col, row = i % 3, i // 3
        x = x0 + col * (cw + gap)
        y = y0 + row * (ch + gap)
        card(parts, x, y, cw, ch, label, body, icon=icon, fill=fill, stroke=stroke, title_color=color, title_size=14, body_size=11.5, wrap_title=26, wrap_body=42, number=None)
        parts.append(text_lines(x + cw - 14, y + 26, [state], 10, MUTED if color != AMBER_TEXT else AMBER_TEXT, anchor="end", weight="600"))
    note_strip(parts, 52, 574, 1056, 72, "A solution version selects the transition; the build identity records which commit and pinned inputs produced the package. A failed import can still leave a pending upgrade or partial change.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def connection_vs_reference() -> str:
    w, h = 1160, 640
    parts = base(w, h, "Connection references bind solutions to target connections", "The solution carries a reference; each environment supplies its own authorised connection")
    panel(parts, 52, 128, 300, 374, "SOLUTION PACKAGE - TRAVELS", fill=SOFT, stroke=SOFT_BORDER)
    for i, (title, body, icon) in enumerate(
        [
            ("Custom connector", "API definition and policies", "code"),
            ("Connection reference", "Schema name + connector identity", "tag"),
            ("Environment variable", "Target host and setting definitions", "sliders"),
        ]
    ):
        card(parts, 68, 164 + i * 104, 268, 88, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=11, wrap_title=26, wrap_body=36, icon_size=20)
    envs = [
        (400, "DEVELOPMENT", "DevConnection", "Dev owner + makers"),
        (770, "TEST / PRODUCTION", "ProdConnection", "Process owner + support"),
    ]
    for x, title, conn, shared in envs:
        panel(parts, x, 128, 338, 374, title, fill=NOTE, stroke=SOFT_BORDER)
        card(parts, x + 16, 164, 306, 94, "Connection created here", conn, icon="key", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=13, body_size=12, wrap_title=28, wrap_body=36)
        card(parts, x + 16, 274, 306, 82, "Authorised and shared with", shared, icon="users", fill=NOTE, stroke=INK, title_size=13, body_size=11.5, wrap_title=28, wrap_body=36)
        parts.append(text_lines(x + 16, 386, ["Deployment supplies this connection ID"], 11.5, TEXT_SOFT, weight="600"))
    arrow(parts, 354, 300, 397, 300)
    arrow(parts, 354, 360, 397, 360, dash=True)
    arrow(parts, 354, 420, 767, 420, dash=True)
    parts.append(text_lines(560, 408, ["target connection ID applied at deployment"], 10.5, MUTED, anchor="middle", weight="600"))
    note_strip(parts, 52, 528, 1056, 64, "Connections are created, consented and shared per environment outside deployment. A schema name and authorisation must match the target; deployment does not create the connection or grant access.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def connector_deployment_order() -> str:
    w, h = 1160, 580
    parts = base(w, h, "Custom connector order in a release", "Ship the connector solution before any app, flow or agent that consumes it")
    items = [
        {"title": "Connector solution", "body": "Connector definition plus environment variable definitions", "icon": "layers", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Deploy with target values", "body": "Per-target host, authentication and Key Vault-backed secrets", "icon": "deploy"},
        {"title": "Consuming solutions", "body": "Apps, flows and agents use connection references, not target connection IDs", "icon": "package"},
        {"title": "Verify", "body": "Connection authorised, shared with process owner, smoke test passes", "icon": "validate", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 150, 250, 220, 20, items)
    note_strip(parts, 52, 424, 1056, 72, "Ordering the connector solution first in dependency order is only half of it: create and share each target connection, supply secrets outside source and verify authentication after import.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def code_app_routes() -> str:
    w, h = 1160, 700
    parts = base(w, h, "Two publish routes for a Power Apps Code App", "Choose one route per solution and build from source once")
    card(parts, 300, 122, 560, 66, "Reviewed Code App project", "Lockfile + Power Platform metadata + pinned Node build", icon="code", fill=INK, title_color="#ffffff", body_color="#dbe8ec", title_size=14, body_size=11.5, wrap_title=32, wrap_body=54)
    arrow(parts, 580, 190, 580, 218)
    arrow(parts, 580, 218, 302, 252)
    arrow(parts, 580, 218, 858, 252)
    card(parts, 52, 252, 500, 286, "Route 1 - patch into the solution", ["1  Build dist from the lockfile", "2  Map output into the solution component", "3  Managed import carries metadata and app", "Default ALM4Dataverse route; one package carries both"], icon="package", fill=NOTE, stroke=INK, title_size=15, body_size=12.5, wrap_title=32, wrap_body=50)
    card(parts, 608, 252, 500, 286, "Route 2 - push after import", ["1  Import solution metadata", "2  Run pa app push (or preview pac code push)", "3  Needs a Power Platform API RBAC role", "4  Verify runtime settings and the app"], icon="upload", fill=NOTE, stroke=INK, title_size=15, body_size=12.5, wrap_title=32, wrap_body=50)
    note_strip(parts, 52, 570, 1056, 66, "In both routes: pinned Node, npm ci, no node_modules or .env files in source or package, runtime endpoints supplied per target and a deployed-app smoke test.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def desktop_flow_dependencies() -> str:
    w, h = 1160, 660
    parts = base(w, h, "What travels with a desktop flow - and what does not", "Solution packaging is only half of an unattended release")
    panel(parts, 52, 128, 512, 392, "TRAVELS IN THE SOLUTION", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    left_items = [
        ("Desktop flow definition", "Including binary components captured by Add required objects", "code"),
        ("Calling cloud flow", "Created in the same solution from the start", "pipeline"),
        ("Connection references", "For the cloud flow and the desktop flow", "tag"),
        ("Environment variables", "Per-target values; no secrets in source", "sliders"),
    ]
    for i, (title, body, icon) in enumerate(left_items):
        card(parts, 68, 164 + i * 85, 480, 72, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=10.8, wrap_title=35, wrap_body=63, icon_size=20)
    panel(parts, 596, 128, 512, 392, "PREPARED AND VERIFIED PER TARGET", fill=SOFT, stroke=SOFT_BORDER)
    right_items = [
        ("Machines and machine groups", "Runtime installed, online, capacity and maintenance windows", "monitor"),
        ("Signed-in session and credentials", "Attended or unattended run owner; Key Vault-backed secret where supported", "key"),
        ("Target connections", "Connection IDs are environment-specific and shared with the run owner", "tag"),
        ("Applications and display", "Target app versions, add-ins, locale and resolution", "gear"),
    ]
    for i, (title, body, icon) in enumerate(right_items):
        card(parts, 612, 164 + i * 85, 480, 72, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.8, wrap_title=35, wrap_body=63, icon_size=20)
    note_strip(parts, 52, 546, 1056, 66, "A green import does not prove an unattended run works. Test the queue and run history on a target machine and record the runtime and app versions.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def dataflow_layer_fixup() -> str:
    w, h = 1160, 660
    parts = base(w, h, "Why a deployed dataflow can keep running the old definition", "A managed definition can sit beneath an unmanaged portal fix-up layer")
    sx, sw = 72, 620
    card(parts, sx, 136, sw, 92, "UNMANAGED FIX-UP LAYER", "Connection credentials, incremental refresh and linked-dataflow connections edited in the maker portal", icon="sliders", fill=AMBER_SOFT, stroke=AMBER_BORDER, title_color=AMBER_TEXT, title_size=13.5, body_size=11.5, wrap_title=42, wrap_body=76, icon_color=AMBER_TEXT)
    card(parts, sx, 242, sw, 82, "MANAGED SOLUTION LAYER", "Dataflow definition built from reviewed source", icon="package", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=13.5, body_size=11.5, wrap_title=42, wrap_body=76)
    card(parts, sx, 338, sw, 74, "ACTIVE RUNTIME", "The dataflow executes the highest applicable definition layer", icon="monitor", fill=INK, title_color="#ffffff", body_color="#dbe8ec", title_size=13.5, body_size=11.5, wrap_title=42, wrap_body=76, icon_color="#a7d9d0")
    arrow(parts, 736, 228, 746, 228, amber=True)
    card(parts, 760, 136, 348, 276, "Outside the solution", ["Connection credentials", "Incremental refresh settings", "Linked-dataflow connections", "Refresh monitoring and ownership"], icon="warning", fill=NOTE, stroke=AMBER_BORDER, title_color=AMBER_TEXT, title_size=13.5, body_size=12, wrap_title=28, wrap_body=38, icon_color=AMBER_TEXT)
    parts.append(text_lines(736, 256, ["import", "adds below"], 10, MUTED, anchor="middle", weight="600"))
    note_strip(parts, 72, 456, 1040, 64, "Pattern: deploy the unmanaged fix-up, fix connections in the portal, reconcile the first refresh and monitor failures. Verify the active definition rather than trusting a green import.", wrap_chars=112)
    note_strip(parts, 72, 538, 1040, 64, "Application users and service principals cannot deploy dataflows. A dedicated owner, refresh verification and a named recovery path remain part of the release.", wrap_chars=112, fill=SOFT, stroke=SOFT_BORDER, color=TEXT_SOFT, icon="lock")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def agent_source_authority() -> str:
    w, h = 1160, 640
    parts = base(w, h, "Choose what is authoritative for a Copilot Studio agent", "Cloud authoring, solution Git integration and local definition files can overwrite one another")
    sources = [
        (52, "Cloud Copilot Studio", "Makers edit agents and components in the browser", "users", NOTE, INK, INK),
        (412, "Solution Git integration", "Development environment syncs solutions with Azure DevOps or GitHub", "branch", NOTE, INK, INK),
        (772, "Local definition files", "VS Code extension or msagent CLI (preview) edit YAML locally and deploy or pull", "terminal", NOTE, INK, INK),
    ]
    for x, title, body, icon, fill, stroke, color in sources:
        card(parts, x, 130, 336, 162, title, body, icon=icon, fill=fill, stroke=stroke, title_color=color, title_size=14, body_size=12, wrap_title=30, wrap_body=42)
        arrow(parts, x + 168, 296, 580 if x == 412 else (490 if x == 52 else 670), 350)
    card(parts, 360, 354, 440, 74, "One authoritative source per agent", "Choose cloud, solution Git or local files explicitly", icon="scale", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=14, body_size=11.5, wrap_title=36, wrap_body=50, icon_color=TEAL_TEXT)
    note_strip(parts, 52, 480, 1056, 64, "Pull cloud edits before local work and reconcile before pushing. A local push or solution import can overwrite a stale cloud draft; publishing remains a separate deliberate step.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def agent_release_boundaries() -> str:
    w, h = 1160, 650
    parts = base(w, h, "What travels with a Copilot Studio agent", "The solution carries the definition; runtime and channel dependencies stay environment-specific")
    panel(parts, 52, 128, 512, 398, "IN THE SOLUTION PACKAGE", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    left = [
        ("Agent definition", "Instructions, components, topics or skills that are solution-aware", "agent"),
        ("Connectors and flow references", "Definitions and connection references travel", "layers"),
        ("Environment variable definitions", "Schema and defaults, not target values", "sliders"),
        ("Solution components", "Agent and reusable components included in the solution", "package"),
    ]
    for i, (title, body, icon) in enumerate(left):
        card(parts, 68, 164 + i * 86, 480, 74, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=10.8, wrap_title=35, wrap_body=62, icon_size=20)
    panel(parts, 596, 128, 512, 398, "SUPPLIED OR VERIFIED PER ENVIRONMENT", fill=SOFT, stroke=SOFT_BORDER)
    right = [
        ("Connections and variables", "Bind target connections and values; complete consent and sharing", "key"),
        ("Channels and publishing", "Publish drafts and configure deployed channels deliberately", "deploy"),
        ("Sharing and authentication", "Sharing rules, manual authentication and telemetry stay target-specific", "users"),
        ("Policy and harness", "Knowledge source policy, DLP, model and harness availability and licensing", "lock"),
    ]
    for i, (title, body, icon) in enumerate(right):
        card(parts, 612, 164 + i * 86, 480, 74, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.8, wrap_title=35, wrap_body=62, icon_size=20)
    note_strip(parts, 52, 552, 1056, 64, "Deploy the solution, then configure connections, channels, sharing and knowledge policy. Changes made in the cloud UI after export create drift until reconciled.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def cmr_release_path() -> str:
    w, h = 1160, 600
    parts = base(w, h, "Copilot Managed Runtime release path", "A Git commit becomes a build for a named target under environment governance")
    card(parts, 52, 122, 1056, 54, "Environment governance", "Entra authentication · shared connections · DLP, connector and MCP allow lists · content security policy", icon="lock", fill=SOFT, stroke=SOFT_BORDER, title_size=12, body_size=11, wrap_title=32, wrap_body=112, icon_size=20)
    items = [
        {"title": "Reviewed commit", "body": "Project stored in Git; one app per project in preview", "icon": "branch"},
        {"title": "Build", "body": "ms project build, or preview/deploy triggers a build for the commit", "icon": "package"},
        {"title": "Named target", "body": "Deployment target in the same environment and governance boundary", "icon": "deploy"},
        {"title": "Approve and deploy", "body": "Use the CMR approval; preview status and limitations apply", "icon": "approval", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Verify", "body": "Check deployment reaches Succeeded; record status and evidence", "icon": "validate", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 206, 196, 208, 18, items)
    note_strip(parts, 52, 452, 1056, 64, "Preview limits: no cross-environment deployment, one app per project and limited approval/Fabric support. Check current CMR documentation before relying on preview behaviour.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def fabric_workspace_release() -> str:
    w, h = 1160, 620
    parts = base(w, h, "Fabric and Power BI workspace release", "Definitions travel as Git-format items; target workspace IDs and parameters differ")
    items = [
        {"title": "Git-format source", "body": "Semantic models, reports, notebooks and pipeline definitions", "icon": "folder"},
        {"title": "Pinned build", "body": "Validate with pinned fabric-cicd and Fabric CLI", "icon": "package"},
        {"title": "Immutable artefact", "body": "Definitions ready for deployment; no target values baked in", "icon": "tag", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Target workspace", "body": "Select workspace and replace $ENV parameters for the target", "icon": "sliders"},
        {"title": "Deploy and verify", "body": "fab deploy / fabric-cicd, then refresh, permissions and report checks", "icon": "deploy", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 144, 196, 226, 18, items)
    note_strip(parts, 52, 410, 1056, 64, "Built-in Fabric deployment pipelines are comparison context: stage promotion and history may not fit custom gates or multi-asset releases. Deploy definitions, not data; credentials and gateway remain per target.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def infrastructure_and_solution_order() -> str:
    w, h = 1160, 610
    parts = base(w, h, "Deploy infrastructure before the solution", "Azure resources and Dataverse packages are separate, non-transactional steps")
    items = [
        {"title": "Reviewed source", "body": "Bicep or Terraform modules alongside Dataverse solution source", "icon": "folder"},
        {"title": "Deploy infrastructure", "body": "Target subscription/resource group; state stays in a remote backend", "icon": "terminal"},
        {"title": "Import solution", "body": "Use the deployed resources, endpoints, identities and target settings", "icon": "package"},
        {"title": "Verify end to end", "body": "Check resources, identities, import result and runtime behaviour", "icon": "validate", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 150, 250, 220, 20, items)
    note_strip(parts, 52, 420, 1056, 64, "Failure between steps leaves partial state. Terraform state and plans are not artefact content; each layer needs its own recovery path and observation.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def sharepoint_template_release() -> str:
    w, h = 1160, 580
    parts = base(w, h, "SharePoint template release", "A PnP template provisions site content; the target site, identity and permissions are per environment")
    items = [
        {"title": "Reviewed template", "body": "PnP template stored in source or assets; site-specific values excluded", "icon": "folder"},
        {"title": "Build artefact", "body": "Package the template with the solution or asset set", "icon": "package"},
        {"title": "Apply per target", "body": "Run PnP PowerShell against the target site with scoped Graph permissions and certificate or managed identity", "icon": "deploy"},
        {"title": "Verify site", "body": "Check lists, pages, web parts, terms and permissions on the target", "icon": "validate", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 146, 250, 230, 20, items)
    note_strip(parts, 52, 430, 1056, 64, "Preview comparison lists template files without comparing live site content. Verify the provisioned site and keep site URLs, secrets and permission grants outside the artefact.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def code_check_coverage() -> str:
    w, h = 1160, 680
    parts = base(w, h, "What each code check can see", "Fast checks cover source and package; only real environments prove behaviour")
    checks = [
        ("Static analysers", "Roslyn analyzers and ESLint preset", "Source during build", "Known dangerous patterns, secrets, state and retrieval habits", "Runtime behaviour and package-only issues", "code", NOTE, INK, INK),
        ("Solution Checker", "Package rules", "Packed solution", "Component, registration, deprecated patterns and package best practice", "Your logic or target configuration", "validate", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT),
        ("Unit tests + test double", "Fake service boundary", "Your code against a model", "Business logic, edge cases and exception paths", "Real security roles, query limits and throttling", "test", NOTE, INK, INK),
        ("Deployment and integration tests", "Real Dataverse target", "A live validation or test environment", "Import, upgrade, permissions, integrations and journeys", "Every production data condition or user experience", "database", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT),
    ]
    x0, cw, gap = 52, 246, 20
    for i, (title, sub, sees, catches, misses, icon, fill, stroke, color) in enumerate(checks):
        x = x0 + i * (cw + gap)
        card(parts, x, 128, cw, 412, title, sub, icon=icon, fill=fill, stroke=stroke, title_color=color, body_color=TEXT_SOFT, title_size=13.5, body_size=11, wrap_title=24, wrap_body=34, icon_color=color)
        rows = [("SEES", sees, 218), ("CATCHES WELL", catches, 284), ("MISSES", misses, 370)]
        for label, text, yy in rows:
            parts.append(text_lines(x + 16, yy, [label], 9.5, MUTED, weight="700", family=MONO))
            parts.append(text_lines(x + 16, yy + 21, wrap(text, 34), 11.2, TEXT_SOFT, leading=15.5))
    note_strip(parts, 52, 578, 1056, 64, "Use them as complements: a fake proves your logic against your model of Dataverse, while environment tests prove the target can import, authorise and behave.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def plugin_build_map_identity() -> str:
    w, h = 1160, 600
    parts = base(w, h, "Compiled components: build, sign, map and deploy", "Build from source, inject output into the solution package and patch runtime identity per target")
    items = [
        {"title": "Source project", "body": "Plug-in, workflow activity or PCF control in Git", "icon": "code"},
        {"title": "Build and sign", "body": "Pinned build; sign assembly before packing", "icon": "terminal"},
        {"title": "Map into solution", "body": "Folder, FileToFile or FileToPath mapping injects built output", "icon": "layers"},
        {"title": "Build package", "body": "Managed and unmanaged forms from reviewed source", "icon": "package", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Deploy with target identity", "body": "Patch plug-in managed identity applicationId and report federated credential per target", "icon": "key", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 142, 196, 238, 18, items)
    note_strip(parts, 52, 436, 1056, 64, "Keep bin, obj and local SDK folders out of the artefact. Runtime plug-in identity is not the deployment identity; rotate and revoke credentials deliberately.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def role_definition_vs_assignment() -> str:
    w, h = 1160, 600
    parts = base(w, h, "Security definitions travel; assignments are applied per environment", "The solution ships roles and profiles; principals and owner-team membership differ")
    panel(parts, 52, 130, 410, 354, "IN THE SOLUTION", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    left = [
        ("Security role definitions", "Privileges and scope definitions as solution components", "users"),
        ("Column security profiles", "Field-level restrictions that travel as definitions", "lock"),
        ("Component and dependency metadata", "What the solution carries; not who receives it", "package"),
    ]
    for i, (title, body, icon) in enumerate(left):
        card(parts, 68, 166 + i * 92, 378, 78, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=10.8, wrap_title=30, wrap_body=50, icon_size=20)
    arrow(parts, 466, 307, 546, 307)
    parts.append(text_lines(506, 290, ["deploy"], 10, MUTED, anchor="middle", weight="600"))
    panel(parts, 550, 130, 558, 354, "APPLIED AFTER DEPLOYMENT PER TARGET", fill=SOFT, stroke=SOFT_BORDER)
    right = [
        ("Principals and direct roles", "Add or replace a role for an Entra group or user in a business unit", "users"),
        ("Column profiles and owner teams", "Apply profile assignments and team membership per target", "validate"),
        ("Assignments and exceptions", "Rules can add, replace or remove; broad replace rules need care", "warning"),
    ]
    for i, (title, body, icon) in enumerate(right):
        card(parts, 566, 166 + i * 92, 526, 78, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.8, wrap_title=34, wrap_body=68, icon_size=20)
    note_strip(parts, 52, 522, 1056, 60, "Assignments do not create principals, teams, roles or connections. Verify effective access for representative personas after deployment.", wrap_chars=112, fill=SOFT, stroke=SOFT_BORDER, color=TEXT_SOFT, icon="eye")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def shared_implementation_upgrade() -> str:
    w, h = 1160, 640
    parts = base(w, h, "One shared implementation, many thin repositories", "Platform releases once; each application adopts its pinned version deliberately")
    card(parts, 380, 124, 400, 76, "Shared implementation release vNext", "Templates, scripts, actions, security fixes and tests", icon="pipeline", fill=INK, title_color="#ffffff", body_color="#dbe8ec", title_size=14, body_size=11.5, wrap_title=34, wrap_body=48)
    apps = [
        (52, "Application A", "pin updated after checks", "Adopts now; regeneration reviewed and tests pass", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "deploy"),
        (412, "Application B", "pin stays on prior tag", "Schedules upgrade window; no urgent fix needed", NOTE, INK, INK, "clock"),
        (772, "Application C", "pin ready for review", "Reads upgrade notes; regenerates files and compares diff", NOTE, INK, INK, "branch"),
    ]
    for x, title, pin, body, fill, stroke, color, icon in apps:
        card(parts, x, 290, 336, 164, title, [pin, body], icon=icon, fill=fill, stroke=stroke, title_color=color, title_size=14, body_size=11.5, wrap_title=30, wrap_body=40)
        arrow(parts, 580, 202, x + 168, 286, dash=False)
    note_strip(parts, 52, 488, 1056, 64, "Application repositories stay thin: configuration, solutions, assets, data, hooks and small generated callers. Platform owners upgrade one shared implementation; application teams own their release choices.", wrap_chars=114, fill=SOFT, stroke=SOFT_BORDER, color=TEXT_SOFT, icon="layers")
    note_strip(parts, 52, 570, 1056, 50, "Pin to exact tags or commits, review generated-file changes and use shared template version checks to catch stale callers.", wrap_chars=120)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def review_and_protection_gates() -> str:
    w, h = 1160, 600
    parts = base(w, h, "Protect the path into production", "Source review gate merges; environment controls gate deployment")
    items = [
        {"title": "Feature branch", "body": "Small change; no direct access to production", "icon": "branch"},
        {"title": "Pull request", "body": "Required checks, reviewers and CODEOWNERS on privileged files", "icon": "eye"},
        {"title": "Protected branch", "body": "Required status checks; merge queue where available", "icon": "lock", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Build once and publish", "body": "Numbered artefact; release tags and deployments from protected movement", "icon": "package"},
        {"title": "Environment gate and deploy", "body": "Approval and environment protection before production; verify evidence", "icon": "approval", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 146, 196, 236, 18, items)
    note_strip(parts, 52, 428, 1056, 64, "GitHub uses rulesets, CODEOWNERS, environments and protection rules; Azure DevOps uses branch policies, reviewers, environments and checks. Private-plan approval limits still apply.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def power_pages_models() -> str:
    w, h = 1160, 660
    parts = base(w, h, "Three Power Pages site release models", "Standard, enhanced and code sites store and deploy content differently")
    models = [
        (52, "Standard data model", "Portal configuration and site files live outside the solution", ["pac pages download / upload", "Per-environment deployment profile", "Review deletion manifest"], "Risk: deletion, secrets, site drift", NOTE, INK, INK, "upload"),
        (412, "Enhanced data model", "Solution-aware tables and site components in Dataverse", ["Managed solution carries components", "Environment variables and connection references", "Site upload or activation as required"], "Risk: missing components, unmanaged layers", TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "layers"),
        (772, "Power Pages code site", "SPA built from a project and packaged or uploaded", ["Build with pinned Node and lockfile", "pac pages upload-code-site", "No deployment profiles"], "Risk: stale bundles, runtime env values", AMBER_SOFT, AMBER_BORDER, AMBER_TEXT, "code"),
    ]
    for x, title, body, steps, risk, fill, stroke, color, icon in models:
        card(parts, x, 130, 336, 388, title, body, icon=icon, fill=fill, stroke=stroke, title_color=color, body_color=TEXT_SOFT, title_size=14, body_size=11.5, wrap_title=28, wrap_body=42, icon_color=color)
        sy = 244
        for step in steps:
            parts.extend(rounded_card(x + 16, sy, 304, 52, NOTE, stroke, 1.2, 5, shadow=False))
            parts.append(text_lines(x + 28, sy + 31, wrap(step, 42), 11.5, TEXT_SOFT, leading=14))
            sy += 60
        parts.append(text_lines(x + 16, 478, [risk], 11.5, AMBER_TEXT if color != AMBER_TEXT else color, weight="600"))
    note_strip(parts, 52, 544, 1056, 64, "All models need per-environment site URLs, authentication, permissions, secrets and post-upload verification. A green import or upload does not prove the site works.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def pinned_inputs_to_lock() -> str:
    w, h = 1160, 580
    parts = base(w, h, "Pin inputs once, lock at build, reuse at deployment", "A dependency change affects the next build, not packages already built")
    items = [
        {"title": "Pinned inputs", "body": "PAC CLI, modules, NuGet, Node, actions and runners declared with exact versions where practical", "icon": "sliders"},
        {"title": "BUILD resolves", "body": "Runs the build and records dependency lock and build metadata in the artefact", "icon": "package", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Immutable artefact", "body": "Contains package, dependency lock, scripts and build identity", "icon": "tag"},
        {"title": "DEPLOY reads lock", "body": "Promotes the same build; never re-resolves packages or rebuilds", "icon": "deploy", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 146, 246, 232, 20, items)
    note_strip(parts, 52, 438, 1056, 64, "Hosted images, cloud package feeds and platform services still change. Retention, exact build identity and recorded evidence are what make a release reproducible.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def managed_environment_controls() -> str:
    w, h = 1160, 700
    parts = base(w, h, "Environment controls around a release", "Tenant, group, managed environment and pipeline controls layer together")
    panel(parts, 52, 124, 1056, 470, "TENANT / ENTRA ID / PURVIEW", fill=SOFT, stroke=SOFT_BORDER)
    panel(parts, 96, 166, 968, 396, "ENVIRONMENT GROUP + SECURITY GROUPS + DLP / CONDITIONAL ACCESS", fill=NOTE, stroke=INK)
    panel(parts, 140, 208, 880, 318, "MANAGED ENVIRONMENT (LICENSING): SHARING LIMITS · SOLUTION CHECKER · BACKUP RETENTION", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    card(parts, 180, 260, 800, 110, "Environment: development / test / production", "Dataverse data · app users and roles · connections and connection references · environment values · flows and agents", icon="database", fill=NOTE, stroke=INK, title_size=14, body_size=12, wrap_title=46, wrap_body=76)
    card(parts, 180, 396, 380, 100, "Pipeline approvals and identity", "Branch policies, deployment approvals, service connection / OIDC and environment-scoped secrets", icon="approval", fill=NOTE, stroke=INK, title_size=13, body_size=11, wrap_title=30, wrap_body=48)
    card(parts, 600, 396, 380, 100, "Tenant policy stays outside YAML", "Conditional Access, environment groups, DLP, connector and MCP allow lists, audit retention", icon="lock", fill=AMBER_SOFT, stroke=AMBER_BORDER, title_color=AMBER_TEXT, title_size=13, body_size=11, wrap_title=30, wrap_body=48, icon_color=AMBER_TEXT)
    parts.append(text_lines(w / 2, 636, ["Licensing, admin-centre settings and approval rules depend on plan; verify current platform limits for every environment."], 12.5, TEXT_SOFT, anchor="middle", weight="600"))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def harness_choice() -> str:
    w, h = 1160, 640
    parts = base(w, h, "Choose a Copilot Studio harness and plan upgrades", "Harness changes capabilities, billing and upgrade behaviour; check the current comparison")
    harnesses = [
        (52, "Standard harness", "Bounded, rule-based topics and actions", ["Component collections: topics, knowledge, actions, entities", "Uses existing Copilot Studio licensing", "No skills or memory", "Upgrade creates a new agent copy"], TEAL_SOFT, TEAL_BORDER, TEAL_TEXT, "intent"),
        (412, "Customer Conversation harness", "External voice and chat scenarios", ["Multi-agent escalation", "Uses Copilot Credits", "Match channels, authentication and telemetry", "Evaluate before production"], NOTE, INK, INK, "users"),
        (772, "Microsoft Copilot harness", "Long-running, reasoning-heavy processes", ["Instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory", "Usage-based Copilot Credits", "Connected agents delegate only to same harness", "No upgrade path back to standard"], AMBER_SOFT, AMBER_BORDER, AMBER_TEXT, "agent"),
    ]
    for x, title, sub, bullets, fill, stroke, color, icon in harnesses:
        card(parts, x, 130, 336, 388, title, sub, icon=icon, fill=fill, stroke=stroke, title_color=color, body_color=TEXT_SOFT, title_size=14, body_size=11.5, wrap_title=30, wrap_body=42, icon_color=color)
        by = 248
        for bullet in bullets:
            lines = wrap(bullet, 36)
            parts.append(f'<circle cx="{x + 22:g}" cy="{by - 4:g}" r="3" fill="{color}"/>')
            parts.append(text_lines(x + 32, by, lines, 11.5, TEXT_SOFT, leading=15))
            by += len(lines) * 15 + 17
    note_strip(parts, 52, 546, 1056, 64, "Model changes are releases: evaluate against the new default, record harness and model in evidence and keep the old agent available until the new copy is proven.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def cloud_flow_release_view() -> str:
    w, h = 1160, 600
    parts = base(w, h, "Solution-aware cloud flow release", "Connection references and variables travel; target bindings, ownership and activation do not")
    panel(parts, 52, 130, 490, 360, "IN THE SOLUTION", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    left = [
        ("Flow definition", "Triggers, actions and expressions", "pipeline"),
        ("Connection references", "Definitions point at target connections", "tag"),
        ("Environment variable definitions", "Target values supplied at deployment", "sliders"),
        ("Process ownership setup", "Who activates and runs flows after deployment", "users"),
    ]
    for i, (title, body, icon) in enumerate(left):
        card(parts, 68, 166 + i * 80, 458, 68, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=10.8, wrap_title=32, wrap_body=60, icon_size=20)
    panel(parts, 592, 130, 516, 360, "PER ENVIRONMENT AFTER IMPORT", fill=SOFT, stroke=SOFT_BORDER)
    right = [
        ("Connections", "Create, consent and share with the process owner", "key"),
        ("Activation and drafts", "Turn on or publish released flows; drafts stay out of release", "deploy"),
        ("Ownership and access", "Service account or owner must have required licences and access", "users"),
        ("Verify and monitor", "Run history, trigger checks and smoke tests prove the flow works", "monitor"),
    ]
    for i, (title, body, icon) in enumerate(right):
        card(parts, 608, 166 + i * 80, 484, 68, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.8, wrap_title=34, wrap_body=64, icon_size=20)
    note_strip(parts, 52, 520, 1056, 60, "Non-solution flows use direct connections and are not portable through ALM. Create flows inside a solution when they need the shared release path.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def canvas_app_release_view() -> str:
    w, h = 1160, 590
    parts = base(w, h, "Canvas app release view", "The app and its metadata travel in the solution; connections, sharing and runtime data stay target-specific")
    panel(parts, 52, 128, 500, 344, "IN THE SOLUTION", fill=TEAL_SOFT, stroke=TEAL_BORDER, label_color=TEAL_TEXT)
    left = [
        ("App definition and source", "Solution component and source files managed in Git", "code"),
        ("Connection references", "Definitions for connectors used by the app", "tag"),
        ("Environment variables", "Per-target values without secrets in source", "sliders"),
        ("App metadata", "App module, sitemap and component relationships", "package"),
    ]
    for i, (title, body, icon) in enumerate(left):
        card(parts, 68, 162 + i * 75, 468, 64, title, body, icon=icon, fill=NOTE, stroke=INK, title_size=12.5, body_size=10.8, wrap_title=32, wrap_body=62, icon_size=20)
    panel(parts, 600, 128, 508, 344, "PER ENVIRONMENT AFTER DEPLOYMENT", fill=SOFT, stroke=SOFT_BORDER)
    right = [
        ("Connections and sharing", "Create, share with users and process owners; consent where required", "key"),
        ("Publish and access", "Publish app version and check user/security-group access", "users"),
        ("Data and permissions", "Check data sources, roles and environment access", "database"),
        ("Smoke test journeys", "Test key screens and connector calls with representative personas", "test"),
    ]
    for i, (title, body, icon) in enumerate(right):
        card(parts, 616, 162 + i * 75, 476, 64, title, body, icon=icon, fill=NOTE, stroke=SOFT_BORDER, title_size=12.5, body_size=10.8, wrap_title=32, wrap_body=64, icon_size=20)
    note_strip(parts, 52, 500, 1056, 58, "A canvas app can import cleanly and still fail on connection, sharing or data permissions. Test with a real user persona in the target.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def feature_flag_rollout() -> str:
    w, h = 1160, 580
    parts = base(w, h, "Feature flags change exposure, not the deployed build", "One artefact reaches every environment; flags decide who sees the new behaviour")
    items = [
        {"title": "Flag in reviewed source", "body": "Owner, purpose, default, audience rule and removal date", "icon": "flag"},
        {"title": "Build and deploy once", "body": "Same numbered artefact and build identity to every target", "icon": "package", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Enable by ring", "body": "Internal or pilot audience via target config or flag table; verify both paths", "icon": "sliders"},
        {"title": "Monitor and retire", "body": "Watch errors and business measures, turn off if needed, remove dead branch and flag", "icon": "recover", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 146, 246, 236, 20, items)
    note_strip(parts, 52, 446, 1056, 64, "A flag is not testing, approval or schema rollback. It cannot undo records, emails or migrations, and disabling it is still a controlled operational change.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def frontend_build_map() -> str:
    w, h = 1160, 580
    parts = base(w, h, "Frontend build to web resource package", "Build from the lockfile, map only declared output and keep environment endpoints outside")
    items = [
        {"title": "Project + lockfile", "body": "Front-end source and package lock in Git", "icon": "folder"},
        {"title": "Pinned build", "body": "Pinned Node and npm ci produce dist output", "icon": "terminal"},
        {"title": "Solution mapping", "body": "Folder, FileToFile or FileToPath injects declared output only", "icon": "layers"},
        {"title": "Pack and deploy", "body": "Map into the solution package; deploy and verify from target", "icon": "package", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 146, 250, 226, 20, items)
    note_strip(parts, 52, 432, 1056, 64, "Keep node_modules and build output out of source. Runtime endpoints belong in target configuration; a bundle with a development URL baked in deploys quietly and fails in production.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def migration_rehearsal_reconciliation() -> str:
    w, h = 1160, 620
    parts = base(w, h, "Rehearse, cut over and reconcile", "A migration release is a controlled series of evidence-producing steps")
    items = [
        {"title": "Map and baseline", "body": "Source-to-target mapping, keys, scope and starting state", "icon": "layers"},
        {"title": "Rehearse on a copy", "body": "Timed full or sample load; record throughput, failures and interventions", "icon": "test"},
        {"title": "Freeze and cut over", "body": "Stop writes or load delta; run the rehearsed sequence with checkpoints", "icon": "clock"},
        {"title": "Reconcile", "body": "Counts, keys, relationships, business assertions and exception register", "icon": "validate", "fill": TEAL_SOFT, "stroke": TEAL_BORDER, "title_color": TEAL_TEXT},
        {"title": "Sign off or recover", "body": "Named owners accept exact target and extract; fix forward, restore or extend window as decided", "icon": "approval", "fill": INK, "title_color": "#ffffff", "body_color": "#dbe8ec"},
    ]
    flow_row(parts, 52, 144, 196, 244, 18, items)
    # Return loop from reconciliation to source mapping/rehearsal.
    parts.append(
        f'<path d="M 930 392 C 930 444, 560 444, 560 444 C 400 444, 230 430, 230 392" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#amber-arrow)"/>'
    )
    parts.append(text_lines(580, 460, ["remediate exceptions and re-run affected checks"], 11.5, AMBER_TEXT, anchor="middle", weight="600"))
    note_strip(parts, 52, 498, 1056, 64, "A migration is finished when the business can use the data and every exception has an owner, not when the load finishes without an error message.", wrap_chars=112)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def list_box(parts, x, y, w, h, label, items, fill, stroke, color, wrap_chars=62):
    parts.extend(rounded_card(x, y, w, h, fill, stroke, 1.4, 6, shadow=False))
    parts.append(text_lines(x + 14, y + 18, [label], 9.5, color, weight="700", family=MONO))
    yy = y + 37
    for item in items:
        lines = wrap(item, wrap_chars)
        parts.append(f'<circle cx="{x + 16:g}" cy="{yy - 4:g}" r="2.6" fill="{color}"/>')
        parts.append(text_lines(x + 25, yy, lines, 10.8, TEXT_SOFT, leading=13.5))
        yy += len(lines) * 13.5 + 4


def solution_integration_models() -> str:
    w, h = 1160, 820
    parts = base(w, h, "Two ways to integrate changes", "Compose separate solutions at runtime, or merge source changes before one build")
    # Left: runtime integration.
    panel(parts, 52, 120, 516, 610, "RUNTIME INTEGRATION - SEPARATE SOLUTIONS", fill=SOFT, stroke=SOFT_BORDER)
    card(parts, 72, 190, 220, 58, "Team A source + solution", None, "folder", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    card(parts, 308, 190, 220, 58, "Team B source + solution", None, "folder", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    arrow(parts, 182, 250, 182, 274)
    arrow(parts, 418, 250, 418, 274)
    card(parts, 72, 280, 220, 54, "Package A", None, "package", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    card(parts, 308, 280, 220, 54, "Package B", None, "package", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    arrow(parts, 182, 336, 236, 366)
    arrow(parts, 418, 336, 364, 366)
    card(parts, 72, 372, 476, 140, "TARGET ENVIRONMENT", None, "database", fill=NOTE, stroke=INK, title_size=12, wrap_title=30)
    for i, (label, fill, stroke) in enumerate(
        [
            ("Managed B layer", TEAL_SOFT, TEAL_BORDER),
            ("Managed A layer", TEAL_SOFT, TEAL_BORDER),
            ("System base layer", SOFT, SOFT_BORDER),
        ]
    ):
        ly = 398 + i * 32
        parts.extend(rounded_card(92, ly, 430, 25, fill, stroke, 1.1, 4, shadow=False))
        parts.append(text_lines(104, ly + 17, [label], 10.5, TEXT_SOFT, weight="700"))
    parts.append(text_lines(546, 496, ["deployment order and layers"], 10, AMBER_TEXT, anchor="end", weight="600"))
    list_box(
        parts,
        72,
        526,
        476,
        84,
        "PROS",
        ["Independent release timing and smaller packages", "Clear solution ownership for each team", "Different deployment cadences where dependencies allow"],
        TEAL_SOFT,
        TEAL_BORDER,
        TEAL_TEXT,
        wrap_chars=66,
    )
    list_box(
        parts,
        72,
        620,
        476,
        94,
        "TRADE-OFFS",
        ["Dependency order, prefix and layer precedence can conflict", "Overlapping root components or unmanaged layers hide changes", "More cross-team environment testing and coordination cost"],
        AMBER_SOFT,
        AMBER_BORDER,
        AMBER_TEXT,
        wrap_chars=66,
    )
    # Right: source integration.
    panel(parts, 592, 120, 516, 610, "SOURCE INTEGRATION - MERGE IN GIT FIRST", fill=SOFT, stroke=SOFT_BORDER)
    card(parts, 612, 190, 220, 58, "Team A branch", None, "branch", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    card(parts, 848, 190, 220, 58, "Team B branch", None, "branch", fill=NOTE, stroke=INK, title_size=11.5, wrap_title=28)
    arrow(parts, 722, 250, 760, 274)
    arrow(parts, 958, 250, 920, 274)
    card(parts, 632, 280, 436, 56, "Reviewed merge in Git", "CODEOWNERS and path review; conflicts resolved before build", icon="eye", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=12, body_size=10.5, wrap_title=34, wrap_body=68, icon_color=TEAL_TEXT)
    arrow(parts, 850, 338, 850, 364)
    card(parts, 632, 370, 436, 56, "Pinned build once and package", "One integrated managed artefact from the merged source", icon="package", fill=NOTE, stroke=INK, title_size=12, body_size=10.5, wrap_title=34, wrap_body=68)
    arrow(parts, 850, 428, 850, 456)
    card(parts, 632, 462, 436, 62, "TARGET ENVIRONMENT", "Managed solution layer above system base; verify one result", icon="database", fill=NOTE, stroke=INK, title_size=11.5, body_size=10.5, wrap_title=34, wrap_body=68)
    list_box(
        parts,
        612,
        534,
        476,
        84,
        "PROS",
        ["One reviewed source; integration conflicts found before release", "One build, one target layer and one test path", "Ownership by CODEOWNERS and path, not runtime layers"],
        TEAL_SOFT,
        TEAL_BORDER,
        TEAL_TEXT,
        wrap_chars=66,
    )
    list_box(
        parts,
        612,
        628,
        476,
        88,
        "TRADE-OFFS",
        ["Shared release cadence; one change may wait for the combined build", "Merge conflicts in XML/YAML source and shared build ownership", "Package size or platform limits can still require a split"],
        AMBER_SOFT,
        AMBER_BORDER,
        AMBER_TEXT,
        wrap_chars=66,
    )
    note_strip(parts, 52, 748, 1056, 54, "Integrate in source first when changes must agree; keep separate solutions only for genuine independent lifecycle, segmentation or platform boundaries.", wrap_chars=126)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def solution_integration_decision() -> str:
    w, h = 1160, 640
    parts = base(w, h, "Where should these changes be integrated?", "Prefer source integration for coupled change; reserve runtime composition for genuine boundaries")
    card(parts, 330, 116, 500, 54, "Two areas of an application need to change", None, icon="layers", fill=INK, title_color="#ffffff", title_size=13.5, wrap_title=42)
    arrow(parts, 580, 172, 580, 196)
    card(parts, 260, 202, 640, 72, "Do they share tables or schema, change together often, or need one review?", None, icon="intent", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=12.5, wrap_title=68, icon_color=TEAL_TEXT)
    arrow(parts, 500, 276, 330, 306)
    arrow(parts, 660, 276, 830, 306)
    parts.append(text_lines(398, 292, ["yes"], 10.5, TEAL_TEXT, weight="700", anchor="middle"))
    parts.append(text_lines(770, 292, ["no / independent owners"], 10.5, AMBER_TEXT, weight="700", anchor="middle"))
    card(parts, 52, 310, 516, 216, "Integrate in source first", "Merge branches through review, build once from the merged source and deploy one package. If a component still needs its own release cadence, split the solution boundary after source integration and use feature flags to decouple exposure.", icon="branch", fill=TEAL_SOFT, stroke=TEAL_BORDER, title_color=TEAL_TEXT, title_size=14, body_size=11.5, wrap_title=34, wrap_body=72)
    card(parts, 592, 310, 516, 216, "Consider separate solutions", "Use runtime composition only where owners and release cadence are genuinely independent or platform size or segmentation requires a split. Keep one publisher per app, explicit dependency order and no overlapping root components or unmanaged layers.", icon="layers", fill=AMBER_SOFT, stroke=AMBER_BORDER, title_color=AMBER_TEXT, title_size=14, body_size=11.5, wrap_title=34, wrap_body=72, icon_color=AMBER_TEXT)
    note_strip(parts, 52, 554, 1056, 56, "Always keep source in Git, build once, deploy managed downstream and prevent unmanaged layers. Revisit the split if coordinating layers costs more than shipping.", wrap_chars=126)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def automation_composition_layers() -> str:
    w, h = 1160, 630
    parts = base(
        w,
        h,
        "Three layers for a state-aware release",
        "YAML orchestrates; PPBT tasks and PAC CLI give lower-level pieces; PowerShell wraps state-aware actions",
    )
    bands = [
        (
            130,
            "PIPELINE YAML",
            "Orchestration",
            "pipeline",
            TEAL_SOFT,
            TEAL_BORDER,
            TEAL_TEXT,
            [
                "Triggers, stages and jobs",
                "Target matrix and simple conditions",
                "Approvals, environments and permissions",
                "Calls one reviewed state-aware deploy script",
            ],
            "YAML chooses where, when and who approves; not state-aware decisions.",
        ),
        (
            272,
            "PPBT TASKS AND PAC CLI",
            "Lower-level pieces",
            "terminal",
            NOTE,
            INK,
            INK,
            [
                "List solutions, import, pack and check",
                "Separate operations for import and upgrade",
                "Command output parsed by your wrapper script",
                "Same CLI on Azure DevOps and GitHub",
            ],
            "One task or command does one operation; joining them needs a script.",
        ),
        (
            414,
            "POWERSHELL MODULE",
            "State-aware actions",
            "code",
            AMBER_SOFT,
            AMBER_BORDER,
            AMBER_TEXT,
            [
                "Get-DataverseSolution reads target state",
                "Get-DataverseSolutionFile reads package metadata",
                "Import-DataverseSolution imports or stages upgrade",
                "Invoke-DataverseSolutionUpgrade promotes a staged upgrade",
            ],
            "Cmdlets wrap solution mechanics; your script still owns release policy.",
        ),
    ]
    for y, title, sub, icon, fill, stroke, color, items, note in bands:
        parts.extend(rounded_card(52, y, 1056, 122, fill, stroke, 1.6, 8, shadow=False))
        parts.append(icon_use(icon, 70, y + 18, 28, color))
        parts.append(text_lines(108, y + 34, [title], 13.5, color, weight="700"))
        parts.append(text_lines(70, y + 62, [sub], 11.5, TEXT_SOFT, weight="600"))
        parts.append(text_lines(70, y + 88, wrap(note, 36), 10.5, TEXT_SOFT, leading=13.5))
        for i, item in enumerate(items):
            col = i % 2
            row = i // 2
            x = 300 + col * 400
            cy = y + 14 + row * 52
            parts.extend(rounded_card(x, cy, 390, 44, NOTE, stroke, 1.1, 5, shadow=False))
            lines = wrap(item, 54)
            ty = cy + (26 if len(lines) == 1 else 19)
            parts.append(text_lines(x + 12, ty, lines, 10.8, TEXT_SOFT, leading=13.5))
    note_strip(
        parts,
        52,
        556,
        1056,
        54,
        "Move the whole state-check and import block into one reviewed script; keep gates in YAML and reports as evidence.",
        wrap_chars=122,
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def automation_approach_pros_cons() -> str:
    w, h = 1160, 780
    parts = base(w, h, "Choose by responsibility, not ideology", "Each mechanism has a sweet spot and a boundary that belongs in another layer")
    columns = [
        (
            52,
            "Pipeline YAML",
            "Orchestration and control flow",
            "pipeline",
            TEAL_SOFT,
            TEAL_BORDER,
            TEAL_TEXT,
            [
                "Visible stage, job and environment graph in source",
                "Approvals, permissions, identities and audit built in",
                "Matrices and simple conditions choose target or job",
                "Thin boundary: call one script, publish its report",
            ],
            [
                "No loops, JSON transforms or data joins in expressions",
                "Joining list output to import paths needs many steps",
                "Output variables and conditions become a fragile tangle",
                "YAML expressions cannot be unit tested locally",
            ],
            "Use for: triggers, target selection, gates, approvals and calling reviewed scripts.",
        ),
        (
            412,
            "PPBT tasks and PAC CLI",
            "Lower-level solution operations",
            "terminal",
            NOTE,
            INK,
            INK,
            [
                "Tasks and CLI list, import, pack, unpack and check",
                "Official commands for both Azure DevOps and GitHub",
                "Explicit import and upgrade commands for your script",
                "Keeps archive and solution handling on Microsoft tooling",
            ],
            [
                "Does not decide install, upgrade, skip or fail for you",
                "Output formats and preview commands can change",
                "Auth mode and interactive prompts vary by command",
                "Needs wrapper scripts for loops, checks and exit codes",
            ],
            "Use for: one operation per step, or raw commands called by a reviewed script.",
        ),
        (
            772,
            "PowerShell module",
            "Rnwood.Dataverse.Data.PowerShell",
            "code",
            AMBER_SOFT,
            AMBER_BORDER,
            AMBER_TEXT,
            [
                "Get-DataverseSolution returns structured target state",
                "Get-DataverseSolutionFile reads package metadata",
                "Import-DataverseSolution chooses import or upgrade",
                "Invoke-DataverseSolutionUpgrade applies staged upgrades",
            ],
            [
                "Intelligent defaults do not encode your release policy",
                "Check same version, newer target and unmanaged state",
                "Module install, version pin and startup cost on runners",
                "Broad access needs scoped identity and Pester tests",
            ],
            "Use for: state-aware decisions, imports, staged upgrades, data work and reports.",
        ),
    ]
    for x, title, sub, icon, fill, stroke, color, pros, cons, use in columns:
        parts.extend(rounded_card(x, 126, 336, 566, NOTE, INK, 1.7, 8, shadow=False))
        parts.append(icon_use(icon, x + w * 0 + 16, 144, 28, color))
        parts.append(text_lines(x + 54, 164, [title], 14, INK, weight="700"))
        parts.append(text_lines(x + 16, 190, [sub], 11.5, color, weight="600"))
        list_box(parts, x + 16, 212, 304, 152, "STRENGTHS", pros, fill, stroke, color, wrap_chars=38)
        list_box(parts, x + 16, 376, 304, 164, "TRADE-OFFS AND LIMITS", cons, AMBER_SOFT, AMBER_BORDER, AMBER_TEXT, wrap_chars=38)
        parts.extend(rounded_card(x + 16, 552, 304, 112, SOFT, SOFT_BORDER, 1.2, 6, shadow=False))
        parts.append(text_lines(x + 26, 574, ["USE IT FOR"], 9.5, MUTED, weight="700", family=MONO))
        parts.append(text_lines(x + 26, 596, wrap(use, 40), 11.5, TEXT_SOFT, leading=15))
    note_strip(
        parts,
        52,
        708,
        1056,
        48,
        "Keep YAML thin, use PPBT tasks or PAC CLI for raw operations and move multi-step state decisions into one reviewed script.",
        wrap_chars=126,
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def automation_decision_path() -> str:
    w, h = 1160, 650
    parts = base(w, h, "Where should this logic live?", "Match orchestration, raw commands and state-aware decisions to their layer")
    card(
        parts,
        280,
        114,
        600,
        58,
        "Install or upgrade a solution based on target state",
        None,
        icon=None,
        fill=INK,
        title_color="#ffffff",
        title_size=13.5,
        wrap_title=50,
        title_align="center",
    )
    for tx in (220, 580, 940):
        arrow(parts, 580, 174, tx, 214)
    paths = [
        (
            52,
            "Choose target, run gate or approve a stage",
            "Pipeline YAML",
            "triggers, matrices, conditions, environments, permissions",
            "Keep expressions simple; call a script for live state.",
            "pipeline",
            TEAL_SOFT,
            TEAL_BORDER,
            TEAL_TEXT,
        ),
        (
            412,
            "List, pack, check or import one solution",
            "PPBT task or PAC CLI command",
            "lower-level pieces: list, import, pack, unpack, check, export",
            "Good inside a wrapper script; not a policy engine alone.",
            "terminal",
            NOTE,
            INK,
            INK,
        ),
        (
            772,
            "Compare state; install, upgrade, skip or fail",
            "PowerShell script with the module",
            "Get-DataverseSolution, Get-DataverseSolutionFile, Import-DataverseSolution",
            "Whole decision belongs in one script, with one exit code.",
            "code",
            AMBER_SOFT,
            AMBER_BORDER,
            AMBER_TEXT,
        ),
    ]
    for x, question, answer, detail, note, icon, fill, stroke, color in paths:
        card(
            parts,
            x,
            222,
            336,
            244,
            question,
            answer,
            icon=icon,
            fill=fill,
            stroke=stroke,
            title_color=color,
            title_size=13.5,
            body_size=12,
            wrap_title=30,
            wrap_body=42,
            icon_color=color,
        )
        parts.append(text_lines(x + 16, 356, wrap(detail, 44), 11, TEXT_SOFT, leading=14.5))
        parts.append(text_lines(x + 16, 420, wrap(note, 42), 10.5, color, leading=13.5, weight="600"))
    note_strip(
        parts,
        52,
        500,
        1056,
        64,
        "A hybrid is normal: YAML selects the target and gate, one script owns the state check, decision, import, verification and report.",
        wrap_chars=122,
    )
    note_strip(
        parts,
        52,
        574,
        1056,
        46,
        "If YAML and inline PowerShell keep taking turns for one decision, stop adding conditions and move the block into a script.",
        wrap_chars=126,
        fill=SOFT,
        stroke=SOFT_BORDER,
        color=TEXT_SOFT,
        icon="eye",
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def automation_script_boundary() -> str:
    w, h = 1160, 740
    parts = base(
        w,
        h,
        "From tangled pipeline steps to one reviewed script",
        "When a decision spans several steps, move the whole block into a script",
    )
    panel(parts, 52, 120, 516, 524, "TANGLED - YAML AND INLINE POWERSHELL TAKE TURNS", fill=SOFT, stroke=SOFT_BORDER)
    panel(parts, 592, 120, 516, 524, "CLEAN - ONE SCRIPT OWNS THE DECISION", fill=SOFT, stroke=SOFT_BORDER)
    steps = [
        ("YAML", "Step 1: list solutions in target and capture output"),
        ("INLINE PS", "Step 2: parse CLI output into pipeline variables"),
        ("YAML", "Step 3: condition compares versions and selects path"),
        ("YAML", "Step 4: import task or inline script for staged upgrade"),
        ("INLINE PS", "Step 5: inline script reconciles data and writes variables"),
        ("YAML", "Step 6: condition promotes, retries or masks failure"),
    ]
    for index, (layer, body) in enumerate(steps):
        y = 160 + index * 56
        is_yaml = layer == "YAML"
        fill = TEAL_SOFT if is_yaml else AMBER_SOFT
        stroke = TEAL_BORDER if is_yaml else AMBER_BORDER
        color = TEAL_TEXT if is_yaml else AMBER_TEXT
        parts.extend(rounded_card(72, y, 476, 46, fill, stroke, 1.2, 6, shadow=False))
        parts.append(text_lines(86, y + 19, wrap(body, 54), 10.8, TEXT_SOFT, leading=13))
        parts.append(
            text_lines(536, y + 19, [layer], 9.2, color, anchor="end", weight="700", family=MONO)
        )
    note_strip(
        parts,
        72,
        524,
        476,
        90,
        "Output variables, conditions and inline scripts multiply; the decision cannot be tested locally or reused.",
        wrap_chars=58,
    )

    card(
        parts,
        612,
        160,
        476,
        52,
        "YAML selects target, approval and identity; calls the script",
        None,
        icon="pipeline",
        fill=TEAL_SOFT,
        stroke=TEAL_BORDER,
        title_color=TEAL_TEXT,
        title_size=11.8,
        wrap_title=56,
        icon_size=20,
        icon_color=TEAL_TEXT,
    )
    arrow(parts, 850, 212, 850, 228)
    parts.extend(rounded_card(612, 230, 476, 228, NOTE, INK, 1.7, 8, shadow=False))
    parts.append(icon_use("code", 628, 242, 24, INK))
    parts.append(text_lines(662, 260, ["Deploy-DataverseSolution.ps1"], 14, INK, weight="700"))
    parts.append(text_lines(628, 280, ["One reviewed PowerShell file, tested with Pester"], 11, MUTED, weight="600"))
    script_items = [
        "connect using the environment-scoped identity",
        "read package metadata and live target state",
        "choose install, update, upgrade, skip or fail",
        "stage upgrade, run data migration, promote",
        "verify final state and write a JSON report",
    ]
    for i, item in enumerate(script_items):
        yy = 314 + i * 26
        parts.append(f'<circle cx="638" cy="{yy - 4:g}" r="2.8" fill="{TEAL_TEXT}"/>')
        parts.append(text_lines(650, yy, [item], 11.3, TEXT_SOFT, weight="500"))
    arrow(parts, 850, 458, 850, 474)
    card(
        parts,
        612,
        476,
        476,
        52,
        "YAML publishes report; non-zero exit blocks promotion",
        None,
        icon="validate",
        fill=INK,
        title_color="#ffffff",
        title_size=11.8,
        wrap_title=54,
        icon_size=20,
        icon_color="#a7d9d0",
    )
    note_strip(
        parts,
        612,
        552,
        476,
        66,
        "Test against a disposable target, review one file and change release policy in one place.",
        wrap_chars=58,
        fill=TEAL_SOFT,
        stroke=TEAL_BORDER,
        color=TEAL_TEXT,
        icon="validate",
    )
    note_strip(
        parts,
        52,
        662,
        1056,
        56,
        "If a condition parses command output or one decision drives several steps, move the whole block into a script with one exit code.",
        wrap_chars=122,
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def composed_delivery_flow() -> str:
    w, h = 1160, 640
    parts = base(
        w,
        h,
        "A state-aware release: install, upgrade or skip",
        "YAML orchestrates; one script checks target state, chooses the action and reports evidence",
    )
    items = [
        {
            "title": "YAML pipeline",
            "body": "Pick target, apply approval and permissions, call one reviewed deploy script",
            "icon": "pipeline",
            "fill": TEAL_SOFT,
            "stroke": TEAL_BORDER,
            "title_color": TEAL_TEXT,
        },
        {
            "title": "State check",
            "body": "Read package metadata and target state: installed, version, managed or unmanaged, upgrade staged",
            "icon": "eye",
        },
        {
            "title": "Script decision",
            "body": "Missing: import. Older: update or staged upgrade. Same: skip. Newer or unmanaged: fail",
            "icon": "code",
            "fill": AMBER_SOFT,
            "stroke": AMBER_BORDER,
            "title_color": AMBER_TEXT,
        },
        {
            "title": "Verified evidence",
            "body": "Expected version active, JSON report retained, non-zero exit blocks promotion",
            "icon": "validate",
            "fill": INK,
            "title_color": "#ffffff",
            "body_color": "#dbe8ec",
        },
    ]
    flow_row(parts, 52, 146, 250, 210, 20, items)
    note_strip(
        parts,
        52,
        390,
        1056,
        64,
        "YAML owns target, approval and identity; one script owns state check, action selection, data migration, verification and exit code.",
        wrap_chars=120,
    )
    note_strip(
        parts,
        52,
        470,
        1056,
        64,
        "Do not wire list, import and upgrade steps through YAML outputs and conditions. Move the decision into the script and publish its report.",
        wrap_chars=120,
    )
    note_strip(
        parts,
        52,
        550,
        1056,
        64,
        "In the script: Get-DataverseSolutionFile and Get-DataverseSolution read state; Import-DataverseSolution imports or stages; Invoke-DataverseSolutionUpgrade promotes a staged upgrade.",
        wrap_chars=120,
        fill=TEAL_SOFT,
        stroke=TEAL_BORDER,
        color=TEAL_TEXT,
        icon="code",
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


GENERATORS = {
    "automation-composition-layers": automation_composition_layers,
    "automation-approach-pros-cons": automation_approach_pros_cons,
    "automation-decision-path": automation_decision_path,
    "automation-script-boundary": automation_script_boundary,
    "composed-delivery-flow": composed_delivery_flow,
    "solution-integration-models": solution_integration_models,
    "solution-integration-decision": solution_integration_decision,
    "solution-layer-stack": solution_layer_stack,
    "base-and-application-layer-ownership": base_application_ownership,
    "component-inclusion-modes": component_inclusion_modes,
    "solution-install-update-upgrade-decision": solution_install_update_upgrade,
    "connection-vs-connection-reference": connection_vs_reference,
    "connector-deployment-order": connector_deployment_order,
    "code-app-publish-routes": code_app_routes,
    "desktop-flow-release-dependencies": desktop_flow_dependencies,
    "dataflow-layer-and-portal-fixup": dataflow_layer_fixup,
    "agent-source-authority": agent_source_authority,
    "agent-release-boundaries": agent_release_boundaries,
    "cmr-git-to-target": cmr_release_path,
    "fabric-workspace-release": fabric_workspace_release,
    "infrastructure-and-solution-order": infrastructure_and_solution_order,
    "sharepoint-template-release": sharepoint_template_release,
    "code-check-coverage": code_check_coverage,
    "plugin-build-map-and-identity": plugin_build_map_identity,
    "role-definition-vs-assignment": role_definition_vs_assignment,
    "shared-implementation-upgrade": shared_implementation_upgrade,
    "review-and-protection-gates": review_and_protection_gates,
    "power-pages-site-models": power_pages_models,
    "pinned-inputs-to-lock-to-deployment": pinned_inputs_to_lock,
    "managed-environment-controls": managed_environment_controls,
    "harness-choice-and-upgrade": harness_choice,
    "cloud-flow-release-view": cloud_flow_release_view,
    "canvas-app-release-view": canvas_app_release_view,
    "feature-flag-rollout": feature_flag_rollout,
    "frontend-build-map": frontend_build_map,
    "migration-rehearsal-cutover-reconciliation": migration_rehearsal_reconciliation,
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
