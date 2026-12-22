# Enterprise ALM for Power Platform

**Using ALM4Dataverse** — a practical, opinionated enterprise application lifecycle
management reference for **Power Platform**, **Dynamics 365** and Copilot apps built on
**Microsoft Dataverse**.

Read the guide at
**[alm4dataverse.github.io/enterprise-alm-for-power-platform](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/)**.

The guide has seven sections, plus a single start-here overview:

- **The pro-code shift** - plain-language briefing pages for teams and their leads
  moving from low-code to pro-code work with AI agents: why it is different, source of
  truth, teams without a pro-code background, review and quality, identity and trust,
  security with AI agents, and release discipline and the team operating model.
- **Foundations** - the decisions to make before configuring tooling: principles and
  ownership, environments and topology, solutions and branching, source control and
  repository structure, reviews, choosing Azure DevOps or GitHub, why ALM4Dataverse and
  how alternatives compare, alternatives and migration, and scaling across repositories.
- **Delivery lifecycle** - the ALM4Dataverse stage-by-stage path from reproducible
  builds and composing delivery actions through release artefacts and pinning, target
  settings and identities, data and hooks, testing and code-level checks, approvals,
  release cadence and recovery.
- **Components and platforms** - playbooks for how each component or platform surface
  changes the release contract: solutions and solution layers, publishers and component
  inclusion, connectors, plug-ins, web resources, Code Apps, Power Pages, desktop flows,
  canvas apps, cloud flows, Copilot Studio agents, harnesses and environments, and
  Copilot Managed Runtime.
- **Adjacent technologies** - Microsoft Fabric and Power BI workspaces, Azure
  infrastructure and SharePoint templates managed alongside Dataverse solutions.
- **Operations and security** - AI-assisted delivery and agent trust boundaries, release
  supply-chain security, governance and day-to-day operations.
- **Reference** - the consolidated anti-patterns guide, the Microsoft and community tools
  catalogue, and the glossary.

ALM4Dataverse is the primary enterprise implementation route this guide uses and
recommends. Briefing pages explain the team challenge in plain language and link to the
technical chapters. Chapters start with the general explanation, best practice and
trade-offs, then set out a short **Configuring in ALM4Dataverse** section - what
ALM4Dataverse does during EXPORT, BUILD and DEPLOY, the guided-setup path, options to set
and the configuration underneath - linked to ALM4Dataverse's own documentation for
configuration detail. Each chapter then adds a brief **Implementing this in your own Azure
DevOps or GitHub pipelines** section for custom pipelines on either platform. Section
landings explain the intent and reading order of each part; reference pages are lookup
material.

Power Platform Pipelines and manual export/import don't fit enterprise ALM. Manual
export/import depends on a person, is non-repeatable, gives weak review, audit and evidence
and cannot enforce build identity, settings or approvals. Power Platform Pipelines is an
in-product, maker-led, single-solution deployment tool with managed-target and licensing
constraints, one development environment per solution, no multi-solution dependency builds,
no arbitrary data, assets or hooks, no custom build logic, limited repository review and no
cross-tenant delivery. It suits simple single-solution cases, not enterprise delivery. Read
the [comparison of approaches](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/stable/approach-comparison/)
for the detail.

## Repository layout

| Path | Purpose |
| --- | --- |
| `docs/` | Guide pages and generated diagram assets |
| `brand/` | Logo, favicon and social card sources and generated images |
| `tools/alm-guide-diagrams/` | D2 sources, sequence and lifecycle SVG generators, icons and regeneration instructions |
| `scripts/check-docs.py` | Local documentation link, anchor, description and page-type contract checks |

## Diagrams and icons

All diagrams are generated as SVG into `docs/assets/diagrams/` and follow the same
Modern Technical Press visual identity and Systems Blueprint diagram language: a light
canvas, deep navy and teal stage shapes with amber gate accents, thin connectors, mono
labels and serif titles. Flow diagrams live as D2 sources, sequence diagrams are built by
`generate_sequences.py`, the lifecycle overview is built by `generate_svg.py`, the Git
branch strategy diagrams are built by `generate_branch_diagrams.py`, and the concept and briefing infographics are built by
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
route, with contractions allowed and reasons explained in practice. Keep section landings
focused on orientation and link lists, briefing pages focused on plain-language team
challenges linked to technical detail and ending with short ALM4Dataverse and
own-pipelines sections, reference pages focused on lookup, and chapters on concepts plus
short configuration guidance. Follow [the cross-repository review procedure](AGENTS.md#keeping-the-guide-and-the-product-in-step)
when changing product guidance. Check the behaviour against a released tag and follow
the links in both directions. The [worked release](docs/delivery-pipeline.md#follow-build-184)
connects the decision, evidence, failure and recovery across chapters.

## License

MIT. See [LICENSE](LICENSE).
