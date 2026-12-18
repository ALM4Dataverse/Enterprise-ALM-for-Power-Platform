---
description: "Choose a Power Platform ALM route: shared responsibilities, platform limits, hybrid patterns, a decision path, and migration exits around ALM4Dataverse."
---

# Choosing a Power Platform ALM approach

Choosing an approach isn't about picking a winner from a feature list. Platform requirements often decide more than preference, and the way your team works decides most of the rest. This page covers the parts of that decision that don't depend on a feature matrix: what every approach has to answer, where platform boundaries push back, how teams mix paths, a decision path with a checklist and how to leave an approach later. For the comparison of the approaches themselves, see [Power Platform ALM approaches compared](approach-comparison.md); for the short version, start at the [approaches hub](approaches.md). Power Platform Pipelines and manual export and import do not fit enterprise ALM; the [enterprise boundaries](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) explain why in detail. The primary enterprise route this book uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions, because it supplies a complete shared implementation of reviewable source, build-once numbered packages, dependency-ordered deployment, target settings and identities, data, assets and hooks, validation, Fabric and Bicep and PnP content, setup and CLI, **PREVIEW** comparison and evidence. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but require you to build and own the ALM layer to match; the implementation guidance in each chapter implements ALM4Dataverse and adds a capability and extension comparison for those custom routes.

## What every ALM approach has to decide

Application lifecycle management (ALM) for Power Platform takes an app from development through testing, release, operation, and retirement. A **solution** packages Dataverse apps, tables, flows, roles, and other components; **unmanaged solutions** are editable in development, while **managed solutions** deploy downstream and should come from a controlled build. Any credible approach answers eight questions.

| Responsibility | Question the approach must answer | Failure sign when it is implicit |
| --- | --- | --- |
| Source control and review | Where is source, how do changes arrive, and who reviews them? | Zips in chat, or unreviewed production-bound changes. |
| Build and packaging | What creates an immutable package, with pinned tools? | Rebuilt from a changed environment, or one version with different content. |
| Environment configuration and identity | How are connections, variables, settings, ownership, and credentials resolved? | Hand-edited target values, secrets in source, personal production credentials. |
| Validation and testing | What proves import, upgrade, and app behaviour? | Deployment success treated as a working app. |
| Data, assets, and hooks | How do rows, infrastructure, portal assets, and hooks move in order? | Import succeeds but data or resources are missing. |
| Approvals and separation of duties | Who authorises promotion, independent of the deployer? | One identity writes, approves, and deploys without a record. |
| Observability and recovery | What history, evidence, and backups exist, and how are partial failures recovered? | Expired logs, tags mistaken for backups, assumed rollback. |
| Ownership and support | Who operates, upgrades, and owns failures? | A prototype loses its owner. |

The approaches differ in how much the platform gives you, how much the Git provider owns and how much your team has to build. ALM4Dataverse supplies a shared implementation of the Power Platform ALM layer on top of either provider; custom provider routes give you the primitives and leave that layer to your team. Look at the whole list, not one feature such as whether a YAML file exists.

Ownership matters even more as the number of repositories grows. One custom pipeline in one application repository is manageable, but dozens of repositories each with a copied or bespoke pipeline become many large codebases to maintain: controls and evidence drift between them, every tooling upgrade and security fix is repeated, and scarce platform expertise is duplicated across teams. ALM4Dataverse keeps each application repository thin — configuration, solutions, assets, data, hooks and small generated callers pinned to a shared repository and `ref` — so one shared implementation can be upgraded deliberately across applications, with platform owners maintaining the shared code and application teams owning their repositories, values and hooks. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that challenge and the ownership split in depth.

## Platform requirements and boundaries

Platform requirements, not personal preference, often decide which enterprise route fits. Check current Microsoft documentation before you finalise a choice, because licensing, enforcement and preview status change. Power Platform Pipelines and manual export and import do not fit enterprise requirements; [approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) explains their concrete boundaries, so they are not part of the platform decision here.

