---
description: "How to choose Power Platform environment roles, shared or isolated development, governance and topology that keep delivery safe with ALM4Dataverse."
---

# Power Platform environments, roles and topology

An environment is a container for apps, flows, data and connections, bound to one tenant and region and holding at most one Dataverse database. Apps use only their environment's data sources, so isolation is the foundation of ALM, and each environment needs its own access, identities and monitoring. Microsoft's [environment strategy guidance](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) recommends at least separate development, test and production environments.

Get the topology right and the rest of your ALM design gets simpler. Get it wrong and you'll spend release nights working out which environment is allowed to talk to which, who can edit production and where your backups actually live. Three decisions shape most Power Platform releases: which environments exist and what each is for, how customisations are divided into Dataverse solutions, and how branches and promotion move a change to production. They belong together, but they are easier to reason about one at a time. This page covers the first decision: environment roles, boundaries, governance and the fit of each option. [Designing Power Platform solutions and branching models](solutions-and-branching.md) covers solution boundaries, the solution artefact and branching models. The [approaches compared](approach-comparison.md) page explains why Power Platform Pipelines and manual export and import do not fit enterprise ALM.

![Power Platform delivery path from development through validation, UAT and pre-production to production, with shared platform controls for managed environments, environment groups, backups, regions and tenants alongside](assets/diagrams/environment-topology.svg)

*Figure 1. A typical path promotes one build from development through validation, UAT and pre-production to production, with shared platform controls alongside.*

## Environment roles and types

Most teams need a small set of recognisable roles. The names don't matter much; what matters is that everyone knows what each environment is for and what is never allowed to happen there.

| Environment role | Typical type | Purpose and access | ALM notes |
| --- | --- | --- | --- |
| Branch development | Sandbox or managed developer | Builders create one branch or feature | One per active branch or shared; never a release target |
| Build validation | Sandbox | Automation verifies import and upgrade | Updated in place without reset; disposable |
| Test and UAT | Sandbox | Testers and business users verify deployment and requirements | Managed builds; non-production data; sign-off names a build identity |
| Pre-production | Sandbox or production-like | Final checks with production-like configuration and integrations | Matches production state before release; no development |
| Production | Production | Live service for end users and automation | Approved managed builds only; block direct edits |
| Default | Default | Shared space for personal productivity | Not a delivery target; no manual backups |

### Default, developer and team environments

The default environment is shared by every tenant user, and new users join its Environment Maker role. It suits personal productivity and is unsuitable for controlled delivery. Administrators can restrict creation and use [environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing) to send makers to personal developer environments, and Microsoft recommends [securing the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment).

Developer and team environments are changing. At the time of writing (December 2026), unmanaged developer environments are deprecated: creation ends 15 November 2026, suspension starts 15 December 2026, and deletion begins 15 January 2027 with a 28-day recovery window. Only managed developer environments remain, one per user, and the Developer Plan doesn't include managed environments when users run assets. Dataverse for Teams environments are also deprecated: creation ends 15 November 2026, suspension begins 15 September 2027 and deletion from 30 October 2027. See [important changes](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) and [Dataverse for Teams environments](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment).

## Tenant, region and cloud boundaries

Environments belong to one tenant and region; data, apps, connections and gateways stay in that region. See the [regions overview](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview) and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions).

Service updates roll out through geographic stations in sequence, so environments can briefly run different versions. Microsoft warns that a solution can't reliably be imported into an environment older than the one it was exported from, so keep development in the same or an earlier station than production.

ALM4Dataverse on Azure DevOps requires the setup account, organisation and Dataverse environments in the same Entra tenant and targets the commercial public cloud for setup, with other clouds available through cloud selection ([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)). For tenants or clouds outside that scope, a custom Azure DevOps pipeline or GitHub Actions workflow would need its own identity and permission design to reach them, with the team owning that configuration and its security review.

## Managed environments and licensing

Managed environments are premium governance capabilities enabled on production, sandbox, trial or developer environments, including environment groups, sharing limits, usage insights, data policies, solution checker and extended backup retention. See the [managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview).

They create licensing obligations. Licences such as Power Apps Premium, Power Automate Premium, Copilot Studio, Power Pages, qualifying Dynamics 365 licences and certain pay-as-you-go meters include managed environments. Every active user running an app or cloud flow there needs a licence, and Microsoft has announced that from February 2027 users without one will be blocked from opening apps after notification stages. Review the [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing).

