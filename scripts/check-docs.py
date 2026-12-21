#!/usr/bin/env python3
"""Validate the Enterprise ALM for Power Platform guide Markdown source."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")

# Section landings and reference pages orient or catalogue rather than implement a
# lifecycle stage, so they do not carry the chapter implementation/own-pipelines contract.
NON_CHAPTER_PAGES = {
    "overview.md",
    "pro-code-shift.md",
    "foundations.md",
    "delivery-pipeline.md",
    "components-and-platforms.md",
    "adjacent-technologies.md",
    "operations.md",
    "reference.md",
    "anti-patterns.md",
    "tools-and-building-blocks.md",
    "glossary.md",
}

# Plain-language briefing pages for teams moving to pro-code with AI agents. They
# teach the team challenge and conclude with the same ALM4Dataverse and own-pipelines
# contract as chapters, while carrying their own visual and structure checks.
BRIEFING_LANDING = "docs/pro-code-shift.md"
BRIEFING_PAGES = {
    BRIEFING_LANDING,
    "docs/pro-code/why-pro-code-with-ai-agents.md",
    "docs/pro-code/source-of-truth.md",
    "docs/pro-code/skills-and-support.md",
    "docs/pro-code/review-and-quality.md",
    "docs/pro-code/identity-and-trust.md",
    "docs/pro-code/security-with-ai-agents.md",
    "docs/pro-code/release-and-team-model.md",
}


def slugify(value: str) -> str:
    value = re.sub(r"`([^`]+)`", r"\1", value)
    value = re.sub(r"<[^>]+>", "", value)
    value = value.strip().lower()
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"[-\s]+", "-", value)
    return value.strip("-")


def split_frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n?", text, re.DOTALL)
    if not match:
        return "", text
    return match.group(1), text[match.end() :]


def heading_slugs(text: str) -> set[str]:
    _, body = split_frontmatter(text)
    slugs: set[str] = set()
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            slugs.add(slugify(match.group(2)))
        for id_match in re.finditer(r'\bid="([^"]+)"', line):
            slugs.add(id_match.group(1))
    return slugs


def main() -> int:
    errors: list[str] = []
    pages = sorted(DOCS.rglob("*.md"))
    if not pages:
        print("No Markdown pages found.", file=sys.stderr)
        return 1
    cache: dict[Path, str] = {}

    def page_text(path: Path) -> str:
        if path not in cache:
            cache[path] = path.read_text(encoding="utf-8-sig")
        return cache[path]

    link_count = 0
    image_count = 0
    for page in pages:
        rel = page.relative_to(ROOT).as_posix()
        text = page_text(page)
        frontmatter, body = split_frontmatter(text)
        description = re.search(r"(?m)^description:\s*(.+?)\s*$", frontmatter)
        if not description:
            errors.append(f"{rel}: missing frontmatter description")
        else:
            value = description.group(1).strip().strip('"\'')
            if not 140 <= len(value) <= 160:
                errors.append(f"{rel}: description length {len(value)} (expected 140-160)")
        h1_count = 0
        in_fence = False
        for line in body.splitlines():
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence and re.match(r"^#\s+", line):
                h1_count += 1
        if h1_count != 1:
            errors.append(f"{rel}: expected one H1, found {h1_count}")
        if "TODO" in text or "PLACEHOLDER" in text:
            errors.append(f"{rel}: contains TODO or PLACEHOLDER")
        if "implementation-setup" in text or "#alm4dataverse-baseline" in text:
            errors.append(f"{rel}: contains removed setup baseline reference")
        if "fieldbook-footnote" in text:
            errors.append(f"{rel}: contains legacy fieldbook-footnote aside")
        if re.search(r'(?m)^===\s+"', text):
            errors.append(f"{rel}: contains legacy approach tab blocks")
        if "## Capability and extension comparison" in text:
            errors.append(f"{rel}: contains removed capability comparison section")
        if rel in BRIEFING_PAGES:
            briefing_words = len(body.split())
            if not 400 <= briefing_words <= 2400:
                errors.append(
                    f"{rel}: briefing page {briefing_words} words (expected 400-2400)"
                )
            if rel == BRIEFING_LANDING:
                if re.search(r"(?m)^\s*```", text):
                    errors.append(f"{rel}: briefing landing contains a code block")
            else:
                own_marker = "## Implementing this in your own Azure DevOps or GitHub pipelines"
                before_own = text.split(own_marker, 1)[0] if own_marker in text else text
                if re.search(r"(?m)^\s*```", before_own):
                    errors.append(
                        f"{rel}: briefing prose before own-pipelines section contains a code block"
                    )
            image_matches = len(re.findall(r"!\[", text))
            if rel == BRIEFING_LANDING:
                if image_matches < 1:
                    errors.append(f"{rel}: briefing landing needs a route diagram")
            else:
                if image_matches < 2:
                    errors.append(f"{rel}: briefing page needs at least two visuals")
                if "## The short version" not in text:
                    errors.append(f"{rel}: briefing page lacks The short version heading")
                if "## Questions for your team" not in text:
                    errors.append(f"{rel}: briefing page lacks Questions for your team heading")
        if rel not in {"docs/" + page for page in NON_CHAPTER_PAGES}:
            if "## Configuring in ALM4Dataverse" not in text:
                errors.append(f"{rel}: missing Configuring in ALM4Dataverse heading")
            if 'id="how-alm4dataverse-approaches-this"' not in text:
                errors.append(f"{rel}: missing how-alm4dataverse-approaches-this anchor")
            impl_start = text.find("## Configuring in ALM4Dataverse")
            impl_next = text.find("\n## ", impl_start + 1) if impl_start != -1 else -1
            impl_end = impl_next + 1 if impl_next != -1 else len(text)
            if impl_start != -1:
                impl_text = text[impl_start:impl_end]
                impl_lines = [
                    line
                    for line in impl_text.splitlines()
                    if "how-alm4dataverse-approaches-this" not in line
                    and not line.startswith("## Configuring")
                ]
                impl_words = len(" ".join(impl_lines).split())
                if impl_words > 150:
                    errors.append(
                        f"{rel}: implementation section {impl_words} words (expected <=150)"
                    )
                if any(line.lstrip().startswith("```") for line in impl_lines):
                    errors.append(f"{rel}: implementation section contains a code block")
                lowered = " ".join(impl_text.lower().split())
                if "guided setup" not in lowered:
                    errors.append(f"{rel}: implementation section lacks guided setup path")
                if "alm-config.psd1" not in lowered:
                    errors.append(f"{rel}: implementation section lacks alm-config.psd1 reference")
            own_heading = "## Implementing this in your own Azure DevOps or GitHub pipelines"
            if own_heading not in text:
                errors.append(f"{rel}: missing own-pipelines heading")
            else:
                own_start = text.index(own_heading)
                own_next = text.find("\n## ", own_start + 1)
                own_end = own_next + 1 if own_next != -1 else len(text)
                own_prose = []
                in_fence = False
                for line in text[own_start:own_end].splitlines():
                    if line.lstrip().startswith("```"):
                        in_fence = not in_fence
                        continue
                    if not in_fence and not line.startswith("## Implementing"):
                        own_prose.append(line)
                own_words = len(" ".join(own_prose).split())
                if own_words > 350:
                    errors.append(
                        f"{rel}: own-pipelines section {own_words} prose words (expected <=350)"
                    )
                own_lowered = " ".join(text[own_start:own_end].lower().split())
                if "azure devops" not in own_lowered or "github" not in own_lowered:
                    errors.append(f"{rel}: own-pipelines section lacks a provider")
        if "## References and implementation resources" not in text:
            errors.append(f"{rel}: missing References and implementation resources heading")
        if "## Related reading" not in text:
            errors.append(f"{rel}: missing Related reading heading")
        if re.search(r"(?m)^```", text):
            fence_count = sum(1 for line in text.splitlines() if re.match(r"^\s*```", line))
            if fence_count % 2:
                errors.append(f"{rel}: unbalanced code fences")
        for match in LINK_RE.finditer(text):
            is_image, _label, raw_target = match.groups()
            target = raw_target.strip().strip("<>")
            title_split = re.match(r"^(\S+)\s+['\"].*['\"]$", target)
            if title_split:
                target = title_split.group(1)
            if target.startswith(("http://", "https://", "mailto:", "data:", "tel:")):
                continue
            if target.startswith("#"):
                if target[1:] and target[1:] not in heading_slugs(body):
                    errors.append(f"{rel}: missing anchor {target}")
                continue
            if is_image:
                image_count += 1
            else:
                link_count += 1
            path_part, _, fragment = target.partition("#")
            if not path_part:
                continue
            decoded = unquote(path_part)
            resolved = (page.parent / decoded).resolve()
            if not resolved.exists():
                errors.append(f"{rel}: missing target {raw_target}")
                continue
            if is_image and resolved.suffix.lower() == ".svg" and resolved.stat().st_size < 500:
                errors.append(f"{rel}: suspiciously small SVG {raw_target}")
            if resolved.suffix == ".md" and fragment:
                if fragment not in heading_slugs(page_text(resolved)):
                    errors.append(f"{rel}: missing anchor {raw_target}")

    version_file = ROOT / "VERSION"
    if not version_file.is_file():
        errors.append("VERSION file missing")
    else:
        guide_version = version_file.read_text(encoding="utf-8").strip()
        if not guide_version:
            errors.append("VERSION is empty")
        else:
            expected_label = f"VERSION {guide_version}"
            for rel in ("brand/social-card.svg", "docs/assets/diagrams/alm-lifecycle.svg"):
                asset = ROOT / rel
                if not asset.is_file():
                    errors.append(f"{rel}: missing guide version asset")
                elif expected_label not in asset.read_text(encoding="utf-8"):
                    errors.append(f"{rel}: lacks {expected_label} label from VERSION")

    if errors:
        print("Documentation checks failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(pages)} pages, {link_count} local links, {image_count} images, all anchors and assets valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
