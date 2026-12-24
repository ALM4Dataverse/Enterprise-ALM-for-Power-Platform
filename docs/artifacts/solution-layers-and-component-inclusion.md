---
description: "How Dataverse solution layers, publishers and component inclusion modes shape upgrades, ownership and unexpected runtime behaviour in Power Platform ALM today."
---

# Solution layers, publishers and component inclusion

A solution import can succeed and still leave users seeing something different from the build you approved. That is rarely a pipeline bug. Dataverse stores each component as a stack of layers, and the active layer in the target decides what runs.

Layers turn several ordinary ALM questions into delivery risks: who owns the base component, who is allowed to customise it, which solution carries its subcomponents, and what happens when someone edits a managed component directly in a downstream environment. This chapter explains those mechanics and the ownership choices they require.

## Why layers explain unexpected behaviour

Every solution component has its own layer stack in each environment. The stack is not global to the solution; it is per component, which is why one table can behave correctly after an update while another keeps an older customisation. [Solution layers in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) is Microsoft's reference for the model.

![Solution layer stack per component showing the system base layer, managed solution layers in deployment order, the shared unmanaged layer on top and the active layer rule](../assets/diagrams/solution-layer-stack.svg)

*Figure 1. Every component has its own stack. Managed layers accumulate through installs and upgrades; all unmanaged customisations share one unmanaged layer above them.*

The important parts are:

- **The system or base layer** supplies Microsoft defaults beneath customisation.
- **Managed solution layers** sit above it in install, update and upgrade order. A later managed layer generally takes precedence over earlier ones for that component.
- **The unmanaged layer** is shared by every unmanaged solution and direct maker edit in the environment. It sits above managed layers and is not owned by one publisher.
- **The active layer** is the highest layer that contains the component. Most component types use top-layer-wins behaviour.
- **Merge types are different.** Model-driven apps, forms and site maps merge layers to produce the runtime result rather than simply taking one winner. A merged result can still hide or conflict with changes from another layer.

The practical consequence is that a successful managed import only proves the new layer exists. If an unmanaged layer above it customises the same component, users may continue to see the old customisation. The same happens when a later managed layer is shadowed by another solution's overlapping root component. Inspecting solution layers for the affected component is the first diagnostic step, before assuming the build or import is wrong.

## How deployment actions change the stack

Different actions change a target's layers differently. The [solution package decision flow](solutions-and-packages.md#install-update-or-upgrade) covers target-state handling; the layer rules behind it are:

