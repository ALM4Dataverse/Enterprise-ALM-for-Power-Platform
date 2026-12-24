---
description: "Decide solution boundaries and publishers, choose between update and upgrade, convert unmanaged production to managed, and keep Dynamics 365 imports manageable."
---

# Solutions

Solutions are where most Power Platform ALM arguments start. Split into several solutions or keep one? Managed or unmanaged downstream? What moves between environments: a branch, a merge or a build? Write the answers down and the release path becomes boring.

## What travels inside a solution

Solutions carry metadata and behaviour, not the business records those components operate on. That catches people out. A solution can import perfectly and still leave you with an app that doesn't work because the rows it relies on aren't there.

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages for downstream targets and keep unpacked source reviewable |
| Plug-ins, custom controls and code assets | Yes, as components or mapped build output | Build from pinned source, sign where required and map required files into the package |
| Configuration and reference rows, attachments and notes | Schema only | Deliver through a data process or integration |
| Environment-specific values, secrets and connection IDs | No | Supply from platform settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy as separate ordered release steps |
| Security role definitions and column security profiles | Yes | Ship inside the solution and assign principals per environment separately |

## Managed and unmanaged

Development uses unmanaged solutions so makers can edit them; downstream environments receive managed solutions built from source. Unmanaged customisations share one unmanaged layer; managed solutions occupy ordered layers with the last installed or upgraded on top. For most components the top layer wins; model-driven apps, forms and site maps use merge rules. See Microsoft's [solution layers reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [Solution layers](solution-layers.md) for how layers stack, why an unmanaged layer can hide a managed update, and how deployment actions change the stack.

You can't import a managed solution into the environment containing its originating unmanaged solution, so managed validation needs a separate target. See [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).

## Publisher and prefix

Every solution has a publisher that owns its components. Create a meaningful custom publisher and prefix before creating metadata. Once a component enters a managed environment through a publisher, it can't be changed in place; moving between publishers usually means deleting and recreating components, risking data loss.

One publisher per application keeps layering flexible. If publishers coexist, avoid extending each other's components in both directions, which creates a circular dependency where neither solution can be uninstalled. See [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) and [Base and application layer ownership](solution-layers.md#who-owns-which-layer) for who owns each layer, managed properties and the development versus downstream split.

## One solution or several?

Microsoft's [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance describes three strategies.

| Strategy | Advantages | Disadvantages | Fits when |
| --- | --- | --- | --- |
| Single solution | Simple; easy to audit | Larger imports; later modularisation takes effort | Small to medium apps, one team |
| Multiple solutions, one environment | Independent functional areas | Dependency and layering conflicts; edits affect everything | Independent areas sharing no components |
| Multiple solutions, dedicated environments | Parallel teams; smaller deployments | More environments and dependency coordination | Large apps, multiple teams, strict CI/CD |

If you keep several solutions composed at runtime, use one publisher, never include the same unmanaged component in two solutions and avoid unnecessary inter-solution dependencies. For modular architectures, deploy a managed base solution into each app development environment and layer each application's unmanaged changes on top.

Table segmentation is finer: for existing system tables include only the changed objects, because an unchanged view can layer over another solution's customisation and make it inactive. Avoid `Include all objects` unless the table is new; see [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm). The three root component inclusion modes and their trade-offs are covered in [Three ways a component can enter a solution](solution-layers.md#what-a-component-brings-with-it).

![Decision path for splitting or combining solutions by shared components, release cadence, ownership, compliance scope, dependencies and team isolation](assets/diagrams/solution-boundaries.svg)

*Figure 1. Weigh shared components, release cadence, ownership and team isolation.*

### Integrate in Git or in the target?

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

Do not split into separate solutions just to avoid collaborating in Git, and do not force genuinely independent teams into one release merely to avoid ordering solutions. In practice the answer is often a hybrid: integrate tightly coupled tables, apps, flows and components in source, then split off a solution only where a platform limit, segmentation concern or genuinely independent release cadence requires it. Whichever integration point you choose, use Git as the source of truth, build once and keep one publisher and ownership model clear. [Source control and reviews](source-control.md) covers the shared-source layout that makes source integration workable.

### Dependencies between solutions

Solutions depend on other solutions and on components inside them. A dependent solution needs its base, and the base can't be removed while a dependent remains; component dependencies, such as a flow using a custom column, can exist without an explicit solution dependency. Keep dependency order with foundational components first, and avoid mutual dependencies. See [dependency tracking](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components).

## Install, update or upgrade?

For a managed solution, inspect the target **and** decide what should happen to components missing from the candidate. Dataverse offers update, upgrade and stage for upgrade. Your release policy chooses between them. A change in a particular version segment doesn't instruct Dataverse to delete anything. Your tools may still use the version to choose, as [below](#when-the-tool-picks-the-version).

| Check in this order | Decision | What to verify |
| --- | --- | --- |
| Import active, upgrade pending or unexpected unmanaged changes | Stop and investigate | Identify the operation and affected layers before applying or removing anything |
| Absent | Install | Check dependencies, publisher and data prerequisites |
| Installed version newer than candidate | Refuse the downgrade | Check the target and selected build; use the recovery plan |
| Same version | Verify before skipping | Match the recorded package identity. Reject different content under one version. Check unfinished work after import separately. |
| Candidate newer; keep omitted components | Update | Omitted components remain. Will the old flow still run? |
| Candidate newer; remove omitted components | Upgrade | Check dependencies and data loss. Stage for upgrade if you need old and new components together during migration. Apply the upgrade after reconciliation. |

