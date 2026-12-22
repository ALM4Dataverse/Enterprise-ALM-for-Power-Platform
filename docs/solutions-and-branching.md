---
description: "How to design Power Platform solutions for deployment, manage installs, updates and upgrades, and verify them safely with ALM4Dataverse in production."
---

# Designing Power Platform solutions and branching models

Solutions are where most Power Platform ALM arguments start. Split into several solutions or keep one? Managed or unmanaged downstream? What moves between environments: a branch, a merge or a build? Write the answers down and the release path becomes boring.

Customisations are divided into Dataverse solutions, and the solution artefact behaves differently on install, update and upgrade. Branching and promotion models are covered separately in [Branching and promotion models](branching-and-promotion-models.md), because in Power Platform they are really environment models. [Power Platform environments, roles and topology](environment-topology.md) covers which environments exist and what each is for.

## Designing solutions for deployment

A Dataverse solution is the transport unit for tables, columns, forms, views, apps, flows, web resources, plug-ins and security roles. Solutions don't contain business records, though deployment tooling can add selected configuration data.

### Managed and unmanaged solutions

Development uses unmanaged solutions so makers can edit them; downstream environments receive managed solutions built from source. Unmanaged customisations share one unmanaged layer; managed solutions occupy ordered layers with the last installed or upgraded on top. For most components the top layer wins; model-driven apps, forms and site maps use merge rules. See [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md) for how layers stack, why an unmanaged layer can hide a managed update, and how deployment actions change the stack.

| Action on a managed solution | Effect | Limits |
| --- | --- | --- |
| Update | Applies changes to the existing solution | Cannot remove components |
| Upgrade | Installs a new managed layer and rolls up patches | Deletes components absent from the upgrade; can be staged |
| Patch | Incremental changes to a parent solution | Cannot delete components |
| Uninstall | Removes customisations and extensions | Deletes data in custom tables or columns |

You can't import a managed solution into the environment containing its originating unmanaged solution, so managed validation needs a separate target. See [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).

### Publisher, prefix and ownership

Every solution has a publisher that owns its components. Create a meaningful custom publisher and prefix before creating metadata. Once a component enters a managed environment through a publisher, it can't be changed in place; moving between publishers usually means deleting and recreating components, risking data loss.

One publisher per application keeps layering flexible. If publishers coexist, avoid extending each other's components in both directions, which creates a circular dependency where neither solution can be uninstalled. See [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) and [Base and application layer ownership](artifacts/solution-layers-and-component-inclusion.md#publishers-base-and-customisation-ownership) for who owns each layer, managed properties and the development versus downstream split.

### Splitting or combining solutions

Microsoft's [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance describes three strategies.

| Strategy | Advantages | Disadvantages | Fits when |
| --- | --- | --- | --- |
| Single solution | Simple; easy to audit | Larger imports; later modularisation takes effort | Small to medium apps, one team |
| Multiple solutions, one environment | Independent functional areas | Dependency and layering conflicts; edits affect everything | Independent areas sharing no components |
| Multiple solutions, dedicated environments | Parallel teams; smaller deployments | More environments and dependency coordination | Large apps, multiple teams, strict CI/CD |

If you keep several solutions composed at runtime, use one publisher, never include the same unmanaged component in two solutions and avoid unnecessary inter-solution dependencies. For modular architectures, deploy a managed base solution into each app development environment and layer each application's unmanaged changes on top.

> [!IMPORTANT]
> **When you split into several solutions, keep one publisher and one source of truth per component.** Deploy the managed base first and layer each application's unmanaged changes on top in its own environment, or integrate the changes in source control first as described below.

Table segmentation is finer: for existing system tables include only the changed objects, because an unchanged view can layer over another solution's customisation and make it inactive. Avoid `Include all objects` unless the table is new; see [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm). The three root component inclusion modes and their trade-offs are covered in [Three ways a component can enter a solution](artifacts/solution-layers-and-component-inclusion.md#the-three-ways-a-component-can-enter-a-solution).

![Decision path for splitting or combining solutions by shared components, release cadence, ownership, compliance scope, dependencies and team isolation](assets/diagrams/solution-boundaries.svg)

*Figure 1. Weigh shared components, release cadence, ownership and team isolation.*

## Integrating changes: runtime composition or source control

Traditional Power Platform solution design treats each team's solution as an integration boundary: separate teams export and deploy separate solutions, and ordered deployment plus layers compose them inside the target environment. That model remains valid when ownership and release cadence genuinely differ, or when platform segmentation or size limits require a split.

