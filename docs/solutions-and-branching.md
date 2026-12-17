---
description: "How to design Dataverse solutions, manage the solution artefact through installs, updates and upgrades, and choose a branching and promotion model."
---

# Designing Power Platform solutions and branching models

Solutions and branches are where most Power Platform ALM arguments start. Split into several solutions or keep one? Managed or unmanaged downstream? What moves between environments: a branch, a merge or a build? In my experience these arguments disappear once you write the answers down, and your release path becomes boring.

## Designing solutions for deployment

A Dataverse solution is the transport unit for components such as tables, columns, forms, views, apps, flows, web resources, plug-ins and security roles. Solutions don't contain business records, though deployment tooling can add selected configuration data.

### Managed and unmanaged solutions

Development uses unmanaged solutions so makers can edit them; downstream environments should receive managed solutions built from source. All unmanaged customisations share one unmanaged layer, while managed solutions occupy ordered layers, with the last installed or upgraded on top. For most components the top layer wins; model-driven apps, forms and site maps use merge rules. See [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm).

| Action on a managed solution | Effect | Limits |
| --- | --- | --- |
| Update | Applies changes to the existing solution | Cannot remove components; patches are layered and generally not recommended |
| Upgrade | Installs a new managed layer and rolls up patches | Deletes components absent from the upgrade; can be staged |
| Patch | Incremental changes to a parent solution | Layered on the parent; cannot delete components |
| Uninstall | Removes customisations and extensions | Deletes data in custom tables or columns belonging to the solution |

You can't import a managed solution into the environment containing its originating unmanaged solution, so managed validation needs a separate target. Deleting an unmanaged solution removes only its container. See [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).

### Publisher, prefix and ownership

Every solution has a publisher that owns its components. Create a meaningful custom publisher and prefix before creating metadata. Once a component enters a managed environment through a publisher, that publisher can't be changed in place; moving components between publishers usually means deleting and recreating them, risking data loss. One publisher across the application keeps layering flexible. If publishers coexist, avoid extending each other's components in both directions, which creates a circular dependency where neither solution can be uninstalled. See [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm).

### Splitting or combining solutions

Microsoft's [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance describes three strategies.

| Strategy | Advantages | Disadvantages | Fits when |
| --- | --- | --- | --- |
| Single solution | Simple setup and deployment; easy to audit; fewer cross-solution dependencies | Larger imports; later modularisation takes effort; shared environments risk overwrites | Small to medium apps, one team, no planned split |
| Multiple solutions in one environment | Functional areas built independently with a simple environment model | Dependency and layering conflicts; unmanaged edits affect the whole environment | Independent areas sharing no components |
| Multiple solutions with dedicated environments | Parallel teams, clear boundaries, smaller deployments, easier regression isolation | More environments, cost and dependency coordination | Large apps, multiple teams or partners, strict CI/CD |

When keeping multiple solutions in one environment, use one publisher, never include the same unmanaged component in two solutions, keep all tables in one solution where practical and avoid inter-solution dependencies. For modular architectures, deploy a managed base solution into each app development environment and build each app as an unmanaged layer on top.

> [!IMPORTANT]
> **Keep one publisher and one source of truth per component.** Never include the same unmanaged component in two solutions. When modularising, deploy the managed base first and layer each app's unmanaged changes on top in its own environment.

Table segmentation is the finer tool. When adding an existing system table, include only the objects the solution changes; an unchanged view can layer over another solution's customisation and make it inactive. Don't use `Include all objects` unless the table is new to the target; see [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm).

![Decision path for combining or splitting solutions by shared components, release cadence, ownership, compliance scope, dependencies and team isolation](assets/diagrams/solution-boundaries.svg)

*Figure 1. Combining or splitting solutions: weigh shared components, release cadence, ownership, compliance scope, dependencies and team isolation.*

### Dependencies, versioning and quality checks

Solutions depend on other solutions and on components inside them. A dependent solution needs its base, and the base can't be removed while a dependent remains; component dependencies, such as a flow using a custom column, can exist without an explicit solution dependency. Keep solutions in dependency order with foundational components first, and avoid mutual dependencies. See [dependency tracking](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components).

Solution versions aren't build versions. A Dataverse solution has a four-part version that export or build tooling such as ALM4Dataverse updates; a build artefact has its own identity tied to a source commit and CI run. One release can contain solutions at different versions, so record which build identity was deployed where; the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) describes ALM4Dataverse's records. Solution checker analyses packages against Microsoft's rules from Power Apps, PAC CLI or provider pipelines, but doesn't prove behaviour. See [solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker).

## Managing the solution artefact

A solution is both the unit of packaging and the unit of deployment state. Treat it as a release artefact: know which package kind is built, which version is installed where, and what Dataverse should do when the package reaches a target.

### What travels inside a solution

A solution carries metadata and behaviour, not the business data its components operate on:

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
| Unmanaged customisation in the target | **Remediate** | Managed import may overwrite or conflict with unmanaged changes | Reconcile or remove the unmanaged layer rather than forcing an import over drift. |

A solution version and a build identity answer different questions. The solution version tells Dataverse whether to install, update or upgrade; the build identity tells people and auditors which commit, pipeline run and pinned inputs produced the release. Record both together, and keep one immutable build for every release.

