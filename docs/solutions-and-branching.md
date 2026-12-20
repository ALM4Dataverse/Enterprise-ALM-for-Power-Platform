---
description: "How to design Power Platform solutions, manage installs, updates and upgrades, and choose branching and promotion models safely with ALM4Dataverse."
---

# Designing Power Platform solutions and branching models

Solutions and branches are where most Power Platform ALM arguments start. Split into several solutions or keep one? Managed or unmanaged downstream? What moves between environments: a branch, a merge or a build? Write the answers down and the release path becomes boring. This page covers how customisations are divided into Dataverse solutions, how the solution artefact behaves, and how branches isolate work and promote changes to production. [Power Platform environments, roles and topology](environment-topology.md) covers which environments exist and what each is for.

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

## Branching and promotion models

A branch model defines where work lives, how it's reviewed and what counts as releasable; a promotion model defines how a reviewed artefact reaches environments. Merging code decides what source is released; promoting a build decides which package reaches the next environment. Confuse the two and you'll create brittle processes.

![Branching and promotion model: feature branches merge to main, builds are tagged, and one build is promoted through test and production with target settings](assets/diagrams/branching-promotion.svg)

*Figure 2. Branches organise review; numbered builds are promoted unchanged with target-specific settings.*

Avoid long-lived `dev`, `test` and `prod` branches: merging to deploy creates false conflicts and leaves production's source unclear. Use trunk-based flow with short-lived feature branches; see [Azure Repos branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) and [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow). Promote the same build identity through environments: if test and production deploy different branches, the artefact tested isn't the artefact released.

![Promotion states from develop through validate, test, UAT and pre-production to production, with rejection and failed checks returning to development](assets/diagrams/promotion-state-flow.svg)

*Figure 3. One build moves through each promotion state; rejection and failed checks return it to development.*

A branch only isolates work when its development environment isolates it too. Map each branch to its build and target, protect branches that feed production and put approvals on downstream environments.

> [!TIP]
> **Protect the path, not just the branch.** Require review for pipeline definitions, hooks and shared templates as well as application code.

### One branch, one development environment

Git branches are cheap; Power Platform environments aren't. The unmanaged solution you edit lives in a Dataverse environment, not a branch. Treat a development environment as belonging to one branch at a time: automation exports to the branch and imports or rebuilds from its source, and importing another branch over the top breaks that relationship. Unmanaged solutions share one layer, export reads the current state and imports change components in place; there's no working tree to stash.

> [!IMPORTANT]
> **A branch only isolates work when its development environment isolates it too.** The same component, such as a table or column, can belong to only one unmanaged solution at a time, and solutions touching the same table can still conflict.

**Reservations.** If an environment must be shared, reserve it for one stream at a time, run one export or import at a time and reset or import the baseline before handover. A reservation serialises access; it doesn't isolate work. See [environment roles and topology](environment-topology.md) for provisioning and lifecycle.

### Compare branching strategies

Decide how many parallel changes you need, then give each stream its own environment or serialise the work.

| Branch model | Branches | Dev environments | Parallel work |
| --- | --- | --- | --- |
| Single branch | `main` only | One shared Dev | None; changes mix |
| Develop and main | `develop`, protected `main` | One shared Dev | None |
| Develop, hotfix and main | `develop`, hotfix, protected `main` | One for `develop`, one for hotfix | Two streams |
| Feature branches | Short-lived `feature/*`, protected `main` | One per active feature | One per environment |

### Start with a shared environment

