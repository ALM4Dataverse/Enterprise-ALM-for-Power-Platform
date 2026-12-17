---
description: "Compare Power Platform ALM approaches: ALM4Dataverse, custom Azure DevOps pipelines, GitHub Actions workflows, Power Platform Pipelines and manual delivery."
---

# Power Platform ALM approaches compared

Microsoft Power Platform gives you several legitimate ways to move solutions from development to production. This book implements three enterprise routes in depth: ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows. The comparison also covers manual export and import through the maker portal, built-in Dataverse Git integration and in-product Power Platform Pipelines as context for choosing and scoping a route. Each model divides responsibility differently among makers, administrators, release managers and pipeline code.

There's no universally best approach. Fit depends on who owns the release process, how many solutions and developers are involved, whether configuration data and assets must move with the solution, which environments and licences exist, how much pipeline engineering the organisation can sustain, and what evidence regulators or auditors expect. This page compares the main approaches, identifies their fit boundaries and explains how you can combine or migrate between them. The book's implementation tabs, introduced in [Power Platform ALM delivery pipeline](delivery-pipeline.md), concentrate on the three enterprise routes: ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows. Power Platform Pipelines, manual delivery and Dataverse Git integration are summarised here as comparison context where they affect a decision, not as further implementation routes. For the decision itself, including platform boundaries, hybrid patterns, a checklist and exit paths, see [choosing a Power Platform ALM approach](choosing-an-approach.md).

## The landscape of Power Platform ALM approaches

Three enterprise implementation routes are covered in depth, alongside three other models that matter when choosing:

1. **ALM4Dataverse**, an open-source configuration-driven framework generating provider callers and shared export, build, deployment, data, and hook behaviour.
2. **Custom Azure DevOps pipelines or GitHub Actions workflows** built with Power Platform CLI (PAC CLI), Power Platform Build Tools, GitHub Actions, PowerShell or Dataverse APIs and maintained by the organisation.
3. **Manual export and import** through Power Apps or the admin centre, sometimes with Configuration Migration Tool or Package Deployer; comparison context, not an implementation route.
4. **Built-in Dataverse Git integration**, in-product source control for unmanaged solutions; a source layer normally paired with Power Platform Pipelines or a custom pipeline for deployment and comparison context in this book.
5. **Power Platform Pipelines**, Microsoft's in-product solution deployment orchestration through the platform host or an administrator-configured custom host, with extensions and delegated deployments; comparison context, not an implementation route.
6. **Other accelerators and custom automation**, including scripts, partner products, and retired tools. Microsoft deprecated the ALM Accelerator for Power Platform; its docs state that no new features are added and issues are no longer reviewed, so it isn't a new-project option.

![Landscape of Power Platform ALM approaches showing manual export and import, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, and ALM4Dataverse with fit and watch points alongside other models](assets/diagrams/approach-landscape.svg)

*Figure 1. The landscape groups common starting points by fit and watch points alongside scripts, partner accelerators and retired tools; it is a comparison map, not a ranking.*

The four starting points in Figure 1 aren't mutually exclusive. Built-in Dataverse Git integration can supply source to Power Platform Pipelines or a custom pipeline. Power Platform Pipelines can use extensions to call Azure DevOps or GitHub, and custom pipelines can call Power Platform Pipelines through PAC CLI. ALM4Dataverse runs inside Azure DevOps or GitHub rather than replacing it. The key question is which layer owns each responsibility, and where overlapping layers lack a clear owner.

## How the approaches compare

The first table compares delivery capabilities; the second compares operating characteristics. The ALM4Dataverse and custom pipeline rows represent the three routes implemented in depth; manual delivery, Dataverse Git integration and Power Platform Pipelines are comparison context for choosing and scoping a route. Cells summarise typical behaviour, with requirements and exceptions covered below.

| Approach | Source control and review | Build and release control | Multi-solution and multi-developer | Data, assets, and hooks | Approvals |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Unpacked XML, config, data, assets, hooks; provider PRs | Numbered packages, managed or unmanaged, optional checker and validation, tags | Multiple solutions in dependency order per branch; branch-based development environments | Data, assets, hooks, infrastructure, PnP, Power Pages, security | Azure DevOps approvals and locks; GitHub reviewers per plan or gate tags |
| Custom Azure DevOps or GitHub pipelines | Any Git layout; PRs, branch policies, checks | Team-built pack, validation, storage, promotion | Any grouping; feature branches, parallel development | Custom scripts, steps, hooks for anything | Provider environments and checks; plan limits |
| Manual export and import | Ad hoc files or zips; manual review | Maker export; no standard build | Manual coordination; overwrites likely | Out-of-band tools; no artefact | Environment permissions only |
| Built-in Dataverse Git integration | Unmanaged YAML in Git; in-product commit and pull; provider PRs | None; supplies source to Power Platform Pipelines or a custom pipeline | Multiple development environments per repo and branch; one branch per binding | Solution and canvas source; no data or hooks | PR review; deployment approval via Power Platform Pipelines or a custom pipeline |
| Power Platform Pipelines | Host exports and history, not Git; optional Git integration | Platform export on request; same artefact through sequential stages | One solution per deployment; shared or delegated stages; one development environment per solution in current docs | Solutions, connections, variables; no table data; flow extensions | Cloud-flow extensions, delegated identities, admin hub |

