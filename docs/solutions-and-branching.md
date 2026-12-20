---
description: "How to design Power Platform solutions for deployment, manage installs, updates and upgrades, and verify them safely with ALM4Dataverse in production."
---

# Designing Power Platform solutions and branching models

Solutions are where most Power Platform ALM arguments start. Split into several solutions or keep one? Managed or unmanaged downstream? What moves between environments: a branch, a merge or a build? Write the answers down and the release path becomes boring. This page covers how customisations are divided into Dataverse solutions and how the solution artefact behaves on install, update and upgrade. Branching and promotion models are covered separately in [Branching and promotion models](branching-and-promotion-models.md), because in Power Platform they are really environment models. [Power Platform environments, roles and topology](environment-topology.md) covers which environments exist and what each is for.

## Designing solutions for deployment

A Dataverse solution is the transport unit for tables, columns, forms, views, apps, flows, web resources, plug-ins and security roles. Solutions don't contain business records, though deployment tooling can add selected configuration data.

### Managed and unmanaged solutions

Development uses unmanaged solutions so makers can edit them; downstream environments receive managed solutions built from source. Unmanaged customisations share one unmanaged layer; managed solutions occupy ordered layers with the last installed or upgraded on top. For most components the top layer wins; model-driven apps, forms and site maps use merge rules. See [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm).

| Action on a managed solution | Effect | Limits |
| --- | --- | --- |
| Update | Applies changes to the existing solution | Cannot remove components |
| Upgrade | Installs a new managed layer and rolls up patches | Deletes components absent from the upgrade; can be staged |
| Patch | Incremental changes to a parent solution | Cannot delete components |
| Uninstall | Removes customisations and extensions | Deletes data in custom tables or columns |

You can't import a managed solution into the environment containing its originating unmanaged solution, so managed validation needs a separate target. See [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).

### Publisher, prefix and ownership

Every solution has a publisher that owns its components. Create a meaningful custom publisher and prefix before creating metadata. Once a component enters a managed environment through a publisher, it can't be changed in place; moving between publishers usually means deleting and recreating components, risking data loss. One publisher per application keeps layering flexible. If publishers coexist, avoid extending each other's components in both directions, which creates a circular dependency where neither solution can be uninstalled. See [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm).

### Splitting or combining solutions

Microsoft's [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance describes three strategies.

| Strategy | Advantages | Disadvantages | Fits when |
| --- | --- | --- | --- |
| Single solution | Simple; easy to audit | Larger imports; later modularisation takes effort | Small to medium apps, one team |
| Multiple solutions, one environment | Independent functional areas | Dependency and layering conflicts; edits affect everything | Independent areas sharing no components |
| Multiple solutions, dedicated environments | Parallel teams; smaller deployments | More environments and dependency coordination | Large apps, multiple teams, strict CI/CD |

With several solutions in one environment, use one publisher, never include the same unmanaged component in two solutions and avoid inter-solution dependencies. For modular architectures, deploy a managed base solution into each app development environment and layer each app's unmanaged changes on top.

> [!IMPORTANT]
> **Keep one publisher and one source of truth per component.** Deploy the managed base first and layer each app's unmanaged changes on top in its own environment.

Table segmentation is finer: for existing system tables include only the changed objects, because an unchanged view can layer over another solution's customisation and make it inactive. Avoid `Include all objects` unless the table is new; see [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm).

![Decision path for splitting or combining solutions by shared components, release cadence, ownership, compliance scope, dependencies and team isolation](assets/diagrams/solution-boundaries.svg)

*Figure 1. Weigh shared components, release cadence, ownership and team isolation.*

### Dependencies, versioning and quality checks

Solutions depend on other solutions and on components inside them. A dependent solution needs its base, and the base can't be removed while a dependent remains; component dependencies, such as a flow using a custom column, can exist without an explicit solution dependency. Keep dependency order with foundational components first, and avoid mutual dependencies. See [dependency tracking](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components).

A solution's four-part version is updated by export or build tooling such as ALM4Dataverse; a build artefact has its own identity tied to a source commit and CI run. Record which build identity deployed where; the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) describes ALM4Dataverse's records. Solution checker analyses packages against Microsoft's rules but doesn't prove behaviour; see [solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker).

## Managing the solution artefact

Treat a solution as a release artefact: know which package kind is built, which version is installed where, and what Dataverse should do when it reaches a target.