> [!TIP]
> **Rehearse all three transitions.** Test a fresh install, an update from the currently deployed version and an upgrade from the previous major or minor line in a disposable target. The transition that fails most often is the upgrade with a schema or data migration, not the initial install.

**Prefer additive upgrades and explicit migrations.** Keep schema changes additive where practical, run data migrations while old and new components coexist, and verify the target after the upgrade applies. When an upgrade removes a table, column or component, test with production-like data first and record what data is intentionally removed or transformed.

**Keep recovery separate from deployment.** Retained older packages help with baselines and investigation, but an older package isn't guaranteed to downgrade a target. Use a forward fix, a tested restore or a recreation plan; see [Approvals, promotion and recovery](approvals-recovery.md).

## Branching and promotion models

A branch model defines where work lives, how it's reviewed and what counts as releasable. A promotion model defines how a reviewed artefact reaches environments. Merging code decides what source is released; promoting a build decides which package reaches the next environment. Confuse the two and you'll create brittle processes.

![Branching and promotion model showing feature branches merging to main, immutable numbered builds tagged as releases, and one build promoted through test and production with environment settings](assets/diagrams/branching-promotion.svg)

*Figure 2. Branches organise review; numbered builds are promoted unchanged through environments with target-specific settings.*

Figure 2 separates source history from artefact promotion: one commit produces one numbered build that moves through validation and approval instead of being rebuilt per environment.

| Model | Review and hotfix | Watch out for |
| --- | --- | --- |
| Main only (trunk) | Pull requests optional; fix on `main`, build, promote | Weak review; unsuitable when changes need independent verification |
| Main and develop | Pull request and build validation; fix from `main` or `develop`, merge forward | Exporting to `main` bypasses the gate |
| Release branch or tag | Pull request and validation on the release line; fix on the branch, merge back | Multiple release lines need clear tag and artefact tracking |
| Feature branch per feature | Pull request and checks; fix from `main`, cherry-pick to a release line | Credentials per branch; stale branches and environments |

I'd avoid long-lived `dev`, `test` and `prod` environment branches: merging to deploy creates false conflicts, skips checks and leaves production's source unclear. Trunk-based flow with short-lived feature branches and optional release branches suits most teams; see [Azure Repos branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) and [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow).

Promote the same build identity through environments. If test runs a build from a `test` branch and production from a `prod` branch, the artefact tested isn't the artefact released. Every failure returns to development for a new build.

![Promotion states from develop through validate, test, UAT and pre-production to production, with rejection and failed-check paths back to develop](assets/diagrams/promotion-state-flow.svg)

*Figure 3. Promotion states: one build moves from develop through validate, test, UAT and pre-production to production; rejection and failed checks return it to development.*

Hotfixes don't need a separate unmanaged path. Branch from the released source or tag, make the smallest fix, run the same validation, promote through expedited but explicit approvals, and merge the fix back to the main line. If a stage is skipped, record who approved the exception and why.

Map each branch to its build and environments deliberately; in a main and develop model, `develop` exports feed integration and `main` builds feed production. Protect branches that feed production with provider policies or rulesets, require reviews and validation, scope credentials per environment, and treat pipeline definitions, hooks and shared templates as privileged changes. Put approvals on downstream environments, not only the source branch.

> [!TIP]
> **Protect the path, not just the branch.** Put approvals on downstream environments too, and require review for pipeline definitions, hooks and shared templates.

## How common approaches handle solutions and branching

| Approach | Solution scope | Branching and promotion | Main constraints |
| --- | --- | --- | --- |
| Manual export and import | Any number, managed by hand | Team agreement; often hand-offs | Weak evidence, manual settings, no enforced review |
| Dataverse Git integration | Syncs solutions and objects to a shared repository layout | Branches and pull requests; promotion handled by pipelines | Not a deployment engine; developer environments only, not test or production |
| Power Platform Pipelines | One solution per deployment, one development environment per solution, managed only, no data | Sequential stages with validation and optional approvals | Managed target licensing and enforcement; no multi-solution or data deployment; no cross-tenant deployment |
| Custom Azure DevOps or GitHub pipelines | Any number of solutions in dependency order plus data and assets | Branch policies, PR validation, environment approvals, tags and artefact stores | Team owns pipeline code, pinning, secrets, retries and maintenance |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

In ALM4Dataverse, solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments at deployment. IMPORT uses unmanaged packages, builds deploy by identity, and optional build validation updates a shared environment in place. Managed environments are not required.

Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/). See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

### Solutions, segmentation and dependencies

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - managed and unmanaged solutions, components, lifecycle actions, publishers and dependencies.
- [Solution layers and merge behaviour](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed layers, the unmanaged layer and top-wins versus merge behaviour.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) - single, multiple and modular solution strategies with safety rules.
- [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) - only changed table objects and avoiding unintended layers.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - converting downstream environments to managed solutions.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - how component dependencies are recorded and inspected.
- [View and edit managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - controlling downstream customisation of managed components.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - static analysis of solution packages.
- [Create a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-solution), [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions), [Import solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions), [Update a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) - maker and admin solution operations.

### Branching and provider automation

- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branching and protection references.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - export, packing, importing and versioning commands and mappings.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - official deprecation status.

## Related reading

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Environment roles and topology](environment-topology.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