| Approach | Setup effort and maker experience | Prerequisites and licensing | Cross-tenant and region | Support and operating cost | Observability and recovery | Exit path |
| --- | --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Moderate setup; pipeline-triggered maker path | Azure DevOps or GitHub, Entra identity, Dataverse access; no managed targets | Not a standard cross-tenant path; Azure DevOps setup expects one Entra tenant; only public cloud tested | Open-source code run by team; provider costs; upgrades and hooks owned | Logs, immutable artefacts, tags, optional comparison preview; backups yours | Git source, zips, hooks; framework config replaced or ported |
| Custom Azure DevOps or GitHub pipelines | High build and maintenance; developer-oriented | Provider plan, runners, storage, identities; no managed targets | Possible with per-tenant design, not turnkey | Internal engineering plus provider usage | Whatever the team builds | Git and zips portable; pipeline code owned |
| Manual export and import | Low setup; familiar maker and admin screens | Dataverse licences, environment access; no managed targets | Human-driven; governed per move | Low tooling cost, high human risk | Minimal history; backups and manual records | Trivial: stop |
| Built-in Dataverse Git integration | Moderate setup; in-product maker source control | Azure DevOps or GitHub; current FAQ lists managed environments | No cross-tenant; Azure DevOps cross-geo consent | Microsoft feature; provider and managed licences | Commit and pull history; source recovery only | Git history and YAML portable; deployment separate |
| Power Platform Pipelines | Low-to-moderate setup; strongest maker deployment | Targets managed; premium licences; host and developer rules | No cross-tenant; cross-region via host opt-in | Microsoft product; custom host uses capacity | Run history, host backups, retry, optional redeploy; not rollback | Host exports and history; Git source only if paired |

**Maker experience** differs from governance: manual import is familiar but weakly reviewed; custom pipelines control delivery strongly with little in-product guidance. **Observability** differs from recovery: history shows attempts, but upgrades, deleted components and data changes may not reverse cleanly. Backups and tested recovery remain essential. Scripts and third-party accelerators vary by implementation; evaluate them on the same dimensions.

## Fit, strengths and limitations by approach

| Approach | Best fit | Strengths | Limitations and poor fit |
| --- | --- | --- | --- |
| ALM4Dataverse | Teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks and provider approvals without managed targets | Guided setup, generated callers, immutable builds, ordering, target settings, hooks, extensibility, both providers | Opinionated contract, shared-code upgrades, PowerShell and hook ownership, documented XML layout, provider limits; poor fit for maker-only button deployment or where governance forbids operating a framework |
| Custom Azure DevOps or GitHub pipelines | Teams with CI/CD skills and needs beyond in-product features: multiple solutions, data, infrastructure, tests or compliance gates | Maximum flexibility; provider-native review, approvals and integration with engineering systems | Ongoing ownership of packaging, identities, error handling, retention, security and docs; poor fit without platform engineering capacity |
| Manual export and import | Prototypes, one-off moves, small teams with infrequent releases and low change control | No new pipeline; immediate; existing permissions suffice | Weak review and audit, drift, configuration errors, poor multi-maker coordination; poor fit once production depends on it |
| Built-in Dataverse Git integration | Fusion teams wanting in-product source control on Azure DevOps or GitHub with managed environments | Low-friction commit, pull, and conflict experience; readable YAML; source foundation for Power Platform Pipelines or a custom pipeline | Source only, one branch per binding, all pending changes per solution committed, no cross-tenant or XML, managed-environment prerequisite; poor fit without managed licensing |
| Power Platform Pipelines | Maker-led deployment of one solution at a time into managed environments where scheduling, validation, and host backups matter | Microsoft-supported quick maker path, preflight validation, connection and variable prompts, shareable stages, delegated service principal | Solutions only, no table data, no custom build or packaged hooks, managed targets, no cross-tenant, extension setup; poor fit for data-heavy or multi-solution products |
| Scripts and accelerators | A narrow gap or evaluated product with clear vendor support | Tailored to unusual needs | Support, security, testing, and upgrade burden vary; retired ALM Accelerator is not a new-project option; poor fit with unclear ownership or exit path |

