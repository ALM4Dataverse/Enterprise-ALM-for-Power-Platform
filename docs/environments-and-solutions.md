---
description: "How to design Power Platform environments, split and layer Dataverse solutions, and choose a branching and promotion model that fits your team."
---

# Power Platform environments, solutions, and branching models

Three decisions shape most Power Platform releases: which environments exist and what each
is for, how customizations are divided into Dataverse solutions, and how branches and
promotion move a change to production. Made together, they produce a release path that is
easy to reason about. Made separately, they create unexplained solution layers, import
dependency errors, overwriting between developers and a production environment nobody can
confidently rebuild.

![Power Platform environment topology showing tenant boundary, branch development environments, validation, test, UAT, pre-production, production, and a pipelines host](assets/diagrams/environment-topology.svg)

*Figure 1. A typical topology separates development, validation, testing, approval and production, with a pipelines host outside the release path.*

## Environment roles and topology

An environment is a container for apps, flows, data and connections, bound to one tenant
and region and holding at most one Dataverse database. Apps use only their environment's
data sources, so isolation is the foundation of ALM and each environment needs its own
access, identities and monitoring. Microsoft's
[environment strategy guidance](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm)
recommends at least separate development, test and production environments.

| Environment role | Typical type | Purpose and access | ALM notes |
| --- | --- | --- | --- |
| Branch development | Sandbox or managed developer | Builders create one branch or feature | One per active branch or shared; never a release target |
| Build validation | Sandbox | Automation verifies import and upgrade | Updated in place without reset; disposable |
| Test and UAT | Sandbox | Testers and business users verify deployment and requirements | Managed builds; non-production data; sign-off names a build identity |
| Pre-production | Sandbox or production-like | Final checks with production-like configuration and integrations | Matches production state before release; no development |
| Production | Production | Live service for end users and automation | Approved managed builds only; block maker edits |
| Pipelines host | Production or dedicated | Stores Power Platform Pipelines configuration, runs and artifacts | Not a development or target environment |
| Default | Default | Shared space for personal productivity | Not a delivery target; no manual backups |

### Default, developer and team environments

The default environment is shared by every tenant user, and new users join its Environment
Maker role. It suits personal productivity and is unsuitable for controlled delivery;
administrators can restrict creation and use
[environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing)
to send makers to personal developer environments, and Microsoft recommends
[securing the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment).

Developer and team environments are changing. At the time of writing (December 2026),
unmanaged developer environments are deprecated: creation ends 15 November 2026,
suspension starts 15 December 2026, and deletion begins 15 January 2027 with a 28-day
recovery window. Only managed developer environments remain, one per user, and the
Developer Plan does not include managed environments when users run assets. Dataverse for
Teams environments are also deprecated: creation ends 15 November 2026, suspension begins
15 September 2027 and deletion from 30 October 2027. See
[important changes](https://learn.microsoft.com/en-us/power-platform/important-changes-coming)
and [Dataverse for Teams environments](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment).

### Tenant, region and cloud boundaries

Environments belong to one tenant and region; data, apps, connections and gateways stay in
that region. See the
[regions overview](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview)
and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions).
Service updates roll out through geographic stations in sequence, so environments can
briefly run different versions; Microsoft warns that a solution cannot reliably be imported
into an environment older than the one it was exported from, so keep development in the
same or an earlier station than production.

Power Platform Pipelines cannot deploy to another tenant and needs the host's cross-geo
setting for deployment across regions. ALM4Dataverse on Azure DevOps requires the setup
account, organization and Dataverse environments in the same Entra tenant and targets the
commercial public cloud for setup, with other clouds available through cloud selection
([provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)). Custom pipelines can reach
other tenants or clouds when identities and permissions allow, with the team owning that
configuration and its security review.

### Managed environments and licensing

Managed environments are premium governance capabilities enabled on production, sandbox,
trial or developer environments, including environment groups, sharing limits, usage
insights, data policies, solution checker, extended backup retention and in-product
pipelines. See the
[managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview).

They create licensing obligations. Licenses such as Power Apps Premium, Power Automate
Premium, Copilot Studio, Power Pages, qualifying Dynamics 365 licenses and certain
pay-as-you-go meters include managed environments. Every active user running an app or
cloud flow there needs a license, and Microsoft has announced that from February 2027 users
without one will be blocked from opening apps after notification stages. Review the
[licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing).