Managed environments are required for some platform-native features, including Dataverse Git integration; check current Microsoft requirements before choosing them. Environment groups add policy rules such as sharing limits and solution-checker enforcement, and only managed environments can join a group. See [environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups).

> [!WARNING]
> **Managed status and licensing affect deployment choices.** Confirm managed environment licensing, enforcement dates and environment-group rules before choosing managed-only promotion or a feature that requires managed targets.

## Shared and isolated development environments

Treat each development environment as belonging to one branch at a time. A shared development environment per branch or team has the lowest overhead, but concurrent edits can overwrite each other and exports include all current changes. An environment per branch or feature isolates work and can be short-lived and recreated from source, at the cost of more environments, provisioning, target configuration and cleanup. Microsoft's [team development guidance](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) recommends developer isolation with the active solution unmanaged and dependencies managed. Many teams start shared and move to isolated environments as concurrency grows; I'd move sooner if two makers are regularly overwriting each other.

If an environment must be shared between streams, reserve it explicitly for one branch at a time and serialise exports, imports and validation runs. Parallel streams need separate environments, not a queue for the same one. [Designing Power Platform solutions and branching models](solutions-and-branching.md) compares the common branch models, pairs them with development environments and explains how changes merge.

## Environment lifecycle, recreation and recovery

- **Creation.** Enabling Dynamics 365 apps is a provisioning-time decision that can't be changed later; choose name, type, region, security group and database deliberately ([Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment)).
- **Backups and restore.** System backups default to seven days; production managed environments can extend this to 28 days. Manual backups are unavailable for the default environment. Restores stay in the same region, target a sandbox or developer environment (switch production to sandbox and back for a production restore), and match the managed property ([Back up and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments)).
- **Reset, copy and delete.** Reset permanently deletes and reprovisions a sandbox or developer environment ([Reset](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment)). Copy stays within the same tenant and region, never targets production, and may omit components outside solutions ([Copy](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment)). Deletion frees storage and blocks URL reuse for at least 24 hours ([Delete](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment)); pipeline configuration needs updating after reset or deletion.

Plan when branch environments are retired and when backups expire.

## Fit and boundaries for topology options

The table places ALM4Dataverse as the primary enterprise implementation route and frames the other options by their native capabilities and the extension work or trade-offs they bring.

| Option | Role | Strong fit | Boundary or extension burden |
| --- | --- | --- | --- |
| ALM4Dataverse | Primary implementation route | Teams on Azure DevOps or GitHub that want configuration-driven multi-solution releases with provider approvals and no managed-environment requirement | Immediate cross-tenant support, or teams that never want to maintain configuration and shared-code upgrades |
| Custom Azure DevOps pipeline | Alternative built on provider primitives | Native fit: teams already using Azure Repos or Azure Boards with CI/CD skills needing a topology, several solutions, data and assets that in-product tools don't cover | To match ALM4Dataverse you would build and maintain pipeline code, per-branch connections and target mapping, solution ordering and packaging, deployment settings, version checks, service connections, pinning, tokens and retries |
| Custom GitHub Actions workflow | Alternative built on provider primitives | Native fit: teams already using GitHub with CI/CD skills needing the same control through environments, reusable workflows and OIDC federation | To match ALM4Dataverse you would build and maintain workflow code, a dependency-ordered release manifest, per-branch environment mapping, settings and version checks, action pinning, secrets, runners and retries |
| Dataverse Git integration | Comparison context | Maker-heavy fusion teams on Azure DevOps or GitHub working in developer environments | Environments outside managed status where required, XML layouts or cross-tenant use; deployment and promotion still need pipelines |

The trade-off is always **control versus operating cost**. ALM4Dataverse moves much of the topology, solution ordering and promotion setup into shared configuration and code you upgrade, while a custom pipeline or workflow trades recurring configuration and upgrade work for code, identities and checks your team owns directly. Keep environment and solution design simple enough that your team can actually operate it.

## Scaling topology decisions across applications

