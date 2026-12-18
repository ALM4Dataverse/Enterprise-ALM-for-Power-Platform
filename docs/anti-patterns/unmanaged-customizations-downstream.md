---
description: "Why unmanaged solutions and hand edits in test or production cause drift, block managed upgrades and blur the source of truth for the whole team."
---

# Unmanaged customisations downstream

A change is needed in production, so someone imports an unmanaged solution or edits the component directly in the production environment. It's quick, it's flexible, and it works. Test probably got the same treatment. Development uses unmanaged solutions too, so what's the difference?

The difference is that upstream, unmanaged is the point: makers need to edit development. Downstream, unmanaged is a second source of truth competing with the one in Git and the managed releases built from it.

## Why teams fall into it

A quick production change feels easier than a release, especially when the person making it has access and knows the component. Unmanaged also feels safer if you've heard horror stories about managed upgrades removing components. That fear is fair, because managed upgrades really can remove components and affect data, but avoiding managed trades a testable event for slow, invisible drift.

Other teams inherit the problem: environments were created unmanaged years ago, makers have only a shared environment, or somebody needs to patch test so a test passes. The plan is always to move to managed later, while every direct edit adds a layer to untangle.

## What it costs

All unmanaged customisations in an environment share one unmanaged layer. Managed solutions sit in ordered layers, and for most component types the top layer wins. A hand edit in production therefore shadows the managed change on the next deployment. The import conflicts, or the upgrade fails and someone deletes the unmanaged customisation to get it through without realising what else it carried.

Drift grows quietly. Production stops matching test, test stops matching source, and nobody can say which differences are intentional. When an upgrade removes data or a process stops behaving, the unmanaged layer is often the hidden variable. Auditors and new joiners face the same question: where is the real definition of this app? The honest answer is "in three places, slightly differently".

The transition carries risk too. Removing unmanaged customisations can remove data in custom tables or columns, so plan the move into managed rather than dragging components across during an incident.

## How to spot it

- Test, UAT or production environments contain unmanaged solutions.
- Solution layers show unmanaged customisations sitting above managed solutions.
- People describe changes as "done in prod, we'll copy it back to dev later".
- A managed import failed or behaved unexpectedly and the workaround was to delete an unmanaged layer or component.
- Makers and developers have write access to downstream environments.
- An environment comparison finds differences nobody can tie to a release.

## How to fix it

Make managed the default outside development, and keep unmanaged editing in development where it belongs. Reconcile existing changes by exporting them into source, reviewing them like any other change and moving them into managed deployment. Remove the unmanaged customisation on a copy first, because removing components can remove data. Track genuine exceptions with an owner and an expiry date; an exception without an end date is the new normal.

Restrict write access downstream, require approval for production changes, and use managed environments or environment groups where licensing allows to block unmanaged customisations and lock settings. Add drift comparison so unexpected layers surface before a release does. The [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's primary enterprise route and installs managed solutions by default downstream, making any unmanaged deployment an explicit configuration exception. See [environments and solutions](../environments-and-solutions.md) and [security and governance](../security-governance.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. DEPLOY installs managed solutions by default, choosing install, update, upgrade or skip from the target's installed state and applying target settings during deployment; IMPORT synchronises development from source, where unmanaged belongs. A solution can opt into unmanaged deployment with `deployUnmanaged` where genuinely required, making the exception explicit in configuration. ALM4Dataverse doesn't remove existing unmanaged layers, manage environment roles, block manual imports, decide on exceptions or guarantee recovery during layer removal; plan migrations on a copy and keep a named owner; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Microsoft Power Platform Build Tools can pack managed solutions and import them with a staged upgrade, while Azure Pipelines approvals and branch policies, Dataverse security roles and managed environments control who can change downstream targets directly. To match ALM4Dataverse, you would have to build and maintain a build contract that publishes managed packages only downstream and keeps unmanaged packages for development synchronisation, an explicit exception model for any controlled unmanaged deployment, and verification that checks managed-solution layers or drift and records the deployed managed version. Blocking direct unmanaged customisation through environment security and platform settings, and reconciling an upstream unmanaged layer through source and a new build, remain configuration and incident work you own; ALM4Dataverse can opt a solution into unmanaged deployment through explicit configuration but does not remove existing layers or decide exceptions either.

### Custom GitHub Actions workflow

GitHub Actions for Microsoft Power Platform can produce managed solution packages and import them with staged upgrade support, while GitHub environment protection, branch rules, Dataverse security roles and managed environments restrict direct changes downstream. To match ALM4Dataverse, you would have to build and maintain clearly labelled managed and unmanaged artefacts, deployment workflows that send only managed packages downstream, an explicit configuration exception path for the rare unmanaged deployment, and verification of managed-solution layers, deployed versions and drift. You would also keep unmanaged builds for development synchronisation and reconcile upstream customisations through a development change, source control and a new build. The provider actions do not remove existing unmanaged layers or decide exceptions, and neither does ALM4Dataverse; plan migrations on a copy and keep a named owner.

## References and implementation resources

- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — the recommended path and its caveats.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — unmanaged and managed solutions and lifecycle actions.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — how managed and unmanaged layers interact.
- [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) — preventing edits in managed environments.
- [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) — controlling what can be customised downstream.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — planning for data loss during cleanup.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — staged exposure and recovery planning.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — managed import, staging and upgrade tasks in each route.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — the solution decision table and deployment sequence.

## Related reading

- [Editing production directly](editing-production-directly.md)
- [One giant solution or uncontrolled splitting](giant-or-uncontrolled-solutions.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
- [Power Platform builds, packages, and release artefacts](../build-and-artifacts.md)
