# Power Platform ALM Fieldbook (Preview)

A neutral, field-notebook guide to application lifecycle management for
**Power Apps** and **Dynamics 365** on **Microsoft Dataverse**.

Read the preview fieldbook at
**[alm4dataverse.github.io/power-platform-alm](https://alm4dataverse.github.io/power-platform-alm/)**.

The fieldbook covers principles, environments and solutions, source control, delivery
approaches, builds, deployment settings and identities, configuration data and assets,
testing, approvals and recovery, security and operations, and a reference map for teams
building their own Azure DevOps or GitHub pipelines.

This is a preview edition, written to be useful whatever tool a team chooses. Manual export and import,
built-in Git integration, Power Platform Pipelines, custom Azure DevOps and GitHub
pipelines, scripts and accelerators are described with their fit and limitations, and
ALM4Dataverse is included as one approach among several rather than the assumed answer.

## Repository layout

| Path | Purpose |
| --- | --- |
| `docs/` | Guide pages and generated diagram assets |
| `brand/` | Guide logo, favicon and social card |
| `tools/alm-guide-diagrams/` | D2 sources, sequence and lifecycle SVG generators, icons and regeneration instructions |
| `scripts/check-docs.py` | Local documentation link, anchor and asset checks |

## Diagrams and icons

All diagrams are generated as SVG into `docs/assets/diagrams/` and follow the same
field-notebook language: warm paper, navy ink, red margin rule, binder holes, highlighter
accents and line icons. Process flows live as D2 sources, sequence diagrams are built by
`generate_sequences.py`, and the lifecycle overview is built by `generate_svg.py`.

See [tools/alm-guide-diagrams/README.md](tools/alm-guide-diagrams/README.md) for the
regeneration workflow.

## Checks

```powershell
python scripts/check-docs.py
```

The documentation site build also runs from
[ALM4Dataverse/alm4dataverse.github.io](https://github.com/ALM4Dataverse/alm4dataverse.github.io).

## Contributing and style

Read [AGENTS.md](AGENTS.md) before editing. Keep the guide neutral, accurate, plain
language and useful to advanced readers building custom pipelines.

## License

MIT. See [LICENSE](LICENSE).
