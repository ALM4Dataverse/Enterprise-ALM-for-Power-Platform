---
description: "Decide which Power Platform ALM approach fits your team: shared responsibilities, platform limits, hybrid patterns, a decision path, and migration exits."
---

# Choosing a Power Platform ALM approach

Choosing an approach isn't about picking a winner from a feature list. Platform requirements often decide more than preference, and the way your team works decides most of the rest. This page covers the parts of that decision that don't depend on a feature matrix: what every approach has to answer, where platform boundaries push back, how teams mix paths, a decision path with a checklist and how to leave an approach later. For the comparison of the approaches themselves, see [Power Platform ALM approaches compared](approach-comparison.md); for the short version, start at the [approaches hub](approaches.md). The implementation tabs in each chapter cover the three enterprise routes: ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows. Power Platform Pipelines, manual delivery and Dataverse Git integration are comparison context in this decision, not a fourth implementation route.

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

The approaches differ in how much the platform gives you, how much the Git provider owns and how much your team has to build. Look at the whole list, not one feature such as whether a YAML file exists.

## Platform requirements and boundaries

Platform requirements, not personal preference, often decide which approach fits. Check current Microsoft documentation before you finalise a choice, because licensing, enforcement, and preview status change. The Power Platform Pipelines and Dataverse Git integration rows below are comparison context for ruling options in or out; the three implementation routes covered in depth are ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows.

| Boundary | Official requirement or behaviour | Consequence for the decision |
| --- | --- | --- |
| Managed targets for Power Platform Pipelines | All pipeline targets must be managed environments, which require premium use rights. Host and development environments need not be managed. | Budget for managed licensing and admin work. Enforcement began rolling out in October 2026: each unmanaged target gets a 30-day grace period from its first deployment and one 30-day extension after acknowledgement before deployments are blocked. |
| Managed environments for Git integration | The Git integration FAQs list managed environments as a prerequisite for connected development and target environments and all users in the environment. | Not an escape from managed licensing; confirm coverage for every bound environment. |
| Power Platform Pipelines scope | Deploys solutions plus connection references and environment variables, not table records. One solution per deployment; no unmanaged; default import upgrades without overwriting customisations. | Do not use Power Platform Pipelines for multi-solution bundles, configuration data, custom packaging, or packaged hooks. |
| Hosts and stages | All participating environments need Dataverse databases. Platform-host personal pipelines support three environments, cannot be shared or extended, and cannot target default or Teams environments. Custom hosts recommend a dedicated production environment and support up to seven stages, sharing, and extensions; one environment per host. Deleting a host deletes pipelines and run data. | Platform host suits lightweight personal flows; governed delivery needs a custom host and its lifecycle. |
| Cross-tenant and region | Power Platform Pipelines cannot deploy across tenants; cross-region within a tenant needs the cross-geo setting. Git integration does not support cross-tenant scenarios and requires consent when an Azure DevOps environment and repository are in different geographies. | Cross-tenant ALM needs a custom provider-based or manual design with explicit identities and data-residency review. |
| Extensions and approvals | Power Platform Pipelines approvals, delegation, and gates use gated extensions and cloud flows; extension features roll out by region and custom hosts may need package updates. Personal pipelines cannot be extended. Stage-owner delegated deployments cannot use OAuth connection references. | Treat governance as a configuration project and test flows, ownership, and connections. Updating connection references without an existing target value and custom deployment settings for stage-owner delegation need workarounds. |
| Provider plans, deprecated and preview tools | Azure DevOps includes environment approvals; GitHub private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. ALM Accelerator is deprecated; Power BI dashboards and datasets for Power Platform Pipelines are preview and unsupported. | Approval design and cost depend on the provider plan; gate tags or extra minutes do not add missing GitHub features. Avoid retired or preview controls in regulated paths. |

Implementation details matter too. Power Platform Pipelines centres on one development environment per solution, so isolated per-developer environments fit worse than Git branching. Service-principal delegation needs enterprise-application ownership, Deployment Pipeline Administrator in the host and System Administrator in targets; review those privileges periodically. ALM4Dataverse on Azure DevOps expects the setup account, organisation and Dataverse environments to share an Entra tenant and targets the commercial public cloud for setup, with other clouds available through cloud selection ([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)); GitHub Actions workflows also rely on plan environments. Cross-tenant delivery is a custom design with per-tenant identities, explicit authorisation and residency review.

