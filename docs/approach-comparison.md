---
description: "Compare Power Platform enterprise ALM routes: why ALM4Dataverse is the primary recommendation, and custom Azure DevOps or GitHub alternatives."
---

# Why ALM4Dataverse, and how alternatives compare

Enterprise ALM for Microsoft Power Platform has a clear direction. The primary route this guide uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions. It supplies a complete shared implementation of the enterprise delivery discipline: reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep and PnP content, guided setup and the `alm4d` CLI, **PREVIEW** comparison and retained evidence. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but aren't complete Power Platform ALM implementations; this guide covers them only for their capability and what you'd have to extend to match. Power Platform Pipelines and manual export and import do not fit enterprise ALM; [why they do not fit enterprise delivery](#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) sets out the boundaries. They remain legitimate for simple cases, such as a prototype or a managed single-solution release, so they appear here as context alongside built-in Dataverse Git integration.

There's no universally best approach, and ALM4Dataverse isn't right for every team. Fit depends on who owns the release process, how many solutions and developers are involved, what must move with the solution, which environments and licences exist, how much pipeline engineering you can sustain, and what evidence regulators or auditors expect. This page explains the enterprise boundaries, compares the routes and is honest about what ALM4Dataverse leaves to your team. For coexistence, a checklist for custom routes and migration paths, see [alternatives, coexistence and migration](choosing-an-approach.md). The implementation chapters, introduced in [Power Platform ALM delivery pipeline](delivery-pipeline.md), implement ALM4Dataverse in depth.

## Why Power Platform Pipelines and manual export do not fit enterprise ALM

Enterprise ALM requires traceable source, repeatable builds, environment-specific settings discipline, separation of duties, reviewable evidence and recovery a team can rely on. By that standard, Power Platform Pipelines and manual export and import do not qualify as enterprise delivery routes.

**Manual export and import** depends on a person remembering what to export, which hand-offs to make, which target settings to apply and who reviewed the change. It's hard to make repeatable across a team. Review, audit and evidence are weak because there's no enforced build identity tied to a reviewed commit, no immutable package, no disciplined target-specific settings step and no enforced approval gate. Desktop zips and manual hand-offs are easy to overwrite and hard to verify, leaving little reliable history.

**Power Platform Pipelines** is an in-product, maker-led deployment tool built around a single solution and managed target environments. It allows one development environment per solution and deploys one solution at a time. It has no multi-solution dependency build, no custom build logic and no way to package arbitrary data, assets or hooks as part of the release. Repository review is shallow compared with a provider pipeline around Git, and it can't deploy across tenants. Its extensions, approvals and host limits serve simpler scenarios, but they don't close those gaps.

That doesn't make them wrong for every situation. Manual export and import can be enough for a prototype or rare one-off move, and Power Platform Pipelines suits simple maker-led, single-solution releases into managed environments. They're comparison context in this guide, not enterprise routes, and the guide doesn't document them in implementation detail.

## How the approaches relate

One primary enterprise implementation is covered in depth, two custom provider alternatives are compared on capability and extension, and three other models matter when choosing:

1. **ALM4Dataverse** — the primary enterprise route, implemented in depth.
2. **Custom Azure DevOps pipelines or GitHub Actions workflows** — built with PAC CLI, Power Platform Build Tools, Microsoft's Power Platform Actions, PowerShell or Dataverse APIs and maintained by your organisation; strong provider primitives, but your team builds and owns the ALM layer.
3. **Manual export and import** through Power Apps or the admin centre, sometimes with Configuration Migration Tool or Package Deployer; comparison context only.
4. **Built-in Dataverse Git integration** — in-product source control for unmanaged solutions; a source layer normally paired with Power Platform Pipelines or a custom pipeline.
5. **Power Platform Pipelines** — Microsoft's in-product solution deployment orchestration through the platform host or a custom host, with extensions and delegated deployments; comparison context only.
6. **Other accelerators and custom automation** — scripts, partner products and retired tools. Microsoft deprecated the ALM Accelerator for Power Platform; no new features are added and issues are no longer reviewed, so it isn't a new-project option.

![Landscape of Power Platform ALM approaches showing manual export and import, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, and ALM4Dataverse with fit and watch points alongside other models](assets/diagrams/approach-landscape.svg)

*Figure 1. The range of common starting points grouped by fit and watch points alongside scripts, partner accelerators and retired tools; it is a comparison map, not a ranking.*

These starting points aren't mutually exclusive. Dataverse Git integration can supply source to Power Platform Pipelines or a custom pipeline; pipelines can call Azure DevOps or GitHub through extensions, and custom pipelines can call pipelines through PAC CLI. ALM4Dataverse runs inside Azure DevOps or GitHub rather than replacing it. The key question is which layer owns each responsibility, and where overlapping layers lack a clear owner.

For the custom provider routes, the provider supplies orchestration primitives and Microsoft supplies tasks, actions and CLI commands for individual operations. Neither supplies the Power Platform ALM layer that ties them into a consistent process. At one repository the effort is manageable; across dozens, each bespoke pipeline becomes another large codebase to maintain, controls and evidence drift, upgrades repeat and scarce expertise is duplicated. ALM4Dataverse keeps each application repository thin—configuration, solutions, assets, data, hooks and generated callers pinned to a shared repository and `ref`—so one shared implementation is upgraded deliberately while platform owners maintain the framework and application teams own their repositories and values. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split. Provider choice is separate: ALM4Dataverse runs the same core automation on Azure DevOps and GitHub, and [choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares runner, approval and storage limits.

## How the approaches compare

The first table compares delivery capabilities; the second compares operating characteristics. The ALM4Dataverse row is the primary route implemented in depth; the custom pipeline row is an alternative compared on capability and what you'd have to build to match; manual delivery, Dataverse Git integration and Power Platform Pipelines are comparison context. Cells summarise typical behaviour, with requirements and exceptions covered below.

| Approach | Role in this guide | Source control and review | Build and release control | Multi-solution and data, assets, hooks | Approvals |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Primary enterprise route; implemented in depth | Unpacked XML, config, data, assets, hooks; provider PRs | Numbered immutable packages, managed or unmanaged, optional checker, deployment validation and tags | Multiple solutions in dependency order per branch; branch-based development environments; configuration data, assets, hooks, Fabric, Azure infrastructure, SharePoint PnP and Power Pages | Azure DevOps approvals and exclusive locks; GitHub reviewers per plan or gate tags |
| Custom Azure DevOps or GitHub pipelines | Alternative; native capability and extension work | Any Git layout; PRs, branch policies or rulesets and checks | Team-built pack, validation, numbering, storage and promotion using Power Platform tasks, actions or `pac` | Any grouping and parallel development; you build dependency ordering, branch mapping, packaging, manifests and ordering | Provider environments and checks; plan limits apply; you design gate semantics and evidence |
| Manual export and import | Comparison context | Ad hoc files or zips; manual review | Maker export; no standard build | Manual coordination; overwrites likely; out-of-band tools only; no artefact | Environment permissions only |
| Built-in Dataverse Git integration | Comparison context | Unmanaged YAML in Git; in-product commit and pull; provider PRs | None; supplies source to Power Platform Pipelines or a custom pipeline | Multiple development environments per repo and branch; one branch per binding; source only, no data or hooks | PR review; deployment approval through Pipelines or a custom pipeline |
| Power Platform Pipelines | Comparison context | Host exports and history, not Git; optional Git integration | Platform export on request; same artefact through sequential stages | One solution per deployment; shared or delegated stages; one development environment per solution; solutions, connections and variables only, no table data or packaged hooks | Cloud-flow extensions, delegated identities, admin hub |

| Approach | Setup effort and maker experience | Prerequisites and licensing | Cross-tenant and region | Support and operating cost | Observability, recovery and exit |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Moderate setup; configuration-driven callers and `alm4d` CLI; pipeline-triggered maker path | Azure DevOps or GitHub, Entra identity, Dataverse access; no managed targets | Not a standard cross-tenant path; Azure DevOps expects one Entra tenant; only public cloud tested | Open-source shared code run by team; provider costs; shared-version upgrades, identities and hooks owned | Logs, immutable artefacts, tags, deployment pointers, optional preview; backups yours; exit with Git source, zips and hooks |
| Custom Azure DevOps or GitHub pipelines | High build and maintenance; developer-oriented; you own configuration and design | Provider plan, runners, storage, identities; no managed targets | Possible with per-tenant design, not turnkey | Internal engineering plus provider usage; repeated upgrades and fixes per repository | Whatever the team builds; you add drift comparison and evidence; Git and zips portable, pipeline code owned |
| Manual export and import | Low setup; familiar maker screens | Dataverse licences, environment access; no managed targets | Human-driven; governed per move | Low tooling cost, high human risk | Minimal history; backups and manual records; trivial to stop |
| Built-in Dataverse Git integration | Moderate setup; in-product maker source control | Azure DevOps or GitHub; managed environments listed in current FAQ | No cross-tenant; Azure DevOps cross-geo consent | Microsoft feature; provider and managed licences | Commit and pull history; source recovery only; YAML portable, deployment separate |
| Power Platform Pipelines | Low-to-moderate setup; strongest maker deployment | Targets managed; premium licences; host and developer rules | No cross-tenant; cross-region via host opt-in | Microsoft product; custom host uses capacity | Run history, host backups, retry, optional redeploy; not rollback; host exports and history |

**Maker experience** differs from governance: manual import is familiar but weakly reviewed; custom pipelines control delivery but leave the ALM layer in code the team owns. ALM4Dataverse supplies the shared implementation of packaging, ordering, settings, data, assets, hooks and evidence, though identities, branch policies, tests, backups, hooks, retention and upgrades remain the team's responsibility. **Observability** differs from recovery: history shows attempts, but upgrades, deleted components and data changes may not reverse cleanly; backups and tested recovery remain essential. Third-party accelerators vary widely; evaluate them on the same dimensions, and don't adopt the deprecated ALM Accelerator for Power Platform for a new project.

## Where each route fits

**ALM4Dataverse** fits teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks, adjacent technologies and provider approvals without managed targets. Its opinionated contract expects shared-code upgrades, PowerShell and hook ownership, its documented XML layout, one Entra tenant for Azure DevOps setup and public-cloud testing; it's a poor fit for maker-only button deployment, where governance forbids a framework, or where you need a control it doesn't provide.

**Custom Azure DevOps or GitHub pipelines** fit teams with CI/CD skills and needs beyond ALM4Dataverse: unusual controls, integrations, multiple solutions, data, infrastructure, tests or compliance gates. They give maximum provider flexibility, but you build and maintain the ALM layer and are a poor fit without platform engineering capacity.

**Built-in Dataverse Git integration** fits fusion teams wanting in-product source control with managed environments, but it's source only, with one branch per binding and no cross-tenant or XML support. **Power Platform Pipelines** fits maker-led deployment of one solution at a time into managed environments, but has no table data, custom build, packaged hooks or cross-tenant delivery. **Manual export and import** suits prototypes and infrequent, low-change releases at the cost of weak review and drift. Multi-solution builds, data, assets or hooks need ALM4Dataverse or a custom provider implementation built for them.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. ALM4Dataverse is the reference implementation the comparisons measure against: the application repository plus shared `repository` and `ref` pin, `alm-config.psd1`, and generated EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup callers. Its shared code owns setup and callers, numbered build-once packages, dependency ordering, target settings, connection and environment value handling, configuration data, assets and hooks, Fabric and Power BI workspaces, Bicep and Terraform modules, SharePoint PnP templates, Solution Checker and optional deployment validation, **PREVIEW** comparison and evidence; guided setup writes configuration and `alm4d` commands edit, validate and operate it. Managed environments aren't required for target deployment; approvals use Azure DevOps environment controls or GitHub environment reviewers where the plan supports them, with manual gate tags as a record of stage order rather than independent approval where they don't.

Each application repository stays thin and pins its generated callers to the shared implementation, so platform owners can review and upgrade one shared repository deliberately while application teams own their configuration, values, assets and hooks. ALM4Dataverse isn't a managed service or the right fit for every team. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) explains where Power Platform Pipelines may fit better and where route alternatives apply, and the [README comparison](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-compares) summarises feature coverage. Your team owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/). Environment Analysis is **PREVIEW** and may be incomplete or incorrect. [Source control and repository structure](repository-structure.md) covers source layouts, [building and validating a release](build-process.md) covers packaging and [tools and building blocks](tools-and-building-blocks.md) catalogues the underlying tasks, actions, CLIs and community tools.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes are compared only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide, and what you'd extend or build to match the ALM4Dataverse baseline. They remain valid when you need a control ALM4Dataverse doesn't provide, but shift implementation and maintenance onto your team.

### Custom Azure DevOps pipeline

| Native provider and Microsoft capability | What you'd have to extend or build to match ALM4Dataverse |
| --- | --- |
| Azure Repos and branch policies; YAML pipelines and templates; environments with approvals, checks and exclusive locks; variable groups and Key Vault-backed groups; service connections; pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. | Branch-to-environment mapping, generated caller pipelines and configuration validation; build-once numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered configuration data, Fabric and Power BI workspaces, Azure infrastructure, SharePoint templates and hooks with retry safety; drift comparison and evidence reporting; a setup and upgrade process for shared templates, callers and pinned tools. |

Copied across many repositories, those templates become another large codebase to upgrade and secure; provider plan limits, tenant boundaries and ownership of scripts, connections and credentials also stay with your team.

### Custom GitHub Actions workflow

| Native provider and Microsoft capability | What you'd have to extend or build to match ALM4Dataverse |
| --- | --- |
| Workflows, reusable workflows and composite actions; rulesets and CODEOWNERS; environments with protection rules and reviewers where the plan supports them; environment-scoped variables and secrets; OpenID Connect federation; artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. | Reusable workflow and action design; branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered configuration data, Fabric and Power BI workspaces, Azure infrastructure, SharePoint templates and hooks; evidence retention, drift comparison and plan-aware approval gates; a setup and upgrade process for your workflows and pinned actions. |

A custom workflow is an engineering product your team owns, consistent across repositories only if you keep it that way; confirm plan limits, tenant boundaries and ownership of each workflow, secret and credential before promising an approval gate.

## References and implementation resources

**Built-in Dataverse Git integration and source formats**

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, provider and tenant limits, and file size behaviour.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) and [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) — YAML versus XML layouts and team workflows.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) — `.pa.yaml` representation and limitations.

