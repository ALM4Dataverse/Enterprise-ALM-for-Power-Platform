---
description: "How to choose Power Platform environment roles, topology, lifecycle and licensing so development, test and production stay safely separated."
---

# Power Platform environment roles and topology

An environment is a container for apps, flows, data and connections, bound to one tenant and region and holding at most one Dataverse database. Apps use only their environment's data sources, so isolation is the foundation of ALM, and each environment needs its own access, identities and monitoring. Microsoft's [environment strategy guidance](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) recommends at least separate development, test and production environments.

Get the topology right and the rest of your ALM design gets simpler. Get it wrong and you'll spend release nights working out which environment is allowed to talk to which, who can edit production and where your backups actually live.

![Power Platform delivery path from development through validation, UAT and pre-production to production, with shared platform controls for managed environments, environment groups, backups, regions and tenants alongside](assets/diagrams/environment-topology.svg)

*Figure 1. A typical path promotes one build from development through validation, UAT and pre-production to production, with shared platform controls alongside.*

## Environment roles and topology

Most teams need a small set of recognisable roles. The names don't matter much; what matters is that everyone knows what each environment is for and what is never allowed to happen there.

| Environment role | Typical type | Purpose and access | ALM notes |
| --- | --- | --- | --- |
| Branch development | Sandbox or managed developer | Builders create one branch or feature | One per active branch or shared; never a release target |
| Build validation | Sandbox | Automation verifies import and upgrade | Updated in place without reset; disposable |
| Test and UAT | Sandbox | Testers and business users verify deployment and requirements | Managed builds; non-production data; sign-off names a build identity |
| Pre-production | Sandbox or production-like | Final checks with production-like configuration and integrations | Matches production state before release; no development |
| Production | Production | Live service for end users and automation | Approved managed builds only; block maker edits |
| Pipelines host | Production or dedicated | Stores Power Platform Pipelines configuration, runs and artefacts | Not a development or target environment |
| Default | Default | Shared space for personal productivity | Not a delivery target; no manual backups |

### Default, developer and team environments

The default environment is shared by every tenant user, and new users join its Environment Maker role. It suits personal productivity and is unsuitable for controlled delivery. Administrators can restrict creation and use [environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing) to send makers to personal developer environments, and Microsoft recommends [securing the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment).

Developer and team environments are changing. At the time of writing (December 2026), unmanaged developer environments are deprecated: creation ends 15 November 2026, suspension starts 15 December 2026, and deletion begins 15 January 2027 with a 28-day recovery window. Only managed developer environments remain, one per user, and the Developer Plan doesn't include managed environments when users run assets. Dataverse for Teams environments are also deprecated: creation ends 15 November 2026, suspension begins 15 September 2027 and deletion from 30 October 2027. See [important changes](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) and [Dataverse for Teams environments](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment).

### Tenant, region and cloud boundaries

Environments belong to one tenant and region; data, apps, connections and gateways stay in that region. See the [regions overview](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview) and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions).

Service updates roll out through geographic stations in sequence, so environments can briefly run different versions. Microsoft warns that a solution can't reliably be imported into an environment older than the one it was exported from, so keep development in the same or an earlier station than production.

Power Platform Pipelines can't deploy to another tenant and needs the host's cross-geo setting for deployment across regions. ALM4Dataverse on Azure DevOps requires the setup account, organisation and Dataverse environments in the same Entra tenant and targets the commercial public cloud for setup, with other clouds available through cloud selection ([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)). Custom pipelines can reach other tenants or clouds when identities and permissions allow, with the team owning that configuration and its security review.

### Managed environments and licensing

Managed environments are premium governance capabilities enabled on production, sandbox, trial or developer environments, including environment groups, sharing limits, usage insights, data policies, solution checker, extended backup retention and in-product pipelines. See the [managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview).

They create licensing obligations. Licences such as Power Apps Premium, Power Automate Premium, Copilot Studio, Power Pages, qualifying Dynamics 365 licences and certain pay-as-you-go meters include managed environments. Every active user running an app or cloud flow there needs a licence, and Microsoft has announced that from February 2027 users without one will be blocked from opening apps after notification stages. Review the [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing).

