---
description: "Compare Power Platform enterprise ALM routes: why ALM4Dataverse is the primary recommendation, and custom Azure DevOps or GitHub alternatives."
---

# Why ALM4Dataverse, and how alternatives compare

Enterprise ALM for Microsoft Power Platform has a clear direction: the primary route this guide uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions.

It supplies a shared implementation of the delivery discipline: reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep and PnP content, guided setup, the `alm4d` CLI, **PREVIEW** comparison and retained evidence.

Custom Azure DevOps pipelines and custom GitHub Actions workflows are a real alternative. They give you strong platform primitives, but they are not complete Power Platform ALM implementations: you build and own the layer that ties them together.

Where each route fits, and what the custom route costs, is set out below.

Power Platform Pipelines and manual export and import do not fit enterprise ALM. They remain legitimate for simple cases, so they appear here as context, alongside built-in Dataverse Git integration.

There is no universally best approach, and ALM4Dataverse is not right for every team. Fit depends on who owns the release process, how many solutions and developers are involved, what must move with the solution, which environments and licences exist, how much pipeline engineering you can sustain, and what evidence regulators or auditors expect. For coexistence, a checklist for custom routes and migration paths, see [alternatives, coexistence and migration](choosing-an-approach.md).

## Why Power Platform Pipelines and manual export do not fit enterprise ALM

Enterprise ALM requires traceable source, repeatable builds, disciplined target settings, separation of duties, reviewable evidence, and recovery a team can rely on. By that standard, neither of these qualifies as an enterprise delivery route.

**Manual export and import** depends on a person remembering what to export, which hand-offs to make, which target settings to apply and who reviewed the change. It is hard to make repeatable across a team.

Review, audit and evidence are weak: there is no enforced build identity tied to a reviewed commit, no immutable package, no disciplined settings step and no enforced approval gate. Desktop zips are easy to overwrite and hard to verify, so little reliable history survives.

**Power Platform Pipelines** is an in-product, maker-led deployment tool built around a single solution and managed target environments. It allows one development environment per solution and deploys one solution at a time.

It has no multi-solution dependency build, no custom build logic, and no way to package arbitrary data, assets or hooks as part of the release. Repository review is shallow compared with an Azure DevOps or GitHub pipeline around Git, and it cannot deploy across tenants.

Neither is wrong for every situation. Manual export can be enough for a prototype or a rare one-off move. Pipelines suits simple maker-led, single-solution releases into managed environments. They are context in this guide, not enterprise routes, and the guide does not document them in implementation detail.

## How the approaches relate

One primary enterprise implementation is covered in depth. Two custom pipeline alternatives are described with their real costs. Three other models matter when choosing:

1. **ALM4Dataverse** — the primary enterprise route, implemented in depth.
2. **Custom Azure DevOps pipelines or GitHub Actions workflows** — built with PAC CLI, Power Platform Build Tools, Microsoft's Power Platform Actions, PowerShell or Dataverse APIs. Strong platform primitives, but your team builds and owns the ALM layer.
3. **Manual export and import** — through Power Apps or the admin centre, sometimes with Configuration Migration Tool or Package Deployer. Context only.
4. **Built-in Dataverse Git integration** — in-product source control for unmanaged solutions. A source layer, normally paired with Power Platform Pipelines or a custom pipeline.
5. **Power Platform Pipelines** — Microsoft's in-product solution deployment orchestration. Context only.
6. **Other accelerators and custom automation** — scripts, partner products and retired tools. Microsoft deprecated the ALM Accelerator for Power Platform; it is not a new-project option.

![Landscape of Power Platform ALM approaches showing manual export and import, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, and ALM4Dataverse with fit and watch points alongside other models](assets/diagrams/approach-landscape.svg)

*Figure 1. The range of common starting points grouped by fit and watch points alongside scripts, partner accelerators and retired tools; it is a comparison map, not a ranking.*

These starting points are not mutually exclusive. Dataverse Git integration can supply source to Power Platform Pipelines or a custom pipeline. Pipelines can call Azure DevOps or GitHub through extensions, and custom pipelines can call Pipelines through PAC CLI. ALM4Dataverse runs inside Azure DevOps or GitHub rather than replacing either. The question is which layer owns each responsibility, and where overlapping layers have no clear owner.

For a custom pipeline route, Azure DevOps or GitHub supplies orchestration and Microsoft supplies tasks, actions and CLI commands for individual operations. Neither supplies the Power Platform ALM layer that ties them into a consistent process.