![One main branch and a shared Dev environment where two makers' changes mix; build validation leads to UAT and Production](assets/diagrams/branching-single-main.svg)

*Figure 4. A shared `main` branch and Dev environment mix parallel edits before commit.*

One `main` branch and one Dev environment fits a prototype or a single serial stream. Everyone edits the same unmanaged layer and exports to `main`, so a colleague's unfinished change travels in the next export. Protecting `main` controls how commits arrive, not what's mixed in the environment. Move on when people need to work at once; usually that means `develop` and `main`.

### Add pull-request review

![Develop and protected main: two makers share Dev-shared, develop merges to main through pull-request review and checks, and main builds promote to UAT and Production](assets/diagrams/branching-develop-main.svg)

*Figure 5. `develop` and protected `main` add pull-request review, but parallel edits still mix in one shared Dev environment.*

`develop` is the integration branch; protected `main` is releasable. One shared Dev environment belongs to `develop`: makers edit there, automation exports to it, and a pull request moves reviewed source into `main`. Nobody edits `main` directly, so it has no development environment.

This adds review at little cost but suits one change stream at a time: two makers mix unfinished work in the shared environment, and the pull request reviews combined source. After a merge, rebuild `develop` and its Dev environment from merged source, or the next export can undo the merge. For urgent fixes, add a hotfix stream.

### Run a parallel hotfix stream

![Hotfix branch with its own Dev-hotfix environment alongside develop, merging urgently to protected main and back into develop, with main builds promoting to UAT and Production](assets/diagrams/branching-hotfix-streams.svg)

*Figure 6. A hotfix branch gets its own Dev-hotfix environment, merges to `main` for an urgent release and then merges back so the next release keeps the fix.*

This supports two streams: normal work on `develop` and an urgent fix on a short-lived `hotfix` branch, each with its own environment. `Dev-hotfix` starts from the release tag, so only the smallest fix is present and unfinished `develop` changes don't come along. Export to `hotfix`, review and validate, merge into protected `main` through an expedited but explicit path, and release. Then merge the fix back into `develop` or the next normal build re-releases the bug; import merged source into `Dev-develop` and delete the hotfix branch and environment.

A hotfix path is faster and narrower, not a bypass: the same checks, build identity and approval evidence apply. If two features need to progress independently, use feature branches.

### Isolate every change with feature branches

![Two feature branches with separate Dev-feature environments, each merging to protected main through pull-request review and checks before promotion to UAT and Production](assets/diagrams/branching-feature-isolation.svg)

*Figure 7. Each feature branch owns its own environment, so parallel work stays separate; merge through pull requests and retire both afterwards.*

Every change gets a short-lived branch and its own environment: `feature/a` with `Dev-feature/a`, `feature/b` with `Dev-feature/b`. Each environment holds only that feature's unmanaged work, so makers work in parallel, test before integrating and pause one without freezing another's release. Protected `main` stays releasable.

Isolation isn't free: every branch environment needs provisioning, licensing or capacity, target settings, credentials, access control and cleanup. Tie its life to the branch: start from the current baseline, limit access to that change's makers, import merged source when the branch updates, and reset or delete it when the branch merges. Separate environments prevent accidental mixing, not deliberate integration: two features touching the same component still conflict.

### Merging changes

Git can merge unpacked solution source; Dataverse can't merge two environments. A development branch can still deploy a build from its own source to its own optional test environment, provided that target stays separate from `main`'s UAT and Production path and integrated UAT still runs on the merged release.

**What Git merges, and what Dataverse doesn't.** Unpacked source is XML or YAML. Git combines changes to different files automatically and asks a person to resolve competing edits; a clean merge only proves Git combined the text, not that the solution imports, upgrades or works. Dataverse has no three-way merge: importing an unmanaged solution merges customisations into the shared unmanaged layer, and for overlapping components the last import wins. So merge in a pull request, build once from the merged commit, deploy to a disposable build validation environment and run checks, then promote that build onward. A merge commit is reviewed source, not a tested release.

**Keeping merges small and safe.**

- **Keep branches short-lived and bring `main` in often.** Small frequent merges cost less than one long branch that collides at the end.
- **Synchronise environments after merges.** Import or rebuild from merged source so the next export starts from the same baseline.
- **Validate non-trivial integrations.** Run the built package through a disposable validation target before UAT and production, especially after parallel merges or schema changes; serialise use or use separate targets.
- **Merge in the right directions.** Features merge to protected `main` by pull request; hotfixes merge to `main` then back to `develop`; retire branches and environments after merge.
- **Never merge zipped packages by hand.** An exported zip is a deployment package, not merge source; loading one over another can silently replace components.

### Scaling branch and environment patterns across repositories

Branch and environment patterns stay consistent when each application repository is thin and follows one shared implementation. Copied branch-mapped pipelines diverge: tooling upgrades and security fixes repeat in every repository, mapping and controls drift, and scarce expertise maintains duplicates. ALM4Dataverse keeps each application repository thin, with `alm-config.psd1` declaring branch and target intent, `solutions/` and application assets, data and hooks carrying its content, and small generated callers pinned by `repository` and `ref` to one shared implementation that platform maintainers upgrade deliberately while application teams own their configuration, solution content and environment choices. See [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). Solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments. IMPORT uses unmanaged packages, and optional build validation updates a shared environment in place; managed environments aren't required. EXPORT increments changed solution versions and BUILD guards content collisions, while DEPLOY decides install, update or upgrade from the target's installed state and records the result. See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions), [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); configure a hotfix stream the same way. EXPORT writes source to the mapped branch and IMPORT rebuilds environments from source; optional build validation mutates a shared environment, so serialise runs. ALM4Dataverse doesn't choose solution boundaries, create or reset environments, merge source or enforce branch policies; those stay with your team and provider controls. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the guide's primary enterprise implementation route. The custom routes below are compared on the solution, packaging and branching capabilities their providers supply natively and the work a team must build and maintain to match it.

### Custom Azure DevOps pipeline

Power Platform Build Tools provides solution pack and import tasks, deployment settings support and publish steps; Azure Pipelines supplies branch triggers, stages and branch control checks. To match ALM4Dataverse, a custom pipeline would build and maintain a reviewed solution manifest that resolves dependency order, a publisher and prefix convention, deployment paths per solution and environment, managed package handling and locking, post-import version verification, branch-to-target mapping and checks that stop two branches deploying into one environment, pull-request validation without deployment, a hotfix path from the released commit through the same gates, and shared template versioning.

### Custom GitHub Actions workflow

GitHub Actions provides Power Platform solution packing and import actions, matrix or ordered jobs, and environment deployment branch policies. To match ALM4Dataverse, a custom workflow would build and maintain one release artefact with a manifest of solution versions and hashes, dependency-ordered packing and import, deployment history per solution and environment, managed package handling, post-import version verification, trigger conditions and reusable workflows per branch pattern, branch-specific target selection, an unmanaged development environment per active branch, pull-request validation without deployment, protected release environments, and hotfix admission through the same gates, alongside action pinning, secrets and retries.

## References and implementation resources

### Solutions, segmentation and dependencies

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged solutions, lifecycle actions, publishers, dependencies and merge behaviour.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) and [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) - solution strategies, safety rules and changed table objects.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [View and edit managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - managed deployment layers and downstream customisation controls.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) and [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - dependency records and static analysis.
- [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions), [Import solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions), [Update a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) - maker and admin solution operations.

### Branching, team development and merging

- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) - developer isolation, branching and component conflict considerations.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About merge conflicts](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/about-merge-conflicts), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branch models, conflict resolution and protection references.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) and [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - environment binding, single-branch behaviour and conflict handling.

### Provider automation and ALM4Dataverse resources

- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - export, packing, importing and versioning commands.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, branch mapping and boundaries of the primary route.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Power Platform environments, roles and topology](environment-topology.md)
- [Principles, ownership and assessment for trustworthy delivery](principles.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Power Platform builds, packages, and release artefacts](build-process.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Glossary](glossary.md)