Power Platform Pipelines requires every target to be managed; enforcement began rolling out
in October 2026 with a 30-day grace period per target and a one-time 30-day extension after
acknowledgement, after which deployments are blocked until an administrator enables managed
environments or automatic conversion. Copy and restore also require source and destination
to have the same managed property. See the
[admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub)
and [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups);
only managed environments can join groups, each belongs to one group, and published rules
lock settings without per-environment exceptions.

> [!WARNING]
> **Managed status and licensing affect deployment choices.** Confirm managed environment
> licensing, enforcement dates and environment-group rules before choosing Power Platform
> Pipelines or managed-only promotion.

### Shared and isolated development environments

A shared development environment per branch or team has the lowest overhead, but concurrent
edits can overwrite each other and exports include all current changes. An environment per
branch or per developer or feature isolates work and can be short-lived and recreated from
source, at the cost of more environments, provisioning and cleanup. Microsoft's
[team development guidance](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm)
recommends developer isolation with the active solution unmanaged and dependencies managed;
many teams start shared and move to isolated environments as concurrency grows.

### Environment lifecycle, recreation and recovery

- **Creation.** Enabling Dynamics 365 apps is a provisioning-time decision that cannot be
  changed later; choose name, type, region, security group and database deliberately
  ([Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment)).
- **Backups and restore.** System backups default to seven days; production managed
  environments can extend this to 28 days. Manual backups are unavailable for the default
  environment. Restores stay in the same region, target a sandbox or developer environment
  (switch production to sandbox and back for a production restore), and match the managed
  property ([Back up and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments)).
- **Reset, copy and delete.** Reset permanently deletes and reprovisions a sandbox or
  developer environment ([Reset](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment)).
  Copy stays within the same tenant and region, never targets production, and may omit
  components outside solutions
  ([Copy](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment)).
  Deletion frees storage and blocks URL reuse for at least 24 hours
  ([Delete](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment));
  pipeline configuration needs updating after reset or deletion.

Plan when branch environments are retired and when backups expire.

## Designing solutions for deployment

A Dataverse solution is the transport unit for components such as tables, columns, forms,
views, apps, flows, web resources, plug-ins and security roles. Solutions do not contain
business records, though deployment tooling can add selected configuration data.

### Managed and unmanaged solutions

Development uses unmanaged solutions so makers can edit them; downstream environments
should receive managed solutions built from source. All unmanaged customizations share one
unmanaged layer, while managed solutions occupy ordered layers with the last installed or
upgraded on top. For most component types the top layer wins; model-driven apps, forms and
site maps use merge rules. See
[Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm).

| Action on a managed solution | Effect | Limits |
| --- | --- | --- |
| Update | Applies changes to the existing solution | Cannot remove components; patches are layered and generally not recommended |
| Upgrade | Installs a new managed layer and rolls up patches | Deletes components absent from the upgrade; can be staged |
| Patch | Incremental changes to a parent solution | Layered on the parent; cannot delete components |
| Uninstall | Removes customizations and extensions | Deletes data in custom tables or columns belonging to the solution |

You cannot import a managed solution into the environment containing its originating
unmanaged solution, so managed validation needs a separate target. Deleting an unmanaged
solution removes only its container. See
[Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm)
and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).

### Publisher, prefix and ownership

Every solution has a publisher that owns its components. Create a meaningful custom
publisher and prefix before creating metadata. Once a component enters a managed
environment through a publisher, that publisher cannot be changed in place; moving
components between publishers usually requires deleting and recreating them, risking data
loss. One publisher across the application keeps layering flexible. If publishers coexist,
avoid extending each other's components in both directions, which creates a circular
dependency where neither solution can be uninstalled. See
[Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm).

### Splitting or combining solutions

Microsoft's [Organize your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions)
guidance describes three strategies.

| Strategy | Advantages | Disadvantages | Fits when |
| --- | --- | --- | --- |
| Single solution | Simple setup and deployment; easy to audit; fewer cross-solution dependencies | Larger imports; later modularization takes effort; shared environments risk overwrites | Small to medium apps, one team, no planned split |
| Multiple solutions in one environment | Functional areas built independently with a simple environment model | Dependency and layering conflicts; unmanaged edits affect the whole environment | Independent areas sharing no components |
| Multiple solutions with dedicated environments | Parallel teams, clear boundaries, smaller deployments, easier regression isolation | More environments, cost and dependency coordination | Large apps, multiple teams or partners, strict CI/CD |

When keeping multiple solutions in one environment, use one publisher, never include the
same unmanaged component in two solutions, keep all tables in one solution where practical
and avoid inter-solution dependencies. For modular architectures, deploy a managed base
solution into each app development environment, then build each app as an unmanaged layer
on top.