Power Platform Pipelines requires every target to be managed. Enforcement began rolling out in October 2026 with a 30-day grace period per target and a one-time 30-day extension after acknowledgement, after which deployments are blocked until an administrator enables managed environments or automatic conversion. Copy and restore also require source and destination to have the same managed property. See the [admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) and [environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups); only managed environments can join groups, each belongs to one group, and published rules lock settings without per-environment exceptions.

> [!WARNING]
> **Managed status and licensing affect deployment choices.** Confirm managed environment licensing, enforcement dates and environment-group rules before choosing Power Platform Pipelines or managed-only promotion.

### Shared and isolated development environments

Treat each development environment as belonging to one branch at a time. A shared development environment per branch or team has the lowest overhead, but concurrent edits can overwrite each other and exports include all current changes. An environment per branch or feature isolates work and can be short-lived and recreated from source, at the cost of more environments, provisioning, target configuration and cleanup. Microsoft's [team development guidance](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) recommends developer isolation with the active solution unmanaged and dependencies managed. Many teams start shared and move to isolated environments as concurrency grows; I'd move sooner if two makers are regularly overwriting each other.

If an environment must be shared between streams, reserve it explicitly for one branch at a time and serialise exports, imports and validation runs. Parallel streams need separate environments, not a queue for the same one. [Branching strategies and environments](branching-strategies.md) compares the common branch models, pairs them with development environments and explains how changes merge.

### Environment lifecycle, recreation and recovery

- **Creation.** Enabling Dynamics 365 apps is a provisioning-time decision that can't be changed later; choose name, type, region, security group and database deliberately ([Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment)).
- **Backups and restore.** System backups default to seven days; production managed environments can extend this to 28 days. Manual backups are unavailable for the default environment. Restores stay in the same region, target a sandbox or developer environment (switch production to sandbox and back for a production restore), and match the managed property ([Back up and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments)).
- **Reset, copy and delete.** Reset permanently deletes and reprovisions a sandbox or developer environment ([Reset](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment)). Copy stays within the same tenant and region, never targets production, and may omit components outside solutions ([Copy](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment)). Deletion frees storage and blocks URL reuse for at least 24 hours ([Delete](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment)); pipeline configuration needs updating after reset or deletion.

Plan when branch environments are retired and when backups expire.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse connects to existing environments and doesn't create, copy or reset them ([glossary](glossary.md#environments-solutions-and-branching)). Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

    Deployment uses existing environments listed with their credentials and target settings, installs managed packages by default, and allows `deployUnmanaged` per solution. IMPORT uses unmanaged packages, builds deploy by identity, and optional build validation updates a shared environment in place. Managed environments aren't required, which leaves managed licensing and environment-group decisions to you. Setup expects the setup account, organisation and Dataverse environments in the same Entra tenant and uses the commercial public cloud for setup, with other clouds reachable through cloud selection. See [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Model each target as an Azure Pipelines environment with its own Power Platform service connection, variable group and approval checks. Development is used by EXPORT and BUILD validation; test and production are deployment targets with separate environments and identities. Keep a dedicated build-validation environment so concurrent builds don't collide, and don't create a Power Platform Pipelines host just to use Azure Pipelines.

    Use one pipeline per branch or a template whose stages are conditional on the source branch. For cross-tenant or cross-cloud designs, create separate service connections and variable groups with explicit identities and data-residency review; don't share production secrets across tenants. Record environment type, region, managed status and security group outside the YAML and check them before promoting.

=== "Custom GitHub Actions workflow"

    Model each target as a GitHub environment with its own URL variable, connection references, secrets, required reviewers and deployment branch policy. Development, a dedicated validation target, test and production need separate environments and separate Entra application users; workflows select the environment by branch or explicit dispatch input rather than by editing YAML for each release.

    Use `environment:` on deployment jobs so protection rules and secrets apply automatically, and use `concurrency` groups to prevent overlapping deployments to the same environment. Cross-tenant or cross-region delivery needs a deliberate identity and networking design; GitHub environments alone don't solve data residency. Record managed status, region, security group and owners in an environment inventory.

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

### Pipelines and hosted deployment topology

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - host and stage model, managed targets, solution limits, region and tenant constraints, approvals and redeployment.
- [Set up pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) and [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) - configuration steps and host details.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) - deployment visibility, retries and managed environment enforcement for pipeline targets.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) - region settings and artefact redeployment.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Core principles for trustworthy delivery](core-principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
