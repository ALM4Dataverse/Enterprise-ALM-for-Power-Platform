---
description: "Why unmanaged solutions and hand edits in test or production cause drift, block managed upgrades and blur the source of truth for the whole team."
---

# Unmanaged customizations downstream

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

Restrict write access downstream, require approval for production changes, and use managed environments or environment groups where licensing allows to block unmanaged customisations and lock settings. Add drift comparison so unexpected layers surface before a release does. See [environments and solutions](../environments-and-solutions.md) and [security and governance](../security-governance.md).

## How common approaches handle this

| Approach | What it gives you | What it leaves with you |
| --- | --- | --- |
| Manual export and import | The import wizard offers managed or unmanaged, and unmanaged feels simpler | No default or enforcement; drift accumulates |
| Dataverse Git integration | Versioned source for unmanaged development solutions | Not a downstream deployment mechanism and doesn't police target layers |
| Power Platform Pipelines | Deploys managed solutions only, to managed-environment targets | One solution per deployment; migrating existing layers is yours |
| Custom Azure DevOps or GitHub pipelines | Can deploy managed by default and check layers | You configure and enforce it; nothing stops a manual import |
| Other accelerators and scripts | Varies by implementation | Check the default deployment type and exception handling |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse installs managed solutions by default in DEPLOY, choosing install, update, upgrade or skip from the target's installed state and applying target settings at deployment. IMPORT synchronises development from source, where unmanaged belongs. A solution can opt into unmanaged deployment with `deployUnmanaged` where genuinely needed, so the default is visible in configuration rather than accidental.

It won't clean up an environment for you. Removing existing unmanaged layers, deciding on exceptions and protecting against data loss during migration are team decisions needing testing and a clear owner. ALM4Dataverse doesn't manage environment roles, block manual imports or guarantee recovery if a layer removal goes wrong; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — the recommended path and its caveats.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — unmanaged and managed solutions and lifecycle actions.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — how managed and unmanaged layers interact.
- [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) — preventing edits in managed environments.
- [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) — controlling what can be customised downstream.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — planning for data loss during cleanup.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — staged exposure and recovery planning.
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
