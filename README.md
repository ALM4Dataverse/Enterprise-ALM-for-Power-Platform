# Enterprise ALM for Power Platform

**Using ALM4Dataverse** — a practical, opinionated enterprise application lifecycle
management reference for **Power Platform**, **Dynamics 365** and Copilot apps built on
**Microsoft Dataverse**.

Read the book at
**[alm4dataverse.github.io/enterprise-alm-for-power-platform](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/)**.

The book follows the whole lifecycle: principles, environments and solutions, source
control, delivery approaches, builds, deployment settings and identities, configuration
data and assets, testing, approvals and recovery, security and operations. Platform guides
cover canvas apps, cloud flows, Copilot Studio agents, Copilot Managed Runtime and
Dataverse for Teams. An adjacent technologies section covers Microsoft Fabric and Power BI
workspaces, Azure infrastructure and SharePoint templates, and a tools catalogue records
the Microsoft and community building blocks used across the three routes.

ALM4Dataverse is the primary enterprise implementation route this book uses and
recommends. Every chapter starts with the general explanation and trade-offs, then sets out
**Implementation with ALM4Dataverse** guidance linked to the shared
[ALM4Dataverse implementation setup](docs/implementation-setup.md) baseline. A
**Capability and extension comparison** follows for custom Azure DevOps pipelines and
custom GitHub Actions workflows, describing their native provider capabilities and what a
team would have to build or maintain to match ALM4Dataverse. Those alternatives are not
parallel implementation manuals. A dedicated chapter on
[scaling across repositories](docs/scaling-across-repositories.md) explains why keeping
each application repository thin and pinning one shared implementation scales better than
copying a large bespoke pipeline into every repository. [Choosing Azure DevOps or GitHub
for ALM4Dataverse](docs/choosing-azure-devops-or-github.md) covers provider fit, free
versus paid job, runner, approval and storage limits, and the tenant boundaries that
affect an enterprise setup.

Power Platform Pipelines and manual export/import don't fit enterprise ALM. Manual
export/import depends on a person, is non-repeatable, gives weak review, audit and evidence
and cannot enforce build identity, settings or approvals. Power Platform Pipelines is an
in-product, maker-led, single-solution deployment tool with managed-target and licensing
constraints, one development environment per solution, no multi-solution dependency builds,
no arbitrary data, assets or hooks, no custom build logic, limited repository review and no
cross-tenant delivery. It suits simple single-solution cases, not enterprise delivery. Read
the [comparison of approaches](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/stable/approach-comparison/)
for the detail. The book is an early public preview, and content, comparisons and examples
are still being reviewed.

## Repository layout

| Path | Purpose |
| --- | --- |
| `docs/` | Book pages and generated diagram assets |
| `brand/` | Logo, favicon and social card sources and generated images |
| `tools/alm-guide-diagrams/` | D2 sources, sequence and lifecycle SVG generators, icons and regeneration instructions |
| `scripts/check-docs.py` | Local documentation link, anchor, page-contract and asset checks |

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
hidden for this project. Old `/power-platform-alm/` URLs and old ebook filenames redirect
to the new project path.

## Contributing and style

Read [AGENTS.md](AGENTS.md) before editing. The book is written in the author's British
English voice: direct, practical, opinionated and clear about ALM4Dataverse as the primary
route, with contractions allowed and reasons explained in practice. Every chapter has
general techniques and trade-offs first, then **Implementation with ALM4Dataverse** and a
**Capability and extension comparison**. Summarise the voice, page-contract format,
page-size limits, glossary, anti-pattern, landing-page, diagram and ebook rules in
`AGENTS.md` before changing structure or adding pages.

## License

MIT. See [LICENSE](LICENSE).
