# Enterprise ALM for Power Platform

**Using ALM4Dataverse** — a practical, opinionated enterprise application lifecycle
management reference for **Power Platform**, **Dynamics 365** and Copilot apps built on
**Microsoft Dataverse**.

Read the guide at
**[alm4dataverse.github.io/enterprise-alm-for-power-platform](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/)**.

It has about 40 short pages:

- **The release that went wrong**: a deployment that passes every check and still stops the
  business. The other chapters come back to it.
- **Decide**: principles, environments, solutions and layers, branching, source control,
  platform, approach, building your own pipelines and sharing across repositories.
- **Build and prove**: builds, supply chain, testing, code checks, configuration data and
  data migration.
- **Release and recover**: settings and connections, identities, approvals, feature flags,
  recovery and operations.
- **Component notes**: what canvas apps, flows, plug-ins, Code Apps, connectors, dataflows,
  Power Pages, Copilot Studio agents, Copilot Managed Runtime, Fabric, Azure and SharePoint
  each change about a release.
- **Working with AI agents**: limiting the tools and helping the team.
- An anti-pattern table and a glossary.

ALM4Dataverse is the route this guide recommends, and its author wrote both. Chapters teach the
decision first, then link to the matching task in ALM4Dataverse's own documentation.

Power Platform Pipelines is enough for one solution in one tenant with managed targets. The
guide is for releases that have outgrown it. Read the
[comparison of approaches](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/stable/approach-comparison/)
for the detail.

## Repository layout

| Path | Purpose |
| --- | --- |
| `docs/` | Guide pages and generated diagram assets |
| `brand/` | Logo, favicon and social card sources and generated images |
| `tools/alm-guide-diagrams/` | D2 sources, sequence and lifecycle SVG generators, icons and regeneration instructions |
| `scripts/check-docs.py` | Local documentation link, anchor, description, length and page contract checks |

## Diagrams and icons

All diagrams are generated as SVG into `docs/assets/diagrams/` and follow the same
Modern Technical Press visual identity and Systems Blueprint diagram language: a light
canvas, deep navy and teal stage shapes with amber gate accents, thin connectors, mono
labels and serif titles. Flow diagrams live as D2 sources, sequence diagrams are built by
`generate_sequences.py`, the lifecycle overview is built by `generate_svg.py`, the Git
branch strategy diagrams are built by `generate_branch_diagrams.py`, and the concept diagrams are built by
`generate_pro_code_diagrams.py` and `generate_topic_diagrams.py`.

See [tools/alm-guide-diagrams/README.md](tools/alm-guide-diagrams/README.md) for the
regeneration workflow.

## Checks

```powershell
python scripts/check-docs.py
git diff --check
```

For a paired release, run `python scripts/check-docs.py --product-root ../ALM4Dataverse`
with the path to the corresponding product checkout. This checks cross-project pages
and anchors, including two-way links for branching, connections, testing, approval
and external coding agents. Use the companion branch while preparing both PRs and
the release tag when publishing. Check the generated site for redirects and layout.

The documentation site build also runs from
[ALM4Dataverse/alm4dataverse.github.io](https://github.com/ALM4Dataverse/alm4dataverse.github.io).
It publishes only the latest stable tag and `main`: `/stable/` is the default entry point,
`/latest/` remains reachable by URL, older tags are not built and the version switcher is
hidden for this project. Old `/power-platform-alm/` URLs, retired page URLs and old ebook
filenames redirect to the new project path.

## Contributing and style

Read [AGENTS.md](AGENTS.md) before editing. The guide is written in the author's British
English voice: direct, practical, opinionated and clear about ALM4Dataverse as the primary
route, with contractions allowed and reasons explained in practice. Keep it short: one
subject has one home, and at most three references a page. Follow [the cross-repository review procedure](AGENTS.md#keeping-the-guide-and-the-product-in-step)
when changing product guidance. Check the behaviour against a released tag and follow
the links in both directions. The [worked release](docs/release-story.md)
connects the decision, evidence, failure and recovery across chapters.

## License

MIT. See [LICENSE](LICENSE).