One repository is manageable. Across dozens, each bespoke pipeline becomes another large codebase to maintain, controls and evidence drift, upgrades repeat, and scarce expertise is duplicated.

ALM4Dataverse keeps each application repository thin: configuration, solutions, assets, data, hooks and generated workflow and pipeline files pinned to a shared repository and `ref`. One shared implementation is upgraded deliberately, while platform owners maintain the framework and application teams own their repositories and values. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.

Platform choice is separate. ALM4Dataverse runs the same core automation on Azure DevOps and GitHub, and [choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares runner, approval and storage limits.

## How the approaches compare

The first table compares delivery capabilities; the second compares operating characteristics. The ALM4Dataverse row is the primary route implemented in depth. The custom pipeline row is an alternative, described with what you would have to build to match. Manual delivery, Dataverse Git integration and Power Platform Pipelines are context. Cells summarise typical behaviour; requirements and exceptions follow.

| Approach | Role in this guide | Source control and review | Build and release control | Multi-solution and data, assets, hooks | Approvals |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Primary enterprise route; implemented in depth | Unpacked XML, config, data, assets, hooks; Azure DevOps or GitHub pull requests | Numbered immutable packages, managed or unmanaged, optional checker, deployment validation and tags | Multiple solutions in dependency order per branch; branch-based development environments; configuration data, assets, hooks, Fabric, Azure infrastructure, SharePoint PnP and Power Pages | Azure DevOps approvals and exclusive locks; GitHub reviewers per plan or gate tags |
| Custom Azure DevOps or GitHub pipelines | Alternative; native platform capability and the extension work to build | Any Git layout; pull requests, branch policies or rulesets and checks | Team-built pack, validation, numbering, storage and promotion using Power Platform tasks, actions or `pac` | Any grouping and parallel development; you build dependency ordering, branch mapping, packaging, manifests and ordering | Azure DevOps or GitHub environments and checks; plan limits apply; you design gate semantics and evidence |
| Manual export and import | Context | Ad hoc files or zips; manual review | Maker export; no standard build | Manual coordination; overwrites likely; out-of-band tools only; no artefact | Environment permissions only |
| Built-in Dataverse Git integration | Context | Unmanaged YAML in Git; in-product commit and pull; pull requests | None; supplies source to Power Platform Pipelines or a custom pipeline | Multiple development environments per repo and branch; one branch per binding; source only, no data or hooks | Pull request review; deployment approval through Pipelines or a custom pipeline |
| Power Platform Pipelines | Context | Host exports and history, not Git; optional Git integration | Platform export on request; same artefact through sequential stages | One solution per deployment; shared or delegated stages; one development environment per solution; solutions, connections and variables only, no table data or packaged hooks | Cloud-flow extensions, delegated identities, admin hub |

| Approach | Setup effort and maker experience | Prerequisites and licensing | Cross-tenant and region | Support and operating cost | Observability, recovery and exit |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Moderate setup; configuration-driven generated workflow and pipeline files and `alm4d` CLI; pipeline-triggered maker path | Azure DevOps or GitHub, Entra identity, Dataverse access; no managed targets | Not a standard cross-tenant path; Azure DevOps expects one Entra tenant; only public cloud tested | Open-source shared code run by team; Azure DevOps or GitHub costs; shared-version upgrades, identities and hooks owned | Logs, immutable artefacts, tags, deployment pointers, optional preview; backups yours; exit with Git source, zips and hooks |
| Custom Azure DevOps or GitHub pipelines | High build and maintenance; developer-oriented; you own configuration and design | Platform plan, runners, storage, identities; no managed targets | Possible with per-tenant design, not turnkey | Internal engineering plus platform usage; repeated upgrades and fixes per repository | Whatever the team builds; you add drift comparison and evidence; Git and zips portable, pipeline code owned |
| Manual export and import | Low setup; familiar maker screens | Dataverse licences, environment access; no managed targets | Human-driven; governed per move | Low tooling cost, high human risk | Minimal history; backups and manual records; trivial to stop |
| Built-in Dataverse Git integration | Moderate setup; in-product maker source control | Azure DevOps or GitHub; managed environments listed in current FAQ | No cross-tenant; Azure DevOps cross-geo consent | Microsoft feature; Git platform and managed licences | Commit and pull history; source recovery only; YAML portable, deployment separate |
| Power Platform Pipelines | Low-to-moderate setup; strongest maker deployment | Targets managed; premium licences; host and developer rules | No cross-tenant; cross-region via host opt-in | Microsoft product; custom host uses capacity | Run history, host backups, retry, optional redeploy; not rollback; host exports and history |

Maker experience differs from governance. Manual import is familiar but weakly reviewed. Custom pipelines control delivery, but leave the ALM layer in code the team owns. ALM4Dataverse supplies the shared implementation of packaging, ordering, settings, data, assets, hooks and evidence, while identities, branch policies, tests, backups, hook content, retention and upgrades remain the team's responsibility.

Observability differs from recovery. History shows attempts, but upgrades, deleted components and data changes may not reverse cleanly. Backups and tested recovery remain essential. Third-party accelerators vary widely; evaluate them on the same dimensions, and do not adopt the deprecated ALM Accelerator for Power Platform for a new project.

## Where each route fits

**ALM4Dataverse** fits teams on Azure DevOps or GitHub that want configuration-driven, multi-solution releases with data, assets, hooks, adjacent technologies and Azure DevOps or GitHub approvals, without managed targets. Its opinionated contract expects shared-code upgrades, PowerShell and hook ownership, its documented XML layout, one Entra tenant for Azure DevOps setup, and public-cloud testing.

It is a poor fit for maker-only button deployment, for governance that forbids a framework, or where you need a control it does not provide.

**Custom Azure DevOps or GitHub pipelines** fit teams with CI/CD skills and needs beyond ALM4Dataverse: unusual controls, integrations, multiple solutions, data, infrastructure, tests or compliance gates. They give maximum platform flexibility, but you build and maintain the ALM layer. They are a poor fit without platform engineering capacity.

**Built-in Dataverse Git integration** fits fusion teams that want in-product source control with managed environments, but it is source only: one branch per binding, no cross-tenant delivery and no XML support. **Power Platform Pipelines** fits maker-led deployment of one solution at a time into managed environments, but has no table data, custom build, packaged hooks or cross-tenant delivery.

**Manual export and import** suits prototypes and infrequent, low-change releases, at the cost of weak review and drift.

Multi-solution builds, data, assets or hooks need ALM4Dataverse or a custom pipeline implementation built for them.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives you a maintained reference route for enterprise delivery. Across EXPORT, BUILD and DEPLOY, its shared implementation handles build-once packaging, dependency-ordered deployment, target binding, data and hooks, and evidence on Azure DevOps or GitHub.

To configure this, run guided setup for your application; it creates `alm-config.psd1` and generated workflow and pipeline files pinned by `repository` and `ref` for your review. Use a release tag in production, and choose a custom pipeline when you need a control it lacks and can own the layer yourself. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

A custom route is the same lifecycle assembled from PAC CLI and Azure DevOps or GitHub tasks. You own the build identity, dependency order, target settings, data and hook sequencing, evidence, and every failure case between them. The comparison table above is the honest cost.

[Build process](build-process.md) shows the skeleton on Azure DevOps and GitHub. The chapters that follow add the topic-specific work, and each one names what the platform leaves to you. Neither Azure DevOps nor GitHub supplies a Power Platform ALM layer, and no template removes that engineering work.

## References and implementation resources

**Built-in Dataverse Git integration and source formats**

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, platform and tenant limits, and file size behaviour.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) and [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) — YAML versus XML layouts and team workflows.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) — `.pa.yaml` representation and limitations.

**Power Platform Pipelines and environment governance (context)**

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
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — platform differences, free versus paid runner, approval and storage limits, and their effect on ALM4Dataverse setup.

**Tools and adjacent technologies**

- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, that support ALM4Dataverse and custom routes.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) — Fabric and Power BI, Azure infrastructure and SharePoint templates managed alongside Dataverse solutions.

## Related reading

- [Alternatives, coexistence and migration](choosing-an-approach.md) — platform boundaries, hybrid patterns, a checklist for custom routes and exit paths.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — runner, approval, storage and plan-cost differences between Azure DevOps and GitHub.
- [Power Platform ALM principles and assessment](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Source control and repository structure](repository-structure.md) — repository layout, formats, secrets hygiene, and Azure DevOps and GitHub controls.
- [Building and validating a Power Platform release](build-process.md) — build-once, artefact identity, validation, and retention.
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md) — target configuration and authentication design.
- [Promoting one build through ordered environments](approvals-and-promotion.md) — gates, separation of duties, partial failures, and honest recovery.
