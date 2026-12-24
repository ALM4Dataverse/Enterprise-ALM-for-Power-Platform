---
description: "When a custom Power Platform ALM route is justified, how alternatives can coexist with ALM4Dataverse, and how to migrate between routes safely."
---

# Alternatives, coexistence and migration

ALM4Dataverse on Azure DevOps or GitHub Actions is the primary route this guide uses and recommends; [why ALM4Dataverse, and how alternatives compare](approach-comparison.md) sets out that case and the enterprise boundaries that rule out Power Platform Pipelines and manual export and import as enterprise delivery routes.

What sits around that decision matters: platform requirements that constrain any route, when a custom pipeline route is justified, how different routes coexist, and how to leave one without losing your application or its history.

## Platform requirements and boundaries

Platform requirements, not preference, often decide which enterprise route fits. Check current Microsoft documentation before you finalise a choice, because licensing, enforcement and preview status change. [Approaches compared](approach-comparison.md#where-power-platform-pipelines-and-manual-export-stop) explains when Power Platform Pipelines is enough. This chapter is for releases that have outgrown it.

For ALM4Dataverse and the custom pipeline alternatives, confirm:

- **Azure DevOps plan and controls.** Azure DevOps includes environment approvals and branch policies. Plan for agent capacity, storage, service connection permissions and who maintains the YAML; with ALM4Dataverse the shared implementation owns generated workflow and pipeline files and templates, while your team reviews configuration and Azure DevOps controls. Free private-project hosted jobs have a 60-minute ceiling, so long imports may need a paid parallel job or a secured self-hosted agent.
- **GitHub plan and controls.** Private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. Plan for runners, storage, environment protection and who maintains workflows and actions; with ALM4Dataverse your team reviews generated workflow and pipeline files, configuration and the shared pin. Where environment reviewers aren't available, manual gate tags record stage order rather than independent approval. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares plans, runners, approvals and storage costs.
- **Identity and tenant boundaries.** ALM4Dataverse on Azure DevOps expects the setup account, organisation and Dataverse environments to share an Entra tenant and targets the commercial public cloud for setup, with other clouds through cloud selection ([platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/)). Cross-tenant delivery is a custom design with per-tenant identities, explicit authorisation and residency review.
- **Managed environments where required.** ALM4Dataverse and the custom pipeline routes covered here don't require managed target environments; confirm managed-environment licensing only where another platform feature you use requires it. [Environment roles and topology](environment-topology.md) covers lifecycle, isolation and licensing.

## When a custom pipeline route is justified

A custom Azure DevOps pipeline or custom GitHub Actions workflow is a valid choice when you need a control or integration ALM4Dataverse doesn't provide and have the platform engineering capacity to own the ALM layer.

Typical justifications include compliance or approval semantics Azure DevOps or GitHub supports but the framework doesn't model, integration with an established engineering or change process, unusual data or infrastructure needs beyond built-in hooks, or a tenant, cloud or platform boundary outside ALM4Dataverse's tested scope.

It's an engineering product your team owns. To match ALM4Dataverse, you build and maintain branch-to-environment mapping and configuration validation, build-once package numbering and dependency ordering.

You also own manifests and dependency locks, target-settings rendering, connection, environment value, process owner and identity handling, ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety, drift comparison and evidence reporting, and setup and upgrade tooling for shared templates, generated workflow and pipeline files and pinned tools.

Platform plans, tenant boundary design and who maintains each script, connection and credential also stay with you.

![Decision path comparing manual delivery, Power Platform Pipelines, platform-native pipelines, custom pipelines, and ALM4Dataverse based on review needs, scope, platform capacity and ownership](assets/diagrams/approach-decision-path.svg)

*Figure 1. A first-pass decision tree routes work by review need, target management, release scope, platform capacity and appetite to operate custom or framework code.*

Use the tree to narrow options, then test them against the platform boundaries and checklist below. Built-in Dataverse Git integration is an optional source-capture layer.

### Decision checklist

Record the answers, and revisit them when licences, teams or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides which Azure DevOps or GitHub approval controls fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Platform plans govern approvals, runners and storage; confirm tenant boundaries and managed status. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Multi-solution ordering and external data, assets or hooks need a composite build and ordering. ALM4Dataverse supplies this from configuration; a custom pipeline leaves the team to build it. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags aren't backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades and maintenance decide sustainability; ALM4Dataverse shares one implementation, while custom pipelines multiply the code you own. | Staffing, skills, upgrade process, exit plan. |

## Hybrid and coexistence patterns

Most organisations don't replace every process at once. Different application classes can use different enterprise routes if each solution and environment has one release owner and deployment history. Figure 2 shows common routing patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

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

## If you sell the solution

This guide assumes you own the environments you deploy to. If you publish to Microsoft Marketplace (formerly AppSource) or ship to customers, the release changes in ways it doesn't cover fully:

- customers choose when to upgrade, so you'll support several versions at once and must test upgrades from each of them;
- you can't fix a customer's environment by hand, so removals, migrations and defaults have to work unattended;
- managed properties decide what customers may change, and loosening them later is easier than tightening them;
- Microsoft expects a [Marketplace package](https://learn.microsoft.com/en-us/power-platform/developer/marketplace/create-package-app) built around Package Deployer, along with its certification checks.

Source control, repeatable builds and upgrade rehearsal still apply. The approval and environment chapters mostly don't, because the last mile belongs to somebody else. ALM4Dataverse's Package Deployer output is **PREVIEW** and isn't a Marketplace submission.

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, Git platform policies if migrating, hooks and data steps absent from source |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Platform-specific workflow logic, the ALM layer you built, connections, secrets, and protections when changing platforms; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated workflow and pipeline files, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Prove the new path twice in a representative target and rehearse recovery. At cutover, disable the old triggers and revoke the old production grants before enabling the replacement. Check that only the new path can write. Update documentation and training so makers don't keep reaching for a retired button or connection.

> [!WARNING]
> **Do not retire the old path until the replacement is proven.** Keep audit access and
> artefacts through the agreed retention period, and remove old credentials only after a
> repeated deployment and recovery check succeed.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Set up one application in preview first](https://alm4dataverse.github.io/stable/setup/automated-setup/). Pin a release tag for the trial and freeze the old path for that application. Widen the trial after one repeat deployment and one recovery exercise.

## Implementing this in your own Azure DevOps or GitHub pipelines

Pilot the replacement on one application. In Azure DevOps, restrict its service connection to the pilot pipeline and test the new environment checks. In GitHub, review deployment branch rules and the cloud trust assigned to the replacement workflow.

Compare the resulting build identity, settings, duration and recovery evidence with the old process. At handover, verify the retired pipeline can't deploy even if somebody reruns an earlier job. Keep its history readable for the retention period.

## References and implementation resources

**Platform controls and platform context**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing) and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — capabilities and licence requirements.

**ALM4Dataverse and platform setup**

- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) — what the primary route automates, what your team owns, and the setup entry points.
- [Platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/) and [platform pricing and limits](https://alm4dataverse.github.io/stable/setup/platform-pricing-and-limits/) - supported tenants, clouds and platform plan limits.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — platform differences, free versus paid runner, approval and storage limits, and their effect on setup.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — platform tasks, actions, CLIs and community tools.

## Related reading

- [Why ALM4Dataverse, and how alternatives compare](approach-comparison.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Assessing an existing Power Platform ALM process](assessing-an-existing-process.md)