For enterprise delivery, use one of the three routes covered in depth: ALM4Dataverse, a custom Azure DevOps pipeline or a custom GitHub Actions workflow. Power Platform Pipelines plus optional Dataverse Git integration is comparison context for managed, single-solution scenarios where its scope fits; manual export and import is a temporary bridge, not production control. Multi-solution builds, data, assets or hooks need one of those routes or another supported accelerator.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [standard ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline); for this page: ALM4Dataverse is one option in the landscape for teams using Azure DevOps or GitHub that want a shared implementation of repository-based delivery. The baseline's application repository plus shared `repository` and `ref` pin and generated EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup callers are what distinguish it from a hand-built pipeline. Managed environments aren't required for target deployment; authorisation uses Azure DevOps environment controls or GitHub environment reviewers where the plan supports them, with manual gate tags as a fallback.

    The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) explains where Power Platform Pipelines may fit better, and the [README comparison](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-compares) summarises feature coverage. The team owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/). Environment Analysis is **PREVIEW** and may be incomplete or incorrect. [Source control](source-control.md) covers repository structure and [build and artefacts](build-and-artifacts.md) covers packaging.

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline); for this page: build a multi-stage Azure Pipeline in Azure Repos or a GitHub repository connected through Azure Pipelines. Keep an export stage for development, a build stage that packs from the reviewed commit, and deployment stages that target Azure Pipelines environments. Use the Power Platform Build Tools tasks or script steps calling `pac`, publish the packed solution and manifest with `PublishPipelineArtifact`, and download that exact artefact in later stages. Managed environments aren't required; the team owns the YAML, templates, agent images, scripts and evidence.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline); for this page: build a workflow in GitHub with jobs for export, build and deployment, triggered by `push`, `pull_request` or `workflow_dispatch`. Microsoft's `powerplatform-actions` provide export, unpack, pack, check, import, upgrade and data actions; upload the immutable package with `actions/upload-artifact` or attach it to a GitHub Release, then download that same package in deployment jobs. Managed environments aren't required, and the team owns the workflow and script logic.

## References and implementation resources

**Built-in Dataverse Git integration and source formats**

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.
- [Connect Dataverse Git integration to a Git provider](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) — environment versus solution binding and multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) — commit, pull, updates, and conflict resolution.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, provider and tenant limits, and file size behaviour.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) and [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) — YAML versus XML layouts and team workflows.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) — `.pa.yaml` representation and limitations.

**Power Platform Pipelines and environment governance (comparison context)**

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, scope, hosting, and frequently asked questions.
- [Set up pipelines](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) — platform host versus custom host and personal pipelines.
- [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — three-environment limit, prerequisites, and limitations.
- [Configure pipelines using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — environment roles, up to seven stages, sharing, and security roles.
- [Run pipelines](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — deployment flow, scheduling, monitoring, and cancellation.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extensions, events, actions, and approval logic.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment prerequisites, sharing, and approval.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant deployment management and managed-environment enforcement.
- [Import solutions from a pipelines host](https://learn.microsoft.com/en-us/power-platform/alm/import-from-pipelines-host) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) — recovery from host-side backups.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) — cross-region opt-in and data-sharing implications.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — group rules and managed-environment capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — premium use rights and licensing requirements.

**Custom Azure DevOps and GitHub pipeline building blocks**

- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [Build tool tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — task categories, service connections, and inputs.
- [Power Platform Build Tools marketplace listing](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.PowerPlatform-BuildTools) — extension install and release notes.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [Power Platform actions marketplace](https://github.com/marketplace/actions/powerplatform-actions) — action capabilities and authentication options.
- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [`pac solution` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scriptable export, unpack, pack, import, settings, and checker commands.
- [`pac pipeline` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) — run and manage Power Platform Pipelines from the CLI.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings file format and import parameters.
- [Use environment variables in Power Platform solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Solution Checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — configuration and validation concepts.
- [Package Deployer tool](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool) and [Move configuration data with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — out-of-band packaging and data movement alternatives.

## Related reading

- [Power Platform ALM approaches](approaches.md) — the hub for comparing and choosing an approach.
- [Choosing a Power Platform ALM approach](choosing-an-approach.md) — shared responsibilities, platform boundaries, hybrid patterns, decision checklist, and exit paths.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md) — build-once, artefact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