### What travels inside a solution

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages; keep unpacked source in Git |
| Plug-ins, custom controls and code assets | Yes, or mapped build output | Build from pinned source; sign where required |
| Configuration and reference rows, attachments, notes | Schema only | Deliver through configuration data or integration tooling |
| Environment-specific values, secrets and connection IDs | No | Supply from settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy as ordered release steps |
| Security role definitions and column security profiles | Yes | Assign principals per environment separately |

### Install, update or upgrade?

The target environment's installed solution state, not the pipeline's intent, decides whether deployment installs, updates, upgrades or skips a package. Make that decision explicit so reruns are idempotent.

| Target state | Decision | Main risks and checks |
| --- | --- | --- |
| Solution not installed | **Install** | Missing dependencies, publisher mismatch or data that must follow the import |
| Same version installed | **Skip** | New content under the same version isn't delivered; bump the version and build |
| Different version, same major and minor | **Update** | Poor way to remove components; confirm the package is additive |
| Different version, different major or minor | **Upgrade** | Can delete components or data; plan migrations and treat downgrades as recovery |
| Pending upgrade staged | **Resolve first** | Removing a pending upgrade can lose data; don't stack upgrades |
| Unmanaged customisation in target | **Remediate** | Reconcile or remove the unmanaged layer rather than importing over drift |

A solution version tells Dataverse whether to install, update or upgrade; the build identity tells people and auditors which commit and pinned inputs produced the release. Record both and keep one immutable build for every release.

> [!TIP]
> **Rehearse all three transitions.** Test a fresh install, an update from the current version and an upgrade from the previous line in a disposable target; the upgrade with a migration fails most often.

**Prefer additive upgrades and explicit migrations.** Keep schema changes additive, run migrations while old and new components coexist, and verify the target after the upgrade. When an upgrade removes components, test with production-like data and record what is intentionally removed. An older package isn't guaranteed to downgrade a target; recovery uses a forward fix, tested restore or recreation plan ([approvals and promotion](approvals-and-promotion.md), [recovering from a failed deployment](recovery.md)).

Branching and promotion models decide where work lives, how it's reviewed and which package moves where — and in Power Platform they are inseparable from development environments, because the unmanaged layer lives in an environment, not a branch. [Branching and promotion models](branching-and-promotion-models.md) covers the strategies, merging rules and hotfix/feature isolation in depth.


## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). Solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments. IMPORT uses unmanaged packages, and optional build validation updates a shared environment in place; managed environments aren't required. EXPORT increments changed solution versions and BUILD guards content collisions, while DEPLOY decides install, update or upgrade from the target's installed state and records the result. See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions), [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

Branch-to-environment mapping, hotfix streams and merge discipline are covered in [Branching and promotion models](branching-and-promotion-models.md). ALM4Dataverse doesn't choose solution boundaries; those stay with your team. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the guide's primary enterprise implementation route. The custom routes below are compared on the solution and packaging capabilities their providers supply natively and the work a team must build and maintain to match it. Branching capability is compared in [Branching and promotion models](branching-and-promotion-models.md).

### Custom Azure DevOps pipeline

Power Platform Build Tools provides solution pack and import tasks, deployment settings support and publish steps; Azure Pipelines supplies branch triggers, stages and branch control checks. To match ALM4Dataverse, a custom pipeline would build and maintain a reviewed solution manifest that resolves dependency order, a publisher and prefix convention, deployment paths per solution and environment, managed package handling and locking, post-import version verification, and shared template versioning.

### Custom GitHub Actions workflow

GitHub Actions provides Power Platform solution packing and import actions, matrix or ordered jobs, and environment deployment branch policies. To match ALM4Dataverse, a custom workflow would build and maintain one release artefact with a manifest of solution versions and hashes, dependency-ordered packing and import, deployment history per solution and environment, managed package handling, post-import version verification, and action pinning, secrets and retries.

## References and implementation resources

### Solutions, segmentation and dependencies

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged solutions, lifecycle actions, publishers, dependencies and merge behaviour.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) and [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) - solution strategies, safety rules and changed table objects.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [View and edit managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - managed deployment layers and downstream customisation controls.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) and [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - dependency records and static analysis.
- [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions), [Import solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions), [Update a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) - maker and admin solution operations.

### Provider automation and ALM4Dataverse resources

- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - export, packing, importing and versioning commands.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, branch mapping and boundaries of the primary route.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Power Platform environments, roles and topology](environment-topology.md)
- [Principles, ownership and assessment for trustworthy delivery](principles.md)
- [Branching and promotion models for Power Platform teams](branching-and-promotion-models.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Power Platform builds, packages, and release artefacts](build-process.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Glossary](glossary.md)