The alternative is **source integration**. Teams work on branches or folders in a shared source tree, resolve metadata conflicts and review changes in pull requests before merging, build once from the integrated source and deploy one managed solution (or a deliberately small number of solutions split for a real platform reason). Integration happens before the build rather than in the target's layer stack.

![Side-by-side comparison of runtime integration through separate solutions and layers, and source integration through branches, merged review, one build and one package](assets/diagrams/solution-integration-models.svg)

*Figure 2. Runtime integration composes separately built solutions in the target; source integration resolves changes in Git and builds one package from the merged source.*

| Question | Runtime integration: separate solutions | Source integration: merge in Git first |
| --- | --- | --- |
| Where teams integrate | In each target through ordered deployment and layers | In the repository through branches, pull requests and review |
| Release cadence | Teams can release independently where dependencies allow | Shared release unit; flags or deliberate splits decouple exposure |
| Ownership | Solution boundary is visible in the maker portal and deployment history | Path ownership through CODEOWNERS and reviewers, not a separate solution |
| Conflicts | Surface as overlapping components, layer precedence, unmanaged shadows or dependency order problems at runtime | Appear as merge conflicts in XML or YAML source and must be resolved before build |
| Package size and limits | Smaller packages, but more solutions to order and test together | One larger package; platform size limits or distinct lifecycles can still require splitting |
| Review strength | Strong for independent teams; cross-team runtime interactions need extra environment testing | Strong for coupled change; reviewers see the combined source diff before one build |

![Decision path choosing source integration when changes share schema or cadence, and separate solutions only for genuine owner, cadence or platform boundaries](assets/diagrams/solution-integration-decision.svg)

*Figure 3. Prefer source integration for coupled change. Reserve runtime composition for genuine independent ownership, release cadence or platform limits.*

Do not split into separate solutions just to avoid collaborating in Git, and do not force genuinely independent teams into one release merely to avoid ordering solutions. In practice the answer is often a hybrid: integrate tightly coupled tables, apps, flows and components in source, then split off a solution only where a platform limit, segmentation concern or genuinely independent release cadence requires it. Whichever integration point you choose, use Git as the source of truth, build once and keep one publisher and ownership model clear. [Repository structure and source control](repository-structure.md) covers the shared-source layout that makes source integration workable.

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

A solution boundary is also a deletion boundary. If two teams share one solution, can either team safely describe everything missing from the next upgrade? A component left out by accident may survive an update and disappear on upgrade.

Agree who owns removals, who checks dependencies and who can authorise data loss. Rehearse against the installed release as well as a clean target. Use the [managed import decision table](artifacts/solutions-and-packages.md#install-update-or-upgrade) for the operation itself. The version number alone doesn't choose it.

Branching and promotion models decide where work lives, how it's reviewed and which package moves where — and in Power Platform they are inseparable from development environments, because the unmanaged layer lives in an environment, not a branch. [Branching and promotion models](branching-and-promotion-models.md) covers the strategies, merging rules and hotfix/feature isolation in depth.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives solutions and branches one dependency-ordered lifecycle: EXPORT captures development state into Git with version increments; BUILD packs both managed and unmanaged forms from reviewed source; DEPLOY installs the managed form downstream unless a solution sets `deployUnmanaged = $true`, applying that target's connections, values and ownership; IMPORT always installs unmanaged.

To configure this, declare each solution in dependency order in guided setup's solutions step (or in `alm-config.psd1`). For more information see [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [branching and promotion models](branching-and-promotion-models.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

Export from the development environment assigned to the branch. In Azure DevOps, separate export and build pipelines and require branch-policy validation on the exported change. In GitHub Actions, restrict the export workflow to the intended source environment and require review before the protected build runs.

Pack from the reviewed commit, not a second export. Check dependencies in a clean target and rehearse removals on the deployed baseline. Follow [solutions and packages](artifacts/solutions-and-packages.md) for the import decision.

## References and implementation resources

### Solutions, segmentation and dependencies

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged solutions, lifecycle actions, publishers, dependencies and merge behaviour.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) and [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) - solution strategies, safety rules and changed table objects.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [View and edit managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - managed deployment layers and downstream customisation controls.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) and [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - dependency records and static analysis.
- [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions), [Import solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions), [Update a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) - maker and admin solution operations.

### Platform automation and ALM4Dataverse resources

- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - export, packing, importing and versioning commands.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, branch mapping and boundaries of the primary route.

## Related reading

- [Branching and promotion models for Power Platform teams](branching-and-promotion-models.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md)