> [!IMPORTANT]
> **Keep one publisher and one source of truth per component.** Never include the same
> unmanaged component in two solutions. When modularizing, deploy the managed base first
> and layer each app's unmanaged changes on top in its own environment.

Table segmentation is the finer tool. When adding an existing system table, include only
the objects the solution changes; adding an unchanged view can layer over another
solution's customization and make it inactive. Do not use `Include all objects` unless the
table is new to the target; see
[Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm).

![Decision path for combining or splitting solutions by shared components, release cadence, ownership, compliance scope, dependencies and team isolation](assets/diagrams/solution-boundaries.svg)

### Dependencies, versioning and quality checks

Solutions depend on other solutions and on components inside them. A dependent solution
needs its base, and the base cannot be removed while a dependent remains; component
dependencies, such as a flow using a custom column, can exist without an explicit solution
dependency. Keep solutions in dependency order with foundational components first, and
avoid mutual dependencies. See
[dependency tracking](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components).

Solution versions are not build versions. A Dataverse solution has a four-part version that
export or build tooling such as ALM4Dataverse updates; a build artifact has its own identity
tied to a source commit and CI run. One release can contain solutions at different versions,
so record which build identity was deployed where; the
[Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/) describes ALM4Dataverse's records. Solution checker
analyses packages against Microsoft's rules and runs from Power Apps, PAC CLI or provider
pipelines, but it does not prove behavior. See
[solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker).

## Managing the solution artifact

A solution is both the unit of packaging and the unit of deployment state. Treating it as a release artifact means knowing which package kind is built, which version is installed where, and what Dataverse is expected to do when that package reaches a target.

### What travels inside a solution

A solution carries metadata and behavior, not the business data those components operate on:

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, charts, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages for downstream; keep unpacked source reviewable in Git |
| Plug-ins, custom controls and code assets | Yes, as components or mapped build output | Build from pinned source, sign where required, and map generated output into the package |
| Configuration and reference rows, attachments, notes | Schema only | Deliver through separate configuration data or integration tooling |
| Environment-specific values, secrets and connection IDs | No | Supply from provider settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy with the matching tool as ordered release steps |
| Security role definitions and column security profiles | Yes | Ship inside the solution; assign principals per environment separately |

### Install, update, or upgrade?

The target environment's installed solution state, not the pipeline's intent, decides whether deployment installs, updates, upgrades or skips a package. Make that decision explicit so reruns are idempotent and an upgrade is never mistaken for a rebuild.

| Target state | Decision | What deployment expects | Main risks and checks |
| --- | --- | --- | --- |
| Solution not installed | **Install** | First import creates the solution and its components | Missing dependencies, publisher mismatch, unmet prerequisites and configuration data that must follow the import. Test a managed install in a representative target. |
| Same solution version installed | **Skip** | A retry should leave the target unchanged | Different package content under the same version is not delivered. Bump the solution version and produce a new build identity whenever content changes. |
| Different version installed with the same major and minor | **Update** | Applies a compatible, typically additive change within the same version line | Updates are a poor way to remove components or change data shape. Confirm the package is additive and that no pending upgrade blocks it. |
| Different version installed with a different major or minor | **Upgrade** | Stages and applies a new managed layer; components omitted from the new package can be removed | Upgrade paths can delete components or data. Plan migrations that need both old and new schema, verify the rollback plan and treat downgrades as recovery rather than a normal deployment. |
| Pending upgrade already staged | **Resolve first** | Apply or deliberately remove the pending upgrade before another conflicting upgrade | Removing a pending upgrade can lose data. Do not stack conflicting upgrades or assume a retry is safe. |
| Unmanaged customization in the target | **Remediate** | Managed import may overwrite or conflict with unmanaged changes | Reconcile or remove the unmanaged layer rather than forcing an import over drift. |

A solution version and a build identity answer different questions. The solution version tells Dataverse how to compare the package with what is installed: install, update or upgrade. The build identity tells people and auditors which commit, pipeline run and pinned inputs produced the release. Record both together, and keep one immutable build for every release rather than rebuilding inside each environment.

> [!TIP]
> **Rehearse all three transitions.** Test a fresh install, an update from the currently deployed version and an upgrade from the previous major or minor line in a disposable target. The transition that fails most often is the upgrade with a schema or data migration, not the initial install.

**Prefer additive upgrades and explicit migrations.** Keep schema changes additive where practical, run data migrations while both old and new components exist, and verify the target after the upgrade applies. When an upgrade removes a table, column or component, test with production-like data first and record what data is intentionally removed or transformed.

