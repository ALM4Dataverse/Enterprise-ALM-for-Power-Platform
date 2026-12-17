---
description: "Why editing production directly feels faster, how it drifts from source and clashes with managed imports, and how a controlled hotfix route replaces it."
---

# Editing production directly

It's half past four on a Friday and a form is throwing an error for the whole sales team. You know the fix. You open the production environment, change the form or flow, publish, and the phones go quiet. Nobody writes it down.

That's how direct production editing starts. It isn't usually reckless; it's a competent person solving a real problem by the shortest route. The trouble is the change now lives only in production, whilst the repository, test environment and release history say something different.

## Why teams fall into it

The pressure is always the same: a user is blocked, the fix is small, and the person who can make it has access to production. Waiting for a branch, review, build and deployment feels absurd for a one-line change.

A few common situations make it worse:

- Makers and administrators keep standing System Administrator access to production for support.
- There's no fast hotfix path, so bypassing the normal one feels like the only option.
- Development and production were never separated, or production is the only environment with realistic data.
- The team says it'll copy the change back into source later. Later rarely arrives.

## What it costs

The bill arrives in small instalments. Production stops matching source, so the next export shows unexpected changes. Then a managed import meets an unmanaged layer sitting on top. Depending on the component, the manual edit shadows the managed change, the import fails, or an upgrade behaves in a way nobody tested.

Meanwhile the change has no review, linked work item or build identity. Auditing may show that something changed, but not whether it should have, who accepted the risk, or what was tested. If the fix causes a problem, there's no known good package to redeploy, and restoring a backup takes the production data with it.

The slower damage is worse: test and production diverge, developers stop trusting test, and the source of truth becomes whichever environment was edited last.

## How to spot it

- People have standing write access to production, and those same people release changes.
- Production contains unmanaged solutions or an unmanaged layer above managed ones.
- Source exports show differences that never went through a pull request.
- Hotfixes are made in production and merged "later", if at all.
- Nobody can point to an approval or build record for the last production change.
- An environment comparison finds drift nobody can explain.

## How to fix it

Remove standing maker and developer write access to production first. The deployment identity should be the normal writer. Administrators can keep time-bound break-glass access with strong authentication and auditing, but it should be the exception.

Then give people a hotfix path that's faster than the bypass but still controlled: branch from released source, make the smallest fix, build one immutable package, run the agreed minimum checks, get expedited approval, deploy and merge back. It's a compressed normal path, not a bypass.

Finally, reconcile what's there. Export production edits into source, review them like any change, remove the unmanaged layer and deploy managed from a clean baseline. Test on a copy first, because removing components can remove data. For wider controls, see [principles](../principles.md), [security and governance](../security-governance.md) and [approvals and recovery](../approvals-recovery.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. EXPORT writes source to an application branch, BUILD creates a numbered package, and DEPLOY installs managed solutions by default using target connection references, environment values and process owners; IMPORT synchronises development, not production. Route hotfixes through the same generated path so deployment tags and build identities show what reached production. Optional Environment Analysis (preview, and may be incomplete or incorrect) can surface drift, but ALM4Dataverse doesn't configure Dataverse roles, remove standing production access or implement your hotfix process; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Remove standing maker access to production and make the deployment job's `PowerPlatformImportSolution@2` path the only routine way managed solutions change there; block unmanaged customisations in managed environments where appropriate and treat manual imports as logged exceptions. Route hotfixes through a hotfix branch and the normal build and deployment jobs. If an emergency edit is unavoidable, record it in an incident log, recreate or export the change into development, then deploy through the pipeline so source and target converge. Check managed-solution layers and use Environment Analysis or `pac solution list` to detect drift.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Restrict production environment access and deployment branch policies so the protected deployment job's `import-solution@v1` path is the only routine way managed solutions change there, and limit deployment to the owning main or hotfix branch. For an emergency fix, make the change in a hotfix branch, run the same build and deployment workflow, and record the exception. Verify that source, the built artefact and target solution layers agree after the incident, including a check for unmanaged layers.

## References and implementation resources

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — unmanaged and managed layers, publishers and lifecycle actions.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — why downstream environments should receive managed solutions.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — how managed layers and the unmanaged layer interact.
- [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) — a managed environment control against direct edits.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — separating development, test and production.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery planning.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — managed deployment tasks and actions for the custom routes.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — protecting the path changes take.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — preview drift and impact reporting.

## Related reading

- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Broad, long-lived pipeline credentials](broad-long-lived-credentials.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