For ALM4Dataverse and the custom provider alternatives, confirm:

- **Azure DevOps plan and controls.** Azure DevOps includes environment approvals and branch policies. Plan for agent capacity, storage, service connection permissions and who maintains the YAML; with ALM4Dataverse the shared implementation owns the generated callers and templates, while your team reviews the configuration and provider controls. Free private-project hosted jobs have a 60-minute ceiling, so long imports or validation may need a paid parallel job or a secured self-hosted agent.
- **GitHub plan and controls.** Private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. Plan for runners, storage, environment protection and who maintains workflows and actions; with ALM4Dataverse your team reviews generated callers, configuration and the shared pin instead of maintaining the workflow logic itself. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares the plans, runner allowances, approval differences and storage costs in detail.
- **Identity and tenant boundaries.** ALM4Dataverse on Azure DevOps expects the setup account, organisation and Dataverse environments to share an Entra tenant and targets the commercial public cloud for setup, with other clouds available through cloud selection ([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)). GitHub Actions workflows also rely on plan environments. Cross-tenant delivery is a custom design with per-tenant identities, explicit authorisation and residency review.
- **Managed environments where required.** ALM4Dataverse and the custom provider routes covered in this book do not require managed target environments; confirm managed-environment licensing only where another platform feature you use requires it.

## Hybrid and coexistence patterns

Most organisations don't replace every process at once. Different application classes can use different enterprise routes if each solution and environment has one release owner and deployment history. The patterns below apply to ALM4Dataverse and the custom provider routes; [approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) covers the enterprise boundaries. Figure 1 shows common routing patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom provider pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

*Figure 1. Coexistence routing keeps one release path per solution and environment across application classes.*

> [!TIP]
> **Document the hand-off between paths.** Different application classes can use
> different approaches, but each solution and environment still needs one release owner,
> one deployment history and one source of truth.

Several patterns work well:

- **Built-in Git integration for source plus a controlled release path.** Contributors commit and pull in Power Apps; Azure DevOps or GitHub validates, packages and approves through ALM4Dataverse or a custom pipeline. Confirm YAML support and managed-environment coverage.
- **ALM4Dataverse as the primary enterprise route.** Assign each solution one path; a custom Azure DevOps or GitHub pipeline is valid where you need a control ALM4Dataverse doesn't provide and can own the ALM layer. Never deploy one solution through two pipelines to production; histories, approvals and source of truth conflict.
- **Shared platform services.** A central team owns identities, templates, the shared implementation version or reusable workflows; app teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials and keep the old path for audit until retention expires.

Avoid one solution with two active deployment paths, which splits approvals and incident response, and keep elevated production import permissions only until the controlled path is proven.

## Choosing an approach with a decision path

Figure 2 gives you a first-pass decision tree. Use it to narrow your options, then check them against the platform boundaries and the decision checklist below.

![Decision path comparing manual delivery, Power Platform Pipelines, provider-native pipelines, custom pipelines, and ALM4Dataverse based on review needs, scope, provider capacity and ownership](assets/diagrams/approach-decision-path.svg)

*Figure 2. A first-pass decision tree routes work by review need, target management, release scope, provider capacity and appetite to operate custom or framework code.*

The tree routes work among the enterprise paths by review need, release scope, provider capacity and appetite to operate framework or custom code. ALM4Dataverse is the primary enterprise route this book uses and recommends; the custom provider branches remain for teams that need a control it doesn't provide and can own the ALM layer. Built-in Dataverse Git integration remains an optional source-capture layer; managed-environment and provider plan constraints are covered in [approaches compared](approach-comparison.md).

### Decision checklist

