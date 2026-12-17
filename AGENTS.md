# Repository guidance

This repository is the source for the **Power Platform ALM Fieldbook (Preview)**, a separate
documentation section published at
[alm4dataverse.github.io/power-platform-alm](https://alm4dataverse.github.io/power-platform-alm/).
The docs-site shell, navigation and landing-page styling live in
`ALM4Dataverse/alm4dataverse.github.io`.

## Audience and voice

- Write like a respected technical book, not marketing copy or a list of notes.
- Assume a technical reader who knows Dataverse concepts but explain acronyms and
  product-specific terms on first use.
- Keep prose clear and direct. Avoid hype, fear-driven warnings and filler.
- Give each chapter a strong through-line: why it matters, how to decide, how the
  approaches differ, what can go wrong and where to read the official detail.

## Neutrality

- Treat Microsoft platform features, Power Platform Pipelines, custom Azure DevOps and
  GitHub pipelines, scripts and accelerators with equal seriousness.
- ALM4Dataverse is one approach among several. Keep the ALM4Dataverse footnote
  under the general explanation proportional and never rank it first by default.
- State limitations, licensing or plan requirements, preview status and deprecated
  tools explicitly. Do not invent capabilities or claim one model is universally best.
- Point to official Microsoft Learn, Azure DevOps, GitHub, Entra and repository
  references. Do not cite forum threads in user-facing docs; research evidence belongs
  in pull request descriptions.

## Page contract

- One H1 per page and a unique 140–160 character frontmatter `description`.
- Sentence-case H2/H3 headings, no skipped heading levels.
- A neutral comparison of approaches where relevant. Explain the general techniques and
  tools as the main content, then place one consistent ALM4Dataverse footnote under that
  explanation using `<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">`
  with `<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>`.
- End with `## References and custom-pipeline building blocks` and `## Related reading`.
- Internal page links are relative sibling paths such as `principles.md`. Links to
  ALM4Dataverse documentation use the published versioned site URL
  (`https://alm4dataverse.github.io/stable/.../`) rather than a source-repo path.
- Every diagram has informative alt text and a numbered caption.

## Diagrams

- Do not add inline Mermaid blocks. Every diagram is a committed SVG generated from
  sources in `tools/alm-guide-diagrams/`: use D2 for process, flow and state diagrams and
  `generate_sequences.py` for sequence flows.
- Generated SVGs live in `docs/assets/diagrams/`. Do not edit generated SVGs directly.
- All diagrams share the guide's visual identity: warm paper canvas, sharp navy-line
  cards, red margin rule and binder holes, yellow highlighter accents, line icons and
  centered titles. Diagram backgrounds do not use the landing page's grid pattern.
- Regenerate after changing diagram sources or icons:

```powershell
cd tools/alm-guide-diagrams
python generate_icons.py
python generate.py
python generate_svg.py
python generate_sequences.py
```

- D2 v0.11.0 or newer is required. Set `D2_BIN` to its executable or put `d2` on PATH.
- Keep diagram text within the shapes. Check previews for clipped text, overlapping
  icons or labels and unreadable card sizes before committing.

## Checks

Run before proposing a change:

```powershell
python scripts/check-docs.py
git diff --check
```

The docs-site repository also builds this source on its validation and publish
workflows. When a change needs navigation or landing-page updates, update
`ALM4Dataverse/alm4dataverse.github.io` alongside this repository.

Never put credentials, tokens or real tenant, environment or user identifiers in source,
docs, diagrams or examples.
