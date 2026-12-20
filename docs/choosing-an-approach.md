---
description: "When a custom Power Platform ALM route is justified, how alternatives can coexist with ALM4Dataverse, and how to migrate between routes safely."
---

# Alternatives, coexistence and migration

ALM4Dataverse on Azure DevOps or GitHub Actions is the primary route this guide uses and recommends; [why ALM4Dataverse, and how alternatives compare](approach-comparison.md) sets out that case and the enterprise boundaries that rule out Power Platform Pipelines and manual export and import as enterprise delivery routes. This page covers what sits around that decision: platform requirements that constrain any route, when a custom provider route is justified, how different routes coexist, and how to leave one without losing your application or its history.

## Platform requirements and boundaries

Platform requirements, not preference, often decide which enterprise route fits. Check current Microsoft documentation before you finalise a choice, because licensing, enforcement and preview status change. [Approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) explains why Power Platform Pipelines and manual export and import aren't enterprise routes, so they aren't part of this decision.

For ALM4Dataverse and the custom provider alternatives, confirm:

- **Azure DevOps plan and controls.** Azure DevOps includes environment approvals and branch policies. Plan for agent capacity, storage, service connection permissions and who maintains the YAML; with ALM4Dataverse the shared implementation owns generated callers and templates, while your team reviews configuration and provider controls. Free private-project hosted jobs have a 60-minute ceiling, so long imports may need a paid parallel job or a secured self-hosted agent.
- **GitHub plan and controls.** Private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. Plan for runners, storage, environment protection and who maintains workflows and actions; with ALM4Dataverse your team reviews generated callers, configuration and the shared pin. Where environment reviewers aren't available, manual gate tags record stage order rather than independent approval. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares plans, runners, approvals and storage costs.
- **Identity and tenant boundaries.** ALM4Dataverse on Azure DevOps expects the setup account, organisation and Dataverse environments to share an Entra tenant and targets the commercial public cloud for setup, with other clouds through cloud selection ([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)). Cross-tenant delivery is a custom design with per-tenant identities, explicit authorisation and residency review.
- **Managed environments where required.** ALM4Dataverse and the custom provider routes covered here don't require managed target environments; confirm managed-environment licensing only where another platform feature you use requires it. [Environment roles and topology](environment-topology.md) covers lifecycle, isolation and licensing.

## When a custom provider route is justified

A custom Azure DevOps pipeline or custom GitHub Actions workflow is a valid choice when you need a control or integration ALM4Dataverse doesn't provide and have the platform engineering capacity to own the ALM layer. Typical justifications include compliance or approval semantics the provider supports but the framework doesn't model, integration with an established engineering or change process, unusual data or infrastructure needs beyond built-in hooks, or a tenant, cloud or provider boundary outside ALM4Dataverse's tested scope.

It's an engineering product your team owns. To match ALM4Dataverse, you build and maintain branch-to-environment mapping and configuration validation; build-once package numbering, dependency ordering, manifests and dependency locks; target-settings rendering and connection, environment value, process owner and identity handling; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety; drift comparison and evidence reporting; and setup and upgrade tooling for shared templates, callers and pinned tools. Provider plans, tenant boundary design and who maintains each script, connection and credential also stay with you.

![Decision path comparing manual delivery, Power Platform Pipelines, provider-native pipelines, custom pipelines, and ALM4Dataverse based on review needs, scope, provider capacity and ownership](assets/diagrams/approach-decision-path.svg)

*Figure 1. A first-pass decision tree routes work by review need, target management, release scope, provider capacity and appetite to operate custom or framework code.*

Use the tree to narrow options, then test them against the platform boundaries and checklist below. Built-in Dataverse Git integration is an optional source-capture layer.

### Decision checklist

Record the answers, and revisit them when licences, teams or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides which provider approval controls fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Provider plans govern approvals, runners and storage; confirm tenant boundaries and managed status. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Multi-solution ordering and external data, assets or hooks need a composite build and ordering. ALM4Dataverse supplies this from configuration; a custom pipeline leaves the team to build it. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags aren't backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades and maintenance decide sustainability; ALM4Dataverse shares one implementation, while custom pipelines multiply the code you own. | Staffing, skills, upgrade process, exit plan. |

## Hybrid and coexistence patterns

Most organisations don't replace every process at once. Different application classes can use different enterprise routes if each solution and environment has one release owner and deployment history. Figure 2 shows common routing patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom provider pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