Official sources for these boundaries include the [Power Platform Pipelines overview](https://learn.microsoft.com/en-us/power-platform/alm/pipelines), [platform host prerequisites](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines), [custom host prerequisites](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines), [admin deployment settings](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs), [delegated deployments](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup), [extensions](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines), and the [ALM Accelerator notice](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview).

## Hybrid and coexistence patterns

Most organisations don't replace every process at once. Different application classes can use different approaches if each solution and environment has one release owner and deployment history. Figure 1 shows common routing patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom provider pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

*Figure 1. Coexistence routing separates platform-native, repository-based and manual delivery, converging on one release path per solution and environment.*

> [!TIP]
> **Document the hand-off between paths.** Different application classes can use
> different approaches, but each solution and environment still needs one release owner,
> one deployment history and one source of truth.

Several patterns work well:

- **Built-in Git integration for source plus a provider pipeline for release.** Makers commit and pull in Power Apps; Azure DevOps or GitHub validates, packages, and approves. Confirm YAML support and managed-environment coverage.
- **Power Platform Pipelines only as comparison context for simple apps; a custom pipeline or ALM4Dataverse for enterprise delivery.** Assign each solution one path. Never deploy one solution through two pipelines to production; histories, approvals and source of truth conflict.
- **Manual intake for prototypes.** Allow manual moves while an app proves value, with a named owner and trigger to adopt a controlled path before production data or users.
- **Shared platform services.** A central team owns identities, templates, shared automation versions, or reusable workflows; app teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials, and keep the old path for audit until retention expires.

Avoid one solution with two active deployment paths, which splits approvals and incident response, and keep elevated production import permissions only until the controlled path is proven.

## Choosing an approach with a decision path

Figure 2 gives you a first-pass decision tree. Use it to narrow your options, then check them against the platform boundaries and the decision checklist below.

![Decision path comparing manual delivery, Power Platform Pipelines, provider-native pipelines, custom pipelines, and ALM4Dataverse based on review needs, scope, provider capacity and ownership](assets/diagrams/approach-decision-path.svg)

*Figure 2. A first-pass decision tree routes work by review need, target management, release scope, provider capacity and appetite to operate custom or framework code.*

The tree treats built-in Dataverse Git integration as an optional source-capture layer beside Power Platform Pipelines or a custom pipeline. Without managed environments the Power Platform Pipelines branch is unavailable; Azure DevOps capacity still leaves the question of whether owning custom logic is worthwhile.

### Decision checklist

Record the answers below with the decision, and revisit them when licences, teams, or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides whether platform-native, provider or extension approvals fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Power Platform Pipelines and Dataverse Git integration depend on managed environments; provider plans govern approvals, runners, storage. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Power Platform Pipelines deploys one solution at a time; multi-solution ordering and external data, assets or hooks need a composite build. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags are not backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades, hooks, and maintenance decide sustainability; portable artefacts protect against lock-in. | Staffing, skills, upgrade process, exit plan. |

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist, and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Manual export and import | Solution zips and hand-made Git commits | Source history, packaging, environment settings, approvals, evidence |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, provider policies if migrating, hooks and data steps absent from source |
| Power Platform Pipelines | Exported solution artefacts and run records from host history | Git source if absent, packaging, data and hooks, provider approvals; pipeline definitions are host configuration |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Provider-specific workflow logic, connections, secrets, and protections when changing providers; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated callers, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Freeze the old path and remove its credentials once the new path has proved repeatable through a repeated deployment and a recovery exercise. Update the documentation and training in the same change so makers don't keep reaching for a retired button or connection.

> [!WARNING]
> **Do not retire the old path until the replacement is proven.** Keep audit access and
> artefacts through the agreed retention period, and remove old credentials only after a
> repeated deployment and recovery check succeed.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [standard ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline); for this page: ALM4Dataverse fits the repository-based branch of this decision when a team uses Azure DevOps or GitHub and wants a shared, configuration-driven implementation of multi-solution releases with data, assets, hooks and provider approvals without managed targets. The baseline's `alm-config.psd1` and generated callers mean the team doesn't have to build every packaging and ordering step from scratch.

    It is an opinionated framework, not a managed service. The team still owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades, and should weigh [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) choices and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) before adopting it. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) explains where Power Platform Pipelines or a hand-built pipeline would suit you better.

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline); for this page: translate the decision into branch-mapped Azure DevOps pipelines that keep the YAML and stage templates in your own repository and treat them as a tested product. Check provider plan limits, tenant boundaries and who will maintain each script, connection and credential.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline); for this page: keep workflows, reusable workflows and composite actions in source and treat them as production code. GitHub environment reviewers generally need a plan that supports them; confirm that before promising an approval gate, and remember that a GitHub reviewer isn't a substitute for a separate deployment identity. Check plan limits, tenant boundaries and who will maintain each workflow, script, secret and credential.

## References and implementation resources

**Platform requirements and host limits**

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, scope, hosting, and frequently asked questions.
- [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — three-environment limit, prerequisites, and limitations.
- [Configure pipelines using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — environment roles, up to seven stages, sharing, and security roles.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant deployment management and managed-environment enforcement.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, provider and tenant limits, and file size behaviour.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment prerequisites, sharing, and approval.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extensions, events, actions, and approval logic.
- [ALM Accelerator for Power Platform (Deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — retirement notice and historical options comparison.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — group rules and managed-environment capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — premium use rights and licensing requirements.

The companion pages carry the full reference lists for source formats, environment governance, provider controls and the three enterprise implementation routes.

## Related reading

- [Power Platform ALM approaches](approaches.md) — hub for the approach landscape, at-a-glance summary, and short guidance.
- [Power Platform ALM approaches compared](approach-comparison.md) — capabilities, operating characteristics, fit, strengths, and limitations.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md) — build-once, artefact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