**Keep recovery separate from deployment.** Retained older packages are useful for baselines and investigation, but an older solution package is not guaranteed to downgrade a target. Use a forward fix, a tested restore or a recreation plan for recovery; see [Approvals, promotion and recovery](approvals-recovery.md).

## Branching and promotion models

A branch model defines where work lives, how it is reviewed and what counts as releasable.
A promotion model defines how a reviewed artifact reaches environments. Merging code
decides what source is released; promoting a build decides which package reaches the next
environment. Confusing the two creates brittle processes.

![Branching and promotion model showing feature branches merging to main, immutable numbered builds tagged as releases, and one build promoted through test and production with environment settings](assets/diagrams/branching-promotion.svg)

*Figure 2. Branches organize review; numbered builds are promoted unchanged through environments with target-specific settings.*

Figure 2 shows source history on one track and artifact promotion on the other: one commit
produces one numbered build that moves through validation and approval instead of being
rebuilt per environment.

| Model | Review and hotfix | Watch out for |
| --- | --- | --- |
| Main only (trunk) | Pull requests optional; fix on `main`, build, promote | Weak review; unsuitable when changes need independent verification |
| Main and develop | Pull request and build validation; fix from `main` or `develop`, merge forward | Exporting to `main` bypasses the gate |
| Release branch or tag | Pull request and validation on the release line; fix on the branch, merge back | Multiple release lines need clear tag and artifact tracking |
| Feature branch per feature | Pull request and checks; fix from `main`, cherry-pick to a release line | Credentials per branch; stale branches and environments |

Avoid long-lived `dev`, `test` and `prod` environment branches: merging to deploy creates
false conflicts, skips checks and leaves production's source unclear. Trunk-based flow with
short-lived feature branches and optional release branches suits most teams; see
[Azure Repos branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops)
and [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow).

Promote the same build identity through environments. If test runs a build from a `test`
branch and production from a `prod` branch, the artifact tested is not the artifact
released. Every failure returns to development for a new build.

![Promotion states from develop through validate, test, UAT and pre-production to production, with rejection and failed-check paths back to develop](assets/diagrams/promotion-state-flow.svg)

Hotfixes should not need a separate unmanaged path. Branch from the released source or tag,
make the smallest fix, run the same validation, promote through expedited but explicit
approvals, and merge the fix back to the main line. If a stage is skipped, record who
approved the exception and why.

Map each branch to its build and environments deliberately; in a main and develop model,
`develop` exports feed integration and `main` builds feed production. Protect branches that
feed production with provider policies or rulesets, require reviews and validation, scope
credentials per environment, and treat pipeline definitions, hooks and shared templates as
privileged changes. Put approvals on downstream environments, not only on the source branch.

> [!TIP]
> **Protect the path, not just the branch.** Put approvals on downstream environments as
> well as branch protection, and require review for pipeline definitions, hooks and shared
> templates because they run with deployment credentials.

## How common approaches handle environments, solutions and branches

| Approach | Environment topology | Solution scope | Branching and promotion | Main constraints |
| --- | --- | --- | --- | --- |
| Manual export and import | Any topology an operator can reach | Any number, managed by hand | Team agreement; often hand-offs | Weak evidence, manual settings, no enforced review |
| Dataverse Git integration | Developer environments with Azure DevOps or GitHub | Syncs solutions and objects to a shared repository layout | Branches and pull requests; promotion handled by pipelines | Not a deployment engine; use in developer environments, not test or production |
| Power Platform Pipelines | Host plus stages; managed targets; cross-geo opt-in | One solution per deployment, one development environment per solution, managed only, no data | Sequential stages with validation and optional approvals | Managed target licensing and enforcement, no multi-solution or data deployment, no cross-tenant deployment |
| Custom Azure DevOps or GitHub pipelines | Any reachable topology you build | Any number of solutions in dependency order plus data and assets | Branch policies, PR validation, environment approvals, tags and artifact stores | Team owns pipeline code, pinning, secrets, retries and maintenance |
| ALM4Dataverse | Any configured topology; connects existing environments | Multiple solutions in dependency order; managed default, optional unmanaged | Main-only, main plus develop and feature branch models with branch-to-environment convention | Team owns branch policies, identities, retention, hooks and recovery |

### Manual export and import

Manual deployment fits any topology but collapses export, import and verification into one
person's hands, selects target values from memory and hands off files rather than
promoting a controlled step. It suits a small, low-change app.

### Dataverse Git integration