| Action | What happens to the stack | Main caution |
| --- | --- | --- |
| Install | Adds the solution's managed layer above existing managed layers | Publisher, dependencies and data prerequisites still apply |
| Update | Changes the managed layer and retains omitted components | Check that retained components won't conflict with new behaviour |
| Upgrade | Replaces the previous version and rolls up patches on completion | Omitted components can be removed; check dependencies and data first |
| Skip by policy | No import; layers stay as they were | Verify content identity and any incomplete post-import work |
| Uninstall | Removes that solution's layer for the components it supplies | Removes customisations and can remove components or data; it is not the same as a rollback |
| Unmanaged edit | Creates or changes the shared unmanaged layer above managed layers | Hides upstream fixes unless an import overwrites it. See [who wins](#who-wins-when-the-managed-update-arrives) |

A successful import is not flattened into a fresh state. Layers remain separate so Dataverse can remove or update one solution without rewriting every other solution's content. That is powerful when ownership is clean and confusing when several solutions overlap the same component.

The target state table in [Solutions and packages](solutions-and-packages.md#install-update-or-upgrade) covers installed versions, publisher prerequisites and pending upgrades.

## Publishers, base and customisation ownership

A **publisher** owns the components a solution supplies and stamps them with a prefix. The publisher is not a security role, and it does not own the shared unmanaged layer; it identifies which solution's managed layer carries a component and whether another solution can customise it. [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) are part of that contract.

![Base and application layer ownership across development, test and production, with the managed base layer beneath the application layer and publisher ownership notes](../assets/diagrams/base-and-application-layer-ownership.svg)

*Figure 2. Keep the base layer reusable and separate from the application customisation layer. Development edits are unmanaged customisation on top of base; test and production receive managed layers in dependency order.*

Whether the application should be split into separate solutions at all is an integration decision as well as a layering decision; see [Integrating changes: runtime composition or source control](../solutions-and-branching.md#integrating-changes-runtime-composition-or-source-control). A workable ownership model has four rules:

1. **One publisher and prefix per application.** Create a custom publisher and prefix before metadata exists. A component supplied through a publisher cannot be changed in place downstream, and moving to a different publisher usually means deleting and recreating the component, with data-loss risk.
2. **Separate base components from application customisation.** A platform or base owner supplies shared tables, security roles, connectors or templates as a managed base solution. An application team adds its unmanaged customisation layer during development and delivers its own managed layer to test and production, after the base in dependency order.
3. **Customise only through a managed layer designed for it.** Managed properties can prevent or restrict customisation. Do not rely on a downstream unmanaged layer to extend a managed component unless it is a documented, time-limited exception; that layer shadows future base upgrades.
4. **Avoid cross-publisher tangles.** If two publishers extend each other's components in both directions, either solution can stop uninstalling cleanly and upgrade ordering becomes circular. Keep dependencies one-directional and check them before promotion.

[Designing solutions and branching](../solutions-and-branching.md#publisher-prefix-and-ownership) covers the publisher decision. [Environment roles and topology](../environment-topology.md) explains where managed base solutions belong and why development environments still hold unmanaged customisations.

## The three ways a component can enter a solution

When a component is added as a root component to a solution, Dataverse records a **root component behaviour**. It answers a different question from managed or unmanaged: *which subcomponents travel with the root?* The three documented values are **Include Subcomponents** (0), **Do not include subcomponents** (1) and **Include As Shell Only** (2); see the [SolutionComponent reference](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/reference/entities/solutioncomponent) and [solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm). The maker portal presents the choice when adding or configuring components, and packaging tools carry the resulting solution metadata.

![Three component inclusion modes comparing Include Subcomponents, Do not include subcomponents and Include As Shell Only for a table and its children](../assets/diagrams/component-inclusion-modes.svg)

*Figure 3. The three inclusion modes control whether child components travel with a root component. They are not a substitute for dependency tracking or testing what the package installs.*

| Mode | What travels | Useful when | Risk to check |
| --- | --- | --- | --- |
| **Include Subcomponents** | The root plus its child components, such as a table with its columns, forms, views and relationships | The team owns the whole component, typically a new table or a complete component set | Over-inclusion of existing objects can put the same component into multiple solutions or layer one customisation over another |
| **Do not include subcomponents** | The root component without its children; children are defined elsewhere | Ownership is deliberately split and the target already receives the children from another solution | The target can miss columns, views or forms, or fail when a dependency is not present |
| **Include As Shell Only** | A minimal shell or reference without the full component definition | A lightweight reference is needed to satisfy a relationship or dependency while another solution owns the real definition | A shell is not a working component; confirm exactly what imports and which solution supplies the rest |

This is most visible with tables. Adding every object of an existing table can place an unchanged view or form above another solution's customisation and make it inactive or conflicting. Use **table segmentation** (`Include all objects` is appropriate for a new table; existing tables should include only the objects you actually change) as the [segmentation guidance](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) recommends. **Include Subcomponents** on a wholly owned new table is normal; root-only or shell-only modes exist for deliberate splitting, not as a shortcut to make an incomplete package smaller.

Do not confuse inclusion with dependency. A solution can depend on a component that another solution supplies, and a component can depend on another component inside the same solution. Component inclusion controls what is in this package; dependency tracking tells you what it requires from elsewhere. Check both before export, and verify the result in a clean target rather than assuming the portal display tells the whole story.

A maker edits a JavaScript web resource directly in test. The next managed release contains a fix, but imported without the overwrite option it leaves the unmanaged copy on top. Compare that with a form: fields contributed by another layer can remain visible alongside the new section. Inspect the merged form and the user's assigned form as well as the top layer. Removing a layer without looking at its contents can discard somebody else's fix.

The most common layer failure looks like this: a maker fixes a form or view directly in test or production. That creates an unmanaged layer above every managed solution. Later, the team builds a managed fix from source and imports it successfully without overwriting; the solution history shows the new version, but users still see the local customisation because the unmanaged layer is higher.

![Sequence where a maker edits a managed component in a target, a managed upgrade imports underneath, users still see the old customisation and the team reconciles it into source](../assets/diagrams/unmanaged-layer-shadow-sequence.svg)

*Figure 4. An unmanaged edit in a downstream environment can keep winning after a managed upgrade. Reconcile the change into source, remove the unmanaged layer on a copy and verify before promoting.*

### Who wins when the managed update arrives?

That depends on how you import. `pac solution import` leaves unmanaged changes alone unless you ask for `--force-overwrite`. Power Platform Pipelines doesn't use it. ALM4Dataverse always does for managed deployments. So the same portal edit can hide your fix on one route and vanish without warning on another.

| The unmanaged change is to | Import without overwrite | Import with overwrite |
| --- | --- | --- |
| A web resource, view, flow or similar component in the package | Stays on top and hides the update | Overwritten or removed |
| A form, site map, ribbon or app module | Merges with the managed change | Still merges, so some of it can survive |
| A component with another managed solution above yours | Stays | Not affected by the option |
| A component outside the package | Stays | Stays |

Neither column is a policy. Leaving edits alone means your release may not do what it says. Overwriting makes the release win, but it can throw away the emergency fix that has kept production going since Tuesday. Microsoft [labels the option "not recommended"](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) and warns that it slows imports. Whichever you use, look before you deploy.

To handle it safely:

- **Stop the source of drift first.** Remove standing write access to test and production and make the approved hotfix path faster than a direct portal edit.
- **Inspect the component's layers and solution history.** Compare the active layer with reviewed source and the deployed build; do not infer from a green pipeline alone.
- **Reconcile the intent into source.** Export or rewrite the customisation in the development environment and review it as a normal pull request.
- **Remove the competing unmanaged layer on a copy first.** Test the managed deployment in a safe environment, confirm the result, then apply the agreed sequence to the target with approval and recovery ready.
- **Verify behaviour after deployment.** Check that the active layer and the user-visible result match the build, not just that the import completed.

[Anti-patterns](../anti-patterns.md#editing-production-directly) and [Anti-patterns: unmanaged customisations downstream](../anti-patterns.md#unmanaged-customisations-downstream) cover the control side. [Governance and operations](../governance-and-operations.md) covers detecting drift and restricting access.

## Stop unmanaged changes before they start

Once test and production receive only managed solutions, turn on [**Block unmanaged customizations**](https://learn.microsoft.com/en-us/power-platform/alm/block-unmanaged-customizations) there. Dataverse then refuses unmanaged imports, new components and edits to managed ones. People can still change environment variable values, turn flows on and off, assign ownership and remove an unmanaged layer.

Check the exceptions first. Dataflows ignore the setting. Microsoft lists problems with legacy workflows, automatic record creation and several Field Service and Resource Scheduling Optimization operations. If a Dynamics 365 app needs the block lifted for an upgrade, make that a planned step with somebody responsible for turning it back on.

It won't clean up what's already there, and an administrator can switch it off. You still need drift checks and a hotfix route quicker than asking for an exception.

## What to inspect before promoting

Check these for every environment that receives the package:

- Which layer is active for each key table, form, view, flow or app, and are there unexpected unmanaged layers in test or production?
- Does the publisher and prefix match, and do managed properties allow the customisation your application layer expects?
- Does dependency order put base solutions before the solution that extends them, and are there circular extension risks?
- What does each root component include: subcomponents, root only or shell only? For existing tables, is segmentation limited to changed objects?
- Does a clean-target import produce the components and active behaviour the package intends?
- Do security role and security profile definitions travel in the package while assignments are applied and verified per target separately?
- Is there an approved recovery path if the import or unmanaged-layer cleanup fails?

`PREVIEW` environment comparison can help locate drift, but it may be incomplete or incorrect and cannot decide ownership for you. Treat it as a diagnostic aid alongside solution layers, solution history and a controlled validation deployment.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Block unmanaged changes with an organisation setting](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#organization-wide-settings). DEPLOY always asks Dataverse to overwrite unmanaged changes on managed imports, so capture anything worth keeping first. [Unmanaged cleanup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/) is for unmanaged imports and won't fix a layer hiding a managed update.

## Implementing this in your own Azure DevOps or GitHub pipelines

Inspect the unpacked component list in Azure DevOps build validation or a required GitHub Actions check. Flag changes to publishers, root components and inclusion modes for specialist review. Run the base solution before extensions.

Test the upgrade on a representative target with existing layers. Compare the actual form seen by the intended role with a clean installation. Stop on unexplained differences. Don't automatically remove an unmanaged layer as part of a retry.

## References and implementation resources

- [Solution layers in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - layer order, top-layer-wins and merge behaviour.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [SolutionComponent reference](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/reference/entities/solutioncomponent) - publishers, lifecycle and root component behaviour values.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - downstream customisation controls.
- [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - changed-object inclusion and component dependencies.
- [Solution history](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/solution-history) and [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - inspection, packing and import operations.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what remains with the team.

## Related reading

- [Solutions and packages in ALM](solutions-and-packages.md)
- [Designing Power Platform solutions and branching models](../solutions-and-branching.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
