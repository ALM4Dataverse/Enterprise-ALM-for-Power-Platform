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
- ALM4Dataverse is one approach among several. Keep its subsection under
  `## How ALM4Dataverse approaches this` proportional and never rank it first by default.
- State limitations, licensing or plan requirements, preview status and deprecated
  tools explicitly. Do not invent capabilities or claim one model is universally best.
- Point to official Microsoft Learn, Azure DevOps, GitHub, Entra and repository
  references. Do not cite forum threads in user-facing docs; research evidence belongs
  in pull request descriptions.

## Page contract

- One H1 per page and a unique 140–160 character frontmatter `description`.
- Sentence-case H2/H3 headings, no skipped heading levels.
- A neutral comparison of approaches where relevant, including one consistent
  `## How ALM4Dataverse approaches this` section.
- End with `## References and custom-pipeline building blocks` and `## Related reading`.
- Internal page links are relative sibling paths such as `principles.md`. Links to
  ALM4Dataverse documentation use the published versioned site URL
  (`https://alm4dataverse.github.io/stable/.../`) rather than a source-repo path.
- Every diagram has informative alt text and a numbered caption.

## Diagrams

- Mermaid blocks are rendered by the docs site and are preferred for process, state and
  sequence diagrams.
- D2 sources live in `tools/alm-guide-diagrams/`; generated SVGs in
  `docs/assets/diagrams/` are committed. Do not edit generated SVGs directly.
- All diagrams share the guide's visual identity: graph-paper canvas, sharp navy-line
  cards, red margin rule and binder holes, yellow highlighter accents, line icons and
  centered titles.
- Regenerate after changing D2 sources or icons:

```powershell
cd tools/alm-guide-diagrams
python generate_icons.py
python generate.py
python generate_svg.py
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