*Figure 2. Coexistence routing keeps one release path per solution and environment across application classes.*

> [!TIP]
> **Document the hand-off between paths.** Different application classes can use
> different approaches, but each solution and environment still needs one release owner,
> one deployment history and one source of truth.

Common patterns:

- **Built-in Git integration for source plus a controlled release path.** Contributors commit and pull in Power Apps; Azure DevOps or GitHub validates, packages and approves through ALM4Dataverse or a custom pipeline.
- **ALM4Dataverse as the primary enterprise route.** Assign each solution one path; a custom Azure DevOps or GitHub pipeline is valid where you need a control ALM4Dataverse doesn't provide and can own the ALM layer. Never deploy one solution through two pipelines to production; histories, approvals and source of truth conflict.
- **Shared platform services.** A central team owns identities, templates, the shared implementation version or reusable workflows; application teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates; [scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials and keep the old path for audit until retention expires.

Keep elevated production import permissions only until the controlled path is proven.

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, provider policies if migrating, hooks and data steps absent from source |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Provider-specific workflow logic, the ALM layer you built, connections, secrets, and protections when changing providers; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated callers, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Freeze the old path and remove its credentials once the new path has proved repeatable through a repeated deployment and a recovery exercise. Update documentation and training so makers don't keep reaching for a retired button or connection.

> [!WARNING]
> **Do not retire the old path until the replacement is proven.** Keep audit access and
> artefacts through the agreed retention period, and remove old credentials only after a
> repeated deployment and recovery check succeed.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. When introducing ALM4Dataverse alongside an existing route, prove it on one solution or application first: configure `alm-config.psd1`, review the generated callers and the shared `repository` and `ref` pin, record target values in provider variables and secrets, and leave the old path frozen for that solution while you test a repeated deployment and recovery exercise.

Setup writes branches, development and BUILD validation environments, ordered deployment targets, `solutions`, optional data and assets, modules, Fabric workspaces, PnP templates and hooks. It discovers connection references and environment variables and stores non-sensitive target values in provider variables and sensitive values in provider secrets; `alm4d` commands edit and validate configuration and manage values and plans. Managed environments aren't required for target deployment; approvals use Azure DevOps environment controls or GitHub environment reviewers where the plan supports them, with manual gate tags recording stage order rather than independent approval. **PREVIEW** Environment Analysis adds a read-only comparison before deployment and may be incomplete or incorrect.

ALM4Dataverse is an opinionated framework, not a managed service. Your team still owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades. Weigh [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) before adopting it; [tools and building blocks](tools-and-building-blocks.md) catalogues the tasks, actions and CLIs it composes. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) covers route alternatives and simpler cases.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes are compared only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide, and what you'd extend or build to match ALM4Dataverse. See [tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse you would build and maintain branch-to-environment mapping, generated callers and configuration validation; build-once numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered data, Fabric, infrastructure, SharePoint and hook steps; drift comparison and evidence reporting; and setup and upgrade tooling for shared templates, callers and pinned tools. You also own provider plan limits, tenant boundary design and who maintains each script, connection and credential.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflows and actions, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates where GitHub can't enforce reviewers; and setup and upgrade tooling for your workflows and pinned actions. Confirm plan limits, tenant boundaries and ownership of each workflow, script, secret and credential before promising an approval gate.

## References and implementation resources

**Provider controls and platform context**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing) and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — capabilities and licence requirements.

**ALM4Dataverse and provider setup**

- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) — what the primary route automates, what your team owns, and the setup entry points.
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) — supported tenants, clouds and provider plan limits.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider differences, free versus paid runner, approval and storage limits, and their effect on setup.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — provider tasks, actions, CLIs and community tools.

## Related reading

- [Why ALM4Dataverse, and how alternatives compare](approach-comparison.md) — capabilities, operating characteristics, fit, strengths, and limitations.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Standard ALM4Dataverse implementation setup](implementation-setup.md) — shared ALM4Dataverse baseline and capability and extension comparison for custom provider routes.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider differences, free versus paid runner, approval and storage limits.
- [Power Platform ALM principles and assessment](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environment roles and topology](environment-topology.md) — environment topology and solution segmentation that shape approach fit.
- [Source control and repository structure](repository-structure.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform ALM anti-patterns](anti-patterns.md) — common shortcuts that undermine delivery controls and how to fix them.
