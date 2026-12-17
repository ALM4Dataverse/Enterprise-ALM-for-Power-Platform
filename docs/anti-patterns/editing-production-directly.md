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

    ALM4Dataverse gives you a controlled production path to point people at. EXPORT writes source to an application branch, BUILD creates a numbered immutable package, and DEPLOY installs managed solutions by default using target connection references, environment values and process owners. IMPORT synchronises development from source. Build identities and deployment tags show what went where.

    It doesn't fix the operating model on its own. It doesn't configure Dataverse roles, remove anyone's production access, create a hotfix process or guarantee recovery. Optional Environment Analysis (preview, and may be incomplete or incorrect) can confirm drift, but the team decides what to do. Access, branch policies, backups and routing changes through the release path remain your job; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Remove standing maker access to production and make the deployment pipeline the only routine path that changes managed solutions. Use environment security groups, restrict System Customizer/System Administrator roles, block unmanaged customisations in managed environments where appropriate, and let only the deployment service connection import `PowerPlatformImportSolution@2` from an approved artefact.

    If an emergency edit is unavoidable, record it in an incident or exception log, export or recreate the change in development, and deploy through the pipeline so source and target converge. Use managed-solution layers and Environment Analysis or `pac solution list` checks to detect drift between source and production.

=== "Custom GitHub Actions workflow"

    Restrict direct production maker access and environment roles, and make the approved workflow the only routine deployment path. Deploy managed solutions with `import-solution@v1` using target environment secrets that only the protected production environment exposes.

    For an emergency fix, make the change in a hotfix branch, run the same build and deployment workflow, and record the exception. Verify that source, pipeline artefact and target agree after the incident. Protect production environments so only the owning main or hotfix branch can deploy, and review environment access and solution layers regularly.

## References and implementation resources

- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — unmanaged and managed layers, publishers and lifecycle actions.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — why downstream environments should receive managed solutions.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — how managed layers and the unmanaged layer interact.
- [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) — a managed environment control against direct edits.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — separating development, test and production.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery planning.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — protecting the path changes take.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — preview drift and impact reporting.

## Related reading

- [Unmanaged customizations downstream](unmanaged-customizations-downstream.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Broad, long-lived pipeline credentials](broad-long-lived-credentials.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