**Power Platform Pipelines and environment governance (comparison context)**

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, scope, hosting, and frequently asked questions.
- [Set up pipelines](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) — platform host versus custom host and personal pipelines.
- [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — three-environment limit, prerequisites, and limitations.
- [Configure pipelines using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — environment roles, up to seven stages, sharing, and security roles.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extensions, events, actions, and approval logic.
- [Import solutions from a pipelines host](https://learn.microsoft.com/en-us/power-platform/alm/import-from-pipelines-host) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) — recovery from host-side backups.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) — cross-region opt-in and data-sharing implications.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — managed-environment capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — premium use rights and licensing requirements.

**Custom Azure DevOps and GitHub pipeline building blocks**

- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [Build tool tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — task categories, service connections, and inputs.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [Power Platform actions marketplace](https://github.com/marketplace/actions/powerplatform-actions) — action capabilities and authentication options.
- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [`pac solution` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scriptable export, unpack, pack, import, settings, and checker commands.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings file format and import parameters.
- [Package Deployer tool](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool) and [Move configuration data with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — out-of-band packaging and data movement alternatives.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider differences, free versus paid runner, approval and storage limits, and their effect on ALM4Dataverse setup.

**Tools and adjacent technologies**

- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, that support ALM4Dataverse and custom routes.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) — Fabric and Power BI, Azure infrastructure and SharePoint templates managed alongside Dataverse solutions.

## Related reading

- [Alternatives, coexistence and migration](choosing-an-approach.md) — platform boundaries, hybrid patterns, a checklist for custom routes and exit paths.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — runner, approval, storage and plan-cost differences between the two providers.
- [Power Platform ALM principles and assessment](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Source control and repository structure](repository-structure.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Building and validating a Power Platform release](build-process.md) — build-once, artefact identity, validation, and retention.
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md) — target configuration and authentication design.
- [Promoting one build through ordered environments](approvals-and-promotion.md) — gates, separation of duties, partial failures, and honest recovery.