When several applications and projects share a tenant, repeating topology decisions and delivery code in every repository adds avoidable cost. Many application repositories with copied pipelines create large divergent codebases, repeat provider and plugin upgrades and security fixes in each repository, and let environment inventory, access and approval evidence drift. ALM4Dataverse keeps each application repository thin: `alm-config.psd1` records its configuration, `solutions/` holds exported source, `assets/`, `data/` and `hooks/` hold application content, and small generated callers are pinned by `repository` and `ref` to one shared implementation. Platform and shared maintainers own the shared implementation and its deliberate upgrades, while application teams own their configuration, solution content and environment-specific decisions. See [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse connects to existing environments and doesn't create, copy or reset them ([glossary](glossary.md)). Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`; setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

Managed environments aren't required, which leaves managed licensing and environment-group decisions to you. Setup expects the setup account, organisation and Dataverse environments in the same Entra tenant and uses the commercial public cloud for setup, with other clouds reachable through cloud selection. See [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

Because ALM4Dataverse doesn't provision, copy or reset environments, your team still owns creating the environment roles in the table, recording each environment's type, region, managed status and security group, granting access, and retiring branch environments and expired backups.

## Capability and extension comparison

ALM4Dataverse is the guide's primary enterprise implementation route. The custom routes below are compared on the provider capabilities they supply natively for environment topology and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Pipelines environments, deployment stages and environment checks provide native target grouping, approvals and locks, and can use separate identities for different tenants or clouds. To match ALM4Dataverse, a custom pipeline would have to build and maintain a branch-to-target mapping across pipeline stages, an environment inventory covering type, region, managed status, security group and owners outside the pipeline definition, a dedicated build validation target so concurrent builds don't collide, and the identity and data-residency design for any cross-tenant or cross-cloud reach.

### Custom GitHub Actions workflow

GitHub environments, deployment branch policies and separate Entra application users provide native target grouping and deployment restrictions. To match ALM4Dataverse, a custom workflow would have to build and maintain branch or dispatch selection of the right environment without editing workflow files for each release, an environment inventory recording managed status, region, security group and owners, a dedicated validation target, and an identity and networking design for cross-tenant or cross-region delivery because GitHub environments alone don't solve data residency.

## References and implementation resources

### Environments, governance and lifecycle

- [Power Platform environments overview](https://learn.microsoft.com/en-us/power-platform/admin/environments-overview) - scope, tenant and region binding, environment roles and early release environments.
- [Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment) - creation options, database prerequisites and Dynamics 365 app constraints.
- [Control who can create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/control-environment-creation) - tenant creation settings including developer environments.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - environment separation, service update stations and solution import direction.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) - environment types, groups, routing and managed environments at scale.
- [Choose the region when setting up an environment](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview) and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions) - region rules, residency and placement.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview), [Enable managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-enable) and [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - capabilities, configuration and licence obligations.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) - grouping managed environments and enforcing published rules.
- [Environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing) and [Secure the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment) - personal developer environments and default environment governance.
- [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) and [About the Microsoft Dataverse for Teams environment](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment) - deprecation timelines for unmanaged developer environments and Dataverse for Teams.
- [Power Apps Developer Plan Guide](https://learn.microsoft.com/en-us/power-platform/developer/plan) - developer plan features and managed environment entitlement caveats.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Reset environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) and [Delete environment](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment) - lifecycle operations, retention and restrictions.
- [Licensing overview for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/pricing-billing-skus) - licensing model behind environment and managed environment decisions.

### Provider automation and branching

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - source-control integration scope, object format and code-first considerations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform CLI admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - automation commands for solutions and environment administration.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - status of the deprecated accelerator.
- [ALM4Dataverse provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the primary route supports and what stays with your team.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Principles, ownership and assessment for trustworthy delivery](principles.md) - the eleven principles and who owns each control.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) - solution boundaries, the solution artefact, branch models and merging.
- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git and how application repositories are laid out.
- [Power Platform ALM approaches compared](approach-comparison.md) - why the enterprise route is ALM4Dataverse and how the options differ.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) - thin application repositories pinned to one shared implementation.
- [Power Platform ALM anti-patterns](anti-patterns.md) - the shortcuts that undermine environment and release controls.
- [Power Platform builds, packages, and release artefacts](build-process.md) - how source becomes an immutable package.
- [Settings and secrets](settings-and-secrets.md) - deployment settings, connections and target values.
- [Power Platform ALM testing and validation](testing-validation.md) - validation targets, checks and release gates.
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md) - promotion, approvals and evidence.
- [Glossary](glossary.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