Record the answers below with the decision, and revisit them when licences, teams, or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides which provider approval controls fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Provider plans govern approvals, runners and storage; confirm tenant boundaries and managed-environment requirements for any platform feature you use. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Multi-solution ordering and external data, assets or hooks need a composite build and explicit ordering. ALM4Dataverse supplies this ordering from configuration; a custom pipeline leaves the team to build it. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags are not backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades, hooks, and maintenance decide sustainability; ALM4Dataverse shares one implementation across repositories, while custom pipelines multiply the code and upgrades you own. Portable artefacts protect against lock-in. | Staffing, skills, upgrade process, exit plan. |

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist, and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, provider policies if migrating, hooks and data steps absent from source |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Provider-specific workflow logic, the ALM layer you built, connections, secrets, and protections when changing providers; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated callers, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Freeze the old path and remove its credentials once the new path has proved repeatable through a repeated deployment and a recovery exercise. Update the documentation and training in the same change so makers don't keep reaching for a retired button or connection.

> [!WARNING]
> **Do not retire the old path until the replacement is proven.** Keep audit access and
> artefacts through the agreed retention period, and remove old credentials only after a
> repeated deployment and recovery check succeed.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. For this page, ALM4Dataverse is the primary route this page recommends for teams on Azure DevOps or GitHub that want a shared, configuration-driven implementation of multi-solution releases with data, assets, hooks, Fabric and Bicep and PnP content, validation and provider approvals without managed targets. Guided or manual setup writes `alm-config.psd1` with branches, development and BUILD validation environments, ordered deployment targets, `solutions`, optional data and assets, modules, Fabric workspaces, PnP templates and hooks; setup discovers connection references and environment variables and stores non-sensitive target values in provider variables and sensitive values in provider secrets. It generates EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup callers and pins the shared implementation by `repository` and `ref`; review the configuration, generated callers and provider permissions before committing.

Use `alm4d` commands to edit and validate configuration, manage per-environment values and operate plans and approvals. **PREVIEW** Environment Analysis provides a read-only comparison before deployment and may be incomplete or incorrect. Managed environments aren't required for target deployment; approvals use Azure DevOps environment controls or GitHub environment reviewers where the plan supports them, with manual gate tags recording stage order rather than independent approval where it doesn't. Each repository stays thin and pins to the shared implementation, so platform owners can upgrade it deliberately across applications while application teams own configuration, solutions, assets, data, hooks and values; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.

ALM4Dataverse is an opinionated framework, not a managed service. Your team still owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades, and should weigh [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) choices and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) before adopting it; [tools and building blocks](tools-and-building-blocks.md) catalogues the tasks, actions and CLIs it composes. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) covers route alternatives and where another option may suit a simpler case.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for these decisions, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse you would build and maintain branch-to-environment mapping, generated caller pipelines and configuration validation; build-once numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connections, environment values, process owners and identities; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety; drift comparison and evidence reporting; and a setup and upgrade process for shared templates, callers and pinned tools. You also own provider plan limits, tenant boundary design and who maintains each script, connection and credential.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflow and action design, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates where GitHub can't enforce reviewers; and a setup and upgrade process for your workflows and pinned actions. Confirm plan limits, tenant boundaries and who maintains each workflow, script, secret and credential before promising an approval gate.

## References and implementation resources

**Provider controls and platform context**

- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, provider and tenant limits, and file size behaviour.
- [ALM Accelerator for Power Platform (Deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — retirement notice and historical options comparison.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — group rules and managed-environment capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — premium use rights and licensing requirements.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) — what the primary route automates, what your team owns, and the setup entry points.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — provider tasks, actions, CLIs and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell.

The companion pages carry the full reference lists for source formats, environment governance, provider controls, ALM4Dataverse implementation and the custom provider comparison.

## Related reading

- [Power Platform ALM approaches](approaches.md) — hub for the approach landscape, at-a-glance summary, and short guidance.
- [Power Platform ALM approaches compared](approach-comparison.md) — capabilities, operating characteristics, fit, strengths, and limitations.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Standard ALM4Dataverse implementation setup](implementation-setup.md) — shared ALM4Dataverse baseline and capability and extension comparison for custom provider routes.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — provider tasks, actions, CLIs and community tools used across the book.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider differences, free versus paid runner, approval and storage limits, and their impact on ALM4Dataverse.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md) — build-once, artefact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
