#!/usr/bin/env python3
"""Generate the hand-composed Modern Technical Press sequence diagrams for the ALM guide."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from generate_icons import PATHS as ICON_PATHS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs/assets/diagrams"

PARTICIPANT_ICONS = {
    "dev": "users",
    "maker": "users",
    "rev": "eye",
    "rep": "folder",
    "repo": "folder",
    "ci": "pipeline",
    "build": "package",
    "checks": "validate",
    "store": "package",
    "deploy": "deploy",
    "gate": "approval",
    "appr": "approval",
    "test": "test",
    "uat": "users",
    "prod": "flag",
    "production": "flag",
    "target": "database",
    "dv": "database",
    "entra": "key",
    "log": "book",
    "record": "book",
    "pr": "validate",
    "sc": "validate",
    "val": "test",
    "agent": "agent",
    "assistant": "agent",
    "operator": "users",
    "host": "terminal",
    "maker": "users",
    "merge": "sliders",
    "portal": "gear",
    "layers": "layers",
}

INK = "#10233f"
PEN = "#0d7668"
PAPER = "#f7f9f8"
NOTE = "#ffffff"
MUTED = "#60707e"
TEXT_SOFT = "#2d3f56"
RED = "#c47a1a"
HILITE = "#0d7668"
HILITE_SOFT = "#e3f2ef"
HILITE_BORDER = "#b7d9d2"
HILITE_TEXT = "#085c51"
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


def text_width_estimate(text: str, size: float) -> float:
    return len(text) * size * 0.58


def icon_use(name: str, x: float, y: float, size: float, color: str) -> str:
    return (
        f'<g transform="translate({x:g} {y:g}) scale({size / 24:.4f})" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICON_PATHS[name]}</g>'
    )


def participant_lines(label: str, width: float, font_size: float) -> list[str]:
    max_chars = max(8, int((width - 30) / (font_size * 0.58)))
    return wrap(label, max_chars)


def participant_box(x: float, y: float, width: float, label: str, font_size: float, icon: str) -> str:
    lines = participant_lines(label, width, font_size)
    height = max(46, 22 + len(lines) * 14)
    parts = [
        f'<rect x="{x - width / 2 + 3:g}" y="{y + 3:g}" width="{width:g}" height="{height:g}" fill="{INK}" opacity="0.12"/>',
        f'<rect x="{x - width / 2:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{NOTE}" stroke="{INK}" stroke-width="2"/>',
    ]
    icon_size = 14.5 if width >= 124 else 13.5
    icon_x = x - width / 2 + 10
    icon_y = y + (height - icon_size) / 2
    parts.append(icon_use(icon, icon_x, icon_y, icon_size, INK))
    text_x = x + 10
    baseline = y + height / 2 - (len(lines) - 1) * 7 + 4
    for i, line in enumerate(lines):
        parts.append(
            f'<text x="{text_x:g}" y="{baseline + i * 14:g}" font-family="{BODY}" font-size="{font_size:g}" '
            f'font-weight="700" fill="{INK}" text-anchor="middle">{escape(line)}</text>'
        )
    return "\n".join(parts)


def render_sequence(spec: dict) -> str:
    title = spec["title"]
    subtitle = spec["subtitle"]
    participants = spec["participants"]
    items = spec["items"]
    groups = spec.get("groups", [])
    n = len(participants)
    spacing = 128 if n >= 7 else 142 if n >= 6 else 170 if n >= 4 else 220
    x0 = 156
    xs = [x0 + i * spacing for i in range(n)]
    card_w = min(154, spacing - 16)
    font_size = 12.5 if n <= 6 else 11.5
    width = max(820, int(xs[-1] + card_w / 2 + 62))

    card_top = 124
    # Participant boxes determine the lifeline start after any wrapped label height.
    max_card_lines = max(len(participant_lines(label, card_w, font_size)) for _, label in participants)
    card_h = max(46, 22 + max_card_lines * 14)
    lifeline_top = card_top + card_h + 10

    # Pre-compute text wrapping and row positions.
    y = lifeline_top + 42
    msg_positions: dict[int, tuple[float, int]] = {}
    laid_out: list[dict] = []
    msg_no = 0
    for item in items:
        kind = item[0]
        if kind == "msg":
            _, source, target, text, style = item
            msg_no += 1
            is_self = source == target
            si = next(i for i, (pid, _) in enumerate(participants) if pid == source)
            ti = next(i for i, (pid, _) in enumerate(participants) if pid == target)
            if is_self:
                lines = wrap(text, 40)
                row_y = y
                y += max(64, 34 + 15 * len(lines))
            else:
                dx = abs(xs[ti] - xs[si])
                max_chars = 30 if dx < 230 else 44
                lines = wrap(text, max_chars)
                row_y = y
                y += max(52, 36 + 15 * len(lines))
            msg_positions[msg_no] = (row_y, len(lines))
            laid_out.append({"kind": "msg", "no": msg_no, "source": source, "target": target,
                             "text": text, "style": style, "is_self": is_self,
                             "si": si, "ti": ti, "lines": lines, "y": row_y})
        elif kind == "note":
            _, start, end, text = item
            lines = wrap(text, 68 if n > 4 else 48)
            row_y = y
            height = 18 + 18 * len(lines)
            laid_out.append({"kind": "note", "start": start, "end": end, "text": text,
                             "lines": lines, "y": row_y, "height": height})
            y += height + 22
    footer_y = y + 38
    height = int(footer_y + 34)

    def cx(pid: str) -> float:
        return xs[next(i for i, (p, _) in enumerate(participants) if p == pid)]

    # Compute group boxes around referenced message ordinal ranges.
    group_boxes = []
    for group in groups:
        first_y, first_lines = msg_positions[group["start"]]
        last_y, last_lines = msg_positions[group["end"]]
        start_y = first_y - (40 + 14 * (first_lines - 1))
        end_y = last_y + (26 + 14 * (last_lines - 1))
        group_boxes.append((start_y, end_y, group["label"]))

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">']
    out.append(f'<title id="title">{escape(title)}</title>')
    out.append(f'<desc id="desc">{escape(subtitle)}</desc>')
    out.append(f'<defs>'
               f'<marker id="arrow-solid" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{INK}"/></marker>'
               f'<marker id="arrow-return" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4.5 L0 9 z" fill="{PEN}"/></marker>'
               f'</defs>')
    out.append(f'<rect width="{width}" height="{height}" fill="{PAPER}"/>')

    title_x = width / 2
    out.append(f'<text x="{title_x:g}" y="53" font-family="{SERIF}" font-size="30" font-weight="700" fill="{INK}" text-anchor="middle">{escape(title)}</text>')
    out.append(f'<line x1="{title_x - 34:g}" y1="64" x2="{title_x + 34:g}" y2="64" stroke="{HILITE}" stroke-width="3"/>')
    out.append(f'<text x="{title_x:g}" y="92" font-family="{BODY}" font-size="13.5" fill="{TEXT_SOFT}" text-anchor="middle">{escape(subtitle)}</text>')

    # Participant cards and lifelines.
    for (pid, label), x in zip(participants, xs):
        out.append(participant_box(x, card_top, card_w, label, font_size, PARTICIPANT_ICONS.get(pid, "compass")))
    for x in xs:
        out.append(f'<line x1="{x:g}" y1="{lifeline_top:g}" x2="{x:g}" y2="{footer_y:g}" stroke="#b8c7cd" stroke-width="1.5" stroke-dasharray="5 5"/>')

    # Optional group frames.
    for start_y, end_y, label in group_boxes:
        left = xs[0] - card_w / 2 - 12
        right = xs[-1] + card_w / 2 + 12
        out.append(f'<rect x="{left:g}" y="{start_y:g}" width="{right - left:g}" height="{end_y - start_y:g}" fill="none" stroke="{LANE_BORDER}" stroke-width="1.4" stroke-dasharray="6 5"/>')
        out.append(f'<rect x="{left + 12:g}" y="{start_y - 11:g}" width="{max(80, text_width_estimate(label, 10) + 16):g}" height="21" fill="{NOTE}" stroke="{LANE_BORDER}" stroke-width="1.1"/>')
        out.append(f'<text x="{left + 20:g}" y="{start_y + 4:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{INK}" letter-spacing="0.3">{escape(label)}</text>')

    # Messages and notes.
    for item in laid_out:
        if item["kind"] == "note":
            x1 = xs[item["start"]] - card_w / 2
            x2 = xs[item["end"]] + card_w / 2
            top = item["y"] - 14
            out.append(f'<rect x="{x1 + 4:g}" y="{top + 4:g}" width="{x2 - x1:g}" height="{item["height"]:g}" fill="{INK}" opacity="0.12"/>')
            out.append(f'<rect x="{x1:g}" y="{top:g}" width="{x2 - x1:g}" height="{item["height"]:g}" fill="{HILITE_SOFT}" stroke="{HILITE_BORDER}" stroke-width="1.6"/>')
            for i, line in enumerate(item["lines"]):
                out.append(f'<text x="{(x1 + x2) / 2:g}" y="{top + 22 + i * 18:g}" font-family="{BODY}" font-size="12.5" fill="{HILITE_TEXT}" text-anchor="middle">{escape(line)}</text>')
            continue

        y0 = item["y"]
        out.append(f'<text x="96" y="{y0 + 4:g}" font-family="{MONO}" font-size="10" font-weight="700" fill="{MUTED}" text-anchor="end">{item["no"]:02d}</text>')
        if item["is_self"]:
            x = xs[item["si"]]
            loop_w = 46
            loop_h = 22
            out.append(f'<path d="M {x:g} {y0:g} H {x + loop_w:g} V {y0 + loop_h:g} H {x + 2:g}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round" marker-end="url(#arrow-solid)"/>')
            for i, line in enumerate(item["lines"]):
                out.append(f'<text x="{x + loop_w + 10:g}" y="{y0 + 7 + i * 15:g}" font-family="{BODY}" font-size="12.5" fill="{INK}">{escape(line)}</text>')
            continue

        x1 = xs[item["si"]]
        x2 = xs[item["ti"]]
        direction = 1 if x2 > x1 else -1
        arrow_x1 = x1
        arrow_x2 = x2 - direction * 4
        return_msg = item["style"] == "return"
        stroke = PEN if return_msg else INK
        dash = ' stroke-dasharray="6 5"' if return_msg else ""
        marker = "arrow-return" if return_msg else "arrow-solid"
        out.append(f'<line x1="{arrow_x1:g}" y1="{y0:g}" x2="{arrow_x2:g}" y2="{y0:g}" stroke="{stroke}" stroke-width="1.8"{dash} marker-end="url(#{marker})"/>')
        mid = (x1 + x2) / 2
        lines = item["lines"]
        start_y = y0 - 10 - (len(lines) - 1) * 15
        for i, line in enumerate(lines):
            out.append(f'<text x="{mid:g}" y="{start_y + i * 15:g}" font-family="{BODY}" font-size="12.5" fill="{INK}" text-anchor="middle">{escape(line)}</text>')

    out.append("</svg>")
    return "\n".join(out) + "\n"


DIAGRAMS = [
    {
        "slug": "approval-sequence",
        "title": "Approval and promotion flow",
        "subtitle": "A tested build moves through one approval gate to production evidence",
        "participants": [
            ("dev", "Developer and reviewer"),
            ("repo", "Source repository"),
            ("ci", "Build and deployment pipeline"),
            ("gate", "Promotion gate"),
            ("test", "Test environment"),
            ("prod", "Production environment"),
            ("record", "Deployment record"),
        ],
        "items": [
            ("msg", "dev", "repo", "Merge reviewed change", "call"),
            ("msg", "repo", "ci", "Build and package once", "call"),
            ("msg", "ci", "ci", "Run checks and assign build identity", "call"),
            ("msg", "ci", "test", "Deploy exact build with test settings", "call"),
            ("msg", "test", "ci", "Return technical result", "return"),
            ("msg", "ci", "gate", "Request promotion to production", "call"),
            ("msg", "gate", "gate", "Review build, evidence, and risk", "call"),
            ("msg", "gate", "ci", "Release the named build", "return"),
            ("msg", "ci", "prod", "Deploy exact build with production settings", "call"),
            ("msg", "prod", "ci", "Return technical result", "return"),
            ("msg", "ci", "record", "Record outcome, identity, and pointers", "call"),
            ("msg", "gate", "record", "Record rejection or expiry", "return"),
        ],
        "groups": [{"start": 8, "end": 12, "label": "ALT · APPROVED / REJECTED OR EXPIRED"}],
    },
    {
        "slug": "build-sequence",
        "title": "Build and release flow",
        "subtitle": "One immutable artifact is published, selected, and deployed unchanged",
        "participants": [
            ("dev", "Developer or EXPORT"),
            ("build", "BUILD job"),
            ("checks", "Checker or validation"),
            ("store", "Artifact store"),
            ("deploy", "DEPLOY stage"),
            ("target", "Dataverse"),
        ],
        "items": [
            ("msg", "dev", "build", "Push, dispatch EXPORT, or start run", "call"),
            ("msg", "build", "build", "Pack solutions and assemble artifact", "call"),
            ("msg", "build", "checks", "Check packages or validate baseline and candidate", "call"),
            ("msg", "checks", "build", "Pass or fail the build", "return"),
            ("msg", "build", "store", "Publish artifact and source tag", "call"),
            ("msg", "deploy", "store", "Select the exact build identity", "call"),
            ("msg", "store", "deploy", "Download the package unchanged", "return"),
            ("msg", "deploy", "target", "Apply settings, import, run hooks", "call"),
            ("msg", "target", "deploy", "Deployment result and solution history", "return"),
        ],
        "groups": [{"start": 3, "end": 4, "label": "OPT · CHECKER OR VALIDATION ENABLED"}],
    },
    {
        "slug": "deployment-identity-sequence",
        "title": "Identity and deployment flow",
        "subtitle": "The pipeline obtains a short-lived token before changing Dataverse",
        "participants": [
            ("ci", "CI pipeline"),
            ("entra", "Entra ID"),
            ("dv", "Dataverse"),
        ],
        "items": [
            ("msg", "ci", "entra", "Request token with secret or federated assertion", "call"),
            ("note", 0, 1, "Subject must match repository, environment, or service connection"),
            ("msg", "entra", "ci", "Short-lived access token for Dataverse", "return"),
            ("msg", "ci", "dv", "Call WhoAmI and solution APIs", "call"),
            ("msg", "ci", "dv", "Apply settings, import, assign processes, activate", "call"),
            ("msg", "dv", "ci", "Result and evidence", "return"),
        ],
    },
    {
        "slug": "governance-sequence",
        "title": "Governed deployment flow",
        "subtitle": "Review, approval, scoped identity, and audit evidence around one release",
        "participants": [
            ("dev", "Developer"),
            ("rev", "Reviewer"),
            ("repo", "Protected repository"),
            ("ci", "Pipeline runner"),
            ("appr", "Environment approver"),
            ("entra", "Microsoft Entra ID"),
            ("dv", "Dataverse target"),
            ("log", "Audit and evidence"),
        ],
        "items": [
            ("msg", "dev", "repo", "Open pull request", "call"),
            ("msg", "repo", "rev", "Request code owner review", "call"),
            ("msg", "rev", "repo", "Approve and merge to protected branch", "call"),
            ("msg", "repo", "ci", "Start deployment job", "call"),
            ("msg", "ci", "appr", "Request approval for named build and target", "call"),
            ("msg", "appr", "ci", "Approve or reject", "return"),
            ("msg", "ci", "entra", "Request OIDC token for environment subject", "call"),
            ("msg", "entra", "ci", "Short-lived token for scoped identity", "return"),
            ("msg", "ci", "ci", "Resolve exact build and target settings", "call"),
            ("msg", "ci", "dv", "Import with least-privilege identity", "call"),
            ("msg", "dv", "ci", "Result or pending status", "return"),
            ("msg", "ci", "log", "Record build, approver, target, and outcome", "call"),
        ],
    },
    {
        "slug": "source-control-sequence",
        "title": "Source control and release flow",
        "subtitle": "Maker changes enter Git, pass review, and become the artifact that is deployed",
        "participants": [
            ("maker", "Maker or developer"),
            ("dev", "Development environment"),
            ("repo", "Git repository"),
            ("ci", "CI pipeline"),
            ("target", "Target environment"),
        ],
        "items": [
            ("msg", "maker", "dev", "Edit unmanaged solution", "call"),
            ("msg", "dev", "repo", "Export and unpack changes", "call"),
            ("msg", "repo", "repo", "Review pull request and run checks", "call"),
            ("msg", "repo", "ci", "Merge to protected branch", "call"),
            ("msg", "ci", "ci", "Build numbered artifact", "call"),
            ("msg", "ci", "target", "Deploy same artifact with target settings", "call"),
            ("msg", "target", "maker", "Status and deployment evidence", "return"),
        ],
    },
    {
        "slug": "testing-sequence",
        "title": "Validation and acceptance flow",
        "subtitle": "Evidence accumulates from pull request checks through production smoke tests",
        "participants": [
            ("dev", "Developer"),
            ("pr", "Pull request checks"),
            ("sc", "Solution checker"),
            ("val", "Validation environment"),
            ("test", "Test environment"),
            ("uat", "Business acceptance"),
            ("prod", "Production"),
        ],
        "items": [
            ("msg", "dev", "pr", "Commit changes", "call"),
            ("msg", "pr", "pr", "Build, lint, and run unit tests", "call"),
            ("msg", "pr", "sc", "Analyze packed solutions", "call"),
            ("msg", "sc", "pr", "Rule findings and threshold result", "return"),
            ("msg", "pr", "val", "Import or upgrade candidate into validation target", "call"),
            ("msg", "val", "pr", "Import, upgrade, and hook result", "return"),
            ("msg", "pr", "dev", "Reports and status", "return"),
            ("msg", "pr", "test", "Deploy the same validated artifact", "call"),
            ("msg", "test", "pr", "Integration, UI, security, and data results", "return"),
            ("msg", "pr", "uat", "Release candidate with evidence", "call"),
            ("msg", "uat", "pr", "Acceptance decision", "return"),
            ("msg", "pr", "prod", "Deploy approved artifact", "call"),
            ("msg", "prod", "pr", "Smoke and health checks", "return"),
        ],
    },
    {
        "slug": "source-conflict-sequence",
        "title": "When maker and agent edit the same component",
        "subtitle": "Resolve conflicting candidate truths in reviewed source, not in production",
        "participants": [
            ("maker", "Maker"),
            ("portal", "Development environment"),
            ("agent", "Coding agent"),
            ("repo", "Git repository"),
            ("ci", "CI pipeline"),
            ("target", "Release target"),
        ],
        "items": [
            ("msg", "maker", "portal", "Edit a flow or component in the portal", "call"),
            ("msg", "agent", "repo", "Open a pull request changing the same component", "call"),
            ("msg", "portal", "repo", "Next export differs from or overwrites the branch", "call"),
            ("msg", "repo", "agent", "The diff no longer matches the tested plan", "return"),
            ("note", 1, 3, "Stop parallel edits to the same component, detect drift, and reconcile into one reviewed source"),
            ("msg", "maker", "repo", "Resolve into one reviewed commit", "call"),
            ("msg", "repo", "ci", "Build once from the reconciled source", "call"),
            ("msg", "ci", "target", "Deploy the same artefact with target settings", "call"),
            ("msg", "target", "maker", "Result and release evidence", "return"),
        ],
    },
    {
        "slug": "agent-plan-approve-sequence",
        "title": "Assistant plan, operator approval and separate deployment",
        "subtitle": "The assistant proposes; a person approves; the pipeline deploys with its own identity",
        "participants": [
            ("operator", "Human operator"),
            ("assistant", "AI assistant"),
            ("host", "Local helper or MCP"),
            ("repo", "Git repository"),
            ("pipeline", "Deployment pipeline"),
            ("gate", "Approval gate"),
            ("target", "Dataverse target"),
        ],
        "items": [
            ("msg", "operator", "assistant", "Ask for a change with scoped context", "call"),
            ("msg", "assistant", "host", "Use bounded helper or MCP tools", "call"),
            ("msg", "host", "repo", "Read only the files the task needs", "call"),
            ("msg", "assistant", "operator", "Return a validated plan for review", "return"),
            ("msg", "operator", "operator", "Review plan; confirm high-risk steps and file edits", "call"),
            ("note", 1, 4, "No self-approval; secrets and operator-only confirmations stay manual"),
            ("msg", "operator", "assistant", "Approve the plan to prepare source changes", "call"),
            ("msg", "assistant", "repo", "Prepare a pull request or reviewed source edit", "call"),
            ("msg", "repo", "pipeline", "Later build from reviewed source", "call"),
            ("msg", "pipeline", "gate", "Request approval for the named build and target", "call"),
            ("msg", "gate", "pipeline", "Approve or reject", "return"),
            ("msg", "pipeline", "target", "Deploy the same artefact with target identity and settings", "call"),
            ("msg", "target", "operator", "Result and evidence", "return"),
        ],
    },
    {
        "slug": "unmanaged-layer-shadow-sequence",
        "title": "How an unmanaged layer hides a managed update",
        "subtitle": "A downstream edit keeps winning after the managed solution is upgraded",
        "participants": [
            ("maker", "Maker"),
            ("target", "Test or production environment"),
            ("repo", "Reviewed Git source"),
            ("pipeline", "Build and deployment pipeline"),
            ("layers", "Solution layers"),
        ],
        "items": [
            ("msg", "maker", "target", "Customise a managed form or view directly in the target", "call"),
            ("note", 1, 2, "Creates or updates the shared unmanaged layer above the managed layers"),
            ("msg", "repo", "pipeline", "Merge the next reviewed managed app build", "call"),
            ("msg", "pipeline", "target", "Import the managed upgrade, adding a layer below the unmanaged one", "call"),
            ("msg", "target", "pipeline", "Import succeeds; solution history looks clean", "return"),
            ("note", 1, 4, "Users still see the old unmanaged customisation; the managed change is hidden"),
            ("msg", "pipeline", "layers", "Compare source, active layer and observed behaviour", "call"),
            ("msg", "layers", "maker", "Drift is explained by an unmanaged layer above the managed solution", "return"),
            ("msg", "maker", "repo", "Reconcile the customisation into reviewed source", "call"),
            ("msg", "repo", "pipeline", "Build the reconciled change", "call"),
            ("msg", "pipeline", "target", "Deploy to a copy with the unmanaged layer removed; verify then promote", "call"),
        ],
    },
]


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in DIAGRAMS:
        output = OUTPUT_DIR / f"{spec['slug']}.svg"
        output.write_text(render_sequence(spec), encoding="utf-8", newline="\n")
        print(f"Wrote {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