Git integration syncs unmanaged solutions between developer environments and Azure DevOps
or GitHub, letting makers commit, branch and sync in Power Apps. Teams typically pair it
with Power Platform Pipelines or provider pipelines for managed deployment. Its object
format stores shared objects once, and code-first assets need a build process that keeps
source authoritative. See the
[Git integration overview](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview).

### Power Platform Pipelines

Power Platform Pipelines links one development environment and managed target stages around
a host that stores configuration and artifacts. It exports once, validates connections and
variables, and deploys the same managed artifact sequentially with optional delegated
approvals. One solution uses one development environment, each deployment carries one
solution and no table data, unmanaged and cross-tenant deployment are unsupported, and
targets must be managed with enforcement rolling out from October 2026. See
[Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines).

### Custom Azure DevOps or GitHub pipelines

Custom pipelines place no inherent limit on topology, solution count or branching model.
Teams implement feature environments, dependency-ordered imports, managed and unmanaged
targets, data and validation with Build Tools, GitHub Actions and PAC CLI, and own branch
mapping, credentials, pinning, retries, partial-failure recovery and platform updates. See
the [custom pipeline reference map](custom-pipeline-reference.md).

### How ALM4Dataverse approaches this

ALM4Dataverse connects to existing environments and does not create, copy or reset them
([glossary](https://alm4dataverse.github.io/stable/concepts/glossary/#environments)). Branches map to development targets by
convention, such as `main` to `Dev-main` and `feature/<name>` to
`Dev-feature/<name>`, with credentials and target settings configured per branch in
advance. Setup supports the main-only, main and develop, and feature-branch patterns in
[branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/). Solutions are listed by unique
name in dependency order in the `solutions` array of `alm-config.psd1`; deployment installs
managed packages by default, allows `deployUnmanaged` per solution, and applies target
connections, environment values, process ownership and security assignments at deployment.
IMPORT uses unmanaged packages, builds deploy by identity, and optional build validation
updates a shared environment in place. Managed environments are not required. See the
[configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## References and custom-pipeline building blocks

### Environments, governance and lifecycle

- [Power Platform environments overview](https://learn.microsoft.com/en-us/power-platform/admin/environments-overview) — scope, tenant and region binding, environment roles and early release environments.
- [Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment) — creation options, database prerequisites and Dynamics 365 app constraints.
- [Control who can create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/control-environment-creation) — tenant creation settings including developer environments.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — environment separation, service update stations and solution import direction.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — environment types, groups, routing and managed environments at scale.
- [Choose the region when setting up an environment](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview) and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions) — region rules, residency and placement.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview), [Enable managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-enable) and [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — capabilities, configuration and license obligations.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) — grouping managed environments and enforcing published rules.
- [Environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing) and [Secure the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment) — personal developer environments and default environment governance.
- [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) and [About the Microsoft Dataverse for Teams environment](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment) — deprecation timelines for unmanaged developer environments and Dataverse for Teams.
- [Power Apps Developer Plan Guide](https://learn.microsoft.com/en-us/power-platform/developer/plan) — developer plan features and managed environment entitlement caveats.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Reset environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) and [Delete environment](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment) — lifecycle operations, retention and restrictions.
- [Licensing overview for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/pricing-billing-skus) — licensing model behind environment and managed environment decisions.

### Solutions, segmentation and dependencies

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, components, lifecycle actions, publishers and dependencies.
- [Solution layers and merge behavior](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed layers, the unmanaged layer and top-wins versus merge behavior.
- [Organize your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) — single solution, multiple solutions in one environment, and modular solutions with dedicated environments, including safety rules.
- [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) — including only changed table objects and avoiding unintended layers.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — converting downstream environments to managed solutions.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) — how component dependencies are recorded and inspected.
- [View and edit managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) — controlling downstream customization of managed components.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — static analysis of solution packages.
- [Create a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-solution), [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions), [Import solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions), [Update a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) — maker and admin solution operations.

### Pipelines, Git integration, provider automation and branching

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — host and stage model, single development environment, managed targets, solution limits, region and tenant constraints, approvals and redeployment.
- [Set up pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) and [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — configuration steps and host details.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — deployment visibility, retries and managed environment enforcement for pipeline targets.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) and [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — delegated deployment identities and gated extensions.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) — region settings and artifact redeployment.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — source-control integration scope, object format and code-first considerations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform CLI admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — automation commands for solutions and environment administration.
- [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) — packing and unpacking solution source.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branching and protection references.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status of the deprecated accelerator.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
- [Glossary](https://alm4dataverse.github.io/stable/concepts/glossary/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
