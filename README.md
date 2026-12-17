# Power Platform Enterprise ALM Bible

A neutral, practical guide to enterprise application lifecycle management for **Power Apps**
and **Dynamics 365** on **Microsoft Dataverse**.

Read the book at
**[alm4dataverse.github.io/power-platform-alm](https://alm4dataverse.github.io/power-platform-alm/)**.

The book covers principles, environments and solutions, source control, delivery
approaches, builds, deployment settings and identities, configuration data and assets,
testing, approvals and recovery, security and operations. Each chapter uses **Implementation by approach** tabs for **ALM4Dataverse**, a
**custom Azure DevOps pipeline** and a **custom GitHub Actions workflow**, giving the
tasks, actions, commands and controls needed to configure each route. The shared
[standard implementation setup](docs/implementation-setup.md) chapter holds the repeated
provider setup baselines for all three routes; chapter tabs link to it and add only
topic-specific notes and quirks. Platform-specific chapters cover Copilot Studio agents,
Copilot Managed Runtime, canvas apps, cloud flows and Dataverse for Teams.

Power Platform Pipelines and manual delivery remain part of the neutral context where
they affect a decision, but the book concentrates its implementation detail on the three
enterprise routes above. ALM4Dataverse is included as one approach among several rather
than the assumed answer.

## Repository layout

| Path | Purpose |
| --- | --- |
| `docs/` | Book pages and generated diagram assets |
| `brand/` | Logo, favicon and social card |
| `tools/alm-guide-diagrams/` | D2 sources, sequence and lifecycle SVG generators, icons and regeneration instructions |
| `scripts/check-docs.py` | Local documentation link, anchor, tab and asset checks |

## Diagrams and icons

All diagrams are generated as SVG into `docs/assets/diagrams/` and follow the same
field-notebook language: warm paper, navy ink, red margin rule, binder holes, highlighter
accents and line icons. Flow diagrams live as D2 sources, sequence diagrams are built by
`generate_sequences.py`, the lifecycle overview is built by `generate_svg.py`, and the
Git branch strategy diagrams are built by `generate_branch_diagrams.py`.

See [tools/alm-guide-diagrams/README.md](tools/alm-guide-diagrams/README.md) for the
regeneration workflow.

## Checks

```powershell
python scripts/check-docs.py
```

The documentation site build also runs from
[ALM4Dataverse/alm4dataverse.github.io](https://github.com/ALM4Dataverse/alm4dataverse.github.io).
It publishes only the latest stable tag and `main`: `/stable/` is the default entry point,
`/latest/` remains reachable by URL, older tags are not built and the version switcher is
hidden for this project.

## Contributing and style

Read [AGENTS.md](AGENTS.md) before editing. The book is written in the author's British
English voice: direct, practical, contractions allowed, explaining why things matter in
practice. Keep the book accurate and useful to advanced readers building enterprise
delivery pipelines. General techniques and tools lead each page; the three implementation
routes sit in the standard **Implementation by approach** tabs. Summarise the voice, tab
format, page-size limits, glossary, anti-pattern, landing-page, diagram and ebook rules in
`AGENTS.md` before changing structure or adding pages.

## License

MIT. See [LICENSE](LICENSE).