Suppose `2.4.1.1` omits a column shipped in `2.4.1.0`. An update leaves it in place. An upgrade can delete it and its data. If you expected the column to disappear just because the ZIP changed, a clean install will give you false confidence. Rehearse the actual operation on a copy of the old schema.

![Decision grid showing target solution state leading to install, skip, update, upgrade, resolve pending upgrade or remediate unmanaged customisations](assets/diagrams/solution-install-update-upgrade-decision.svg)

*Figure 3. Check for drift and pending work before using the intended treatment of omissions to choose an operation.*

### When the tool picks the version

ALM4Dataverse makes this choice at EXPORT, not at deployment. If you only added or changed components, it raises the last part of the version and DEPLOY updates. If you removed something, it raises the minor version and DEPLOY upgrades. So deleting a column in development is what schedules its deletion, with its data, in production.

It's a sensible default, but it's easy to miss. Look at the version in the EXPORT commit. If the minor number moved and nobody meant to remove anything, stop there. That's far cheaper than finding out from the person whose column went.

### Who owns removals?

A solution boundary is also a deletion boundary. If two teams share one solution, can either team safely describe everything missing from the next upgrade? A component left out by accident may survive an update and disappear on upgrade.

Agree who owns removals, who checks dependencies and who can authorise data loss. Rehearse against the installed release as well as a clean target. Use the [managed import decision table](#install-update-or-upgrade) for the operation itself. The version number alone doesn't choose it.

## Moving an unmanaged estate to managed

Plenty of production environments were built by importing unmanaged solutions for years. You can convert them. It takes planning, and there's no undo button.

1. **Settle the publisher.** Once a component arrives in a managed solution, you can't move it to another publisher. Choose one before you do anything else.
2. **Put everything you customised into one solution in development.** Include all of a table you created. For a Microsoft table, add only the parts you changed.
3. **Copy production and rehearse there.** Delete the *unmanaged solution record* with the same name, then import the managed version. Deleting that record leaves its components in place.
4. **Look for what you missed.** Any component that still has an unmanaged layer was probably left out of the solution. Add it in development and repeat on a fresh copy.
5. **Prove the application still works.** Compare record counts, open the forms with real roles and run the important flows.
6. **Back up production, convert it and block unmanaged changes.** Otherwise you'll be doing this again next year.

Start with one solution even if you'd like five. You can split later; untangling overlapping solutions during a conversion is much harder. Microsoft's [conversion procedure](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) has the individual steps.

## Customising Dynamics 365 apps

Sales, Customer Service and Field Service arrive as managed solutions Microsoft updates on its own schedule. Your solution sits on top.

- **Take only what you change.** Add the one column or view you altered on `account`, not the whole table. Everything else you include becomes yours to maintain above Microsoft's updates.
- **Match app versions before you import.** If development has a newer app version than production, your solution can depend on something production doesn't have. Update the app first, as its own change.
- **Add rather than edit where you can.** A new form or view of your own is easier to keep than a heavily edited Microsoft one.
- **Retest when Microsoft updates, not only when you release.** Your package can be unchanged and its behaviour still move.

ALM4Dataverse can [require minimum app versions](https://alm4dataverse.github.io/stable/setup/d365-apps/) in each target.

## When imports take too long

A slow import is a release problem: it eats the maintenance window and tempts somebody to retry one that's still running. Record how long each solution takes in test, then check the usual causes:

- **Oversized packages.** Whole Microsoft tables, added to change one view, are the first thing to look for.
- **Overwriting unmanaged changes.** Microsoft says this significantly slows imports. ALM4Dataverse always sets it for managed deployments, so that cost comes with the route.
- **Two-stage upgrades.** Importing a holding solution and applying it later is slower than a single-stage upgrade. Pay for it only when you need old and new components together. ALM4Dataverse uses it for releases with several managed solutions.
- **Publishing everything.** Managed imports don't need it.
- **A newly enabled language.** The first import of every solution afterwards is slower.

Splitting a solution purely for speed usually buys you ordering problems. See Microsoft's [import performance recommendations](https://learn.microsoft.com/en-us/power-platform/alm/performance-recommendations).

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[See how EXPORT picks the version](https://alm4dataverse.github.io/stable/usage/exporting-changes/#version-increments) and [what DEPLOY then does](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence). A solution deployed on its own can finish its upgrade in one step, before a migration hook sees both versions. Use expand-and-contract releases if you need both.

[List your solutions in dependency order](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/). DEPLOY installs managed packages unless you make an exception for a solution. IMPORT always installs unmanaged.

## References and implementation resources

- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) - solution strategies, safety rules and changed table objects.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - managed deployment layers and downstream customisation controls.
- [Update or upgrade a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) — what each import option does to omitted components.

## Related reading

- [Solution layers](solution-layers.md): what happens to these packages in the target.
- [Data migration](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade): change a column without losing what's in it.
- [Component notes](overview.md#component-notes): what each component adds.
