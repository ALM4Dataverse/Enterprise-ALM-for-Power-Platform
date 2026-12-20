---
description: "Recover safely from a failed Power Platform deployment: weigh forward fixes, redeploys, backups and rebuilds, and retain artefacts and evidence for recovery."
---

# Recovering from a failed Power Platform deployment

"Roll back the deployment" sounds reassuring, as if you can press undo and get exactly the environment you had before. In Dataverse deployments that's rarely true, because solutions, data and environment configuration each move in one direction.

This page explains what recovery really offers, how to plan backups, retention and communication around it, and how ALM4Dataverse — the primary enterprise route this guide uses — implements recovery controls, comparing what custom Azure DevOps pipelines and custom GitHub Actions workflows provide natively and what you would have to extend to match. For the wider picture of promotion, gates and approvals, see [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md) and the [delivery pipeline overview](delivery-pipeline.md).

## Recovery is a set of options, not a rollback button

It's tempting to treat recovery as a symmetric undo, but Dataverse deployments rarely are. An older package may be blocked over a newer solution, may not remove later components, or may restore old behaviour while data stays in a new format. Unmanaged changes in a target can block or shadow an upgrade. Restoring an environment changes identities and connections and needs follow-up work.

| Recovery option | What it restores | Important limits |
| --- | --- | --- |
| Forward fix | Corrected application state while keeping newer data and platform changes | Needs a new build, checks, and approval; may be too slow if the environment is unusable |
| Redeploy earlier build | Solution files and hooks from a retained package | Not guaranteed to downgrade solutions, remove components, reverse data migrations, or reset settings |
| Restore Dataverse backup | Database and supported configuration at a recovery point | Restored to a sandbox, not directly over production; needs capacity, time, and repair |
| Recreate or reset environment | Known environment state from configuration | Destroys local state and data unless rebuilt or reimported |

![Recovery decision path from a failed deployment through forward fix, previous build redeploy, environment restore, reconciliation and verified incident evidence](assets/diagrams/recovery-decision-path.svg)

*Figure 1. A recovery decision tree. Redeploy is considered only when the target can accept the older package and the data impact is understood; otherwise restore or rebuild is safer.*

### Backups, restore, and disaster recovery

Power Platform automatically backs up environments with a Dataverse database and allows manual backups of production, sandbox, and developer environments. Default retention is seven days; production managed environments can extend it to 28 days. Official guidance notes constraints for a recovery plan:

- Backups restore to sandbox environments. Restoring production means switching it to sandbox, restoring, and switching back, with retention and risk implications.
- A restore needs capacity, can take many hours, and may leave the environment in administration mode.
- After a restore, solution flows are off, connection references need connections re-created or reauthorised, and some app identities differ.
- Audit logs are excluded from manual restores unless included, and region and policy constraints apply.

**Disaster recovery** covers wider loss: region failure, accidental deletion, or late-discovered corruption. Agree recovery point and time objectives, rehearse a restore into a disposable environment, and record the credentials, connections, and manual steps needed afterward. A deployment artefact isn't an environment backup.

> [!TIP]
> **Rehearse recovery before an incident.** Restore a backup into a disposable environment,
> confirm who can retrieve a retained package, and check that connections, flows and
> identities can be repaired after restore.

### Retain and communicate what recovery needs

- Keep packages needed for redeployment or baselines, subject to cost and sensitivity. Provider artefacts expire or are cleaned up according to retention settings.
- Treat tags and pointers as evidence of identity and order, not copies of content; a pointer can outlive its package.
- Keep deployment logs and approval records for the audit or incident-review period, removing secrets and personal data.
- Record how to obtain and deploy a retained package during an incident, including who may deploy and approve outside normal hours.
- Tell users, service desk, and data owners what changed and what is unavailable. After recovery, verify the environment, remove temporary access, and record follow-up actions.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse treats recovery as a forward-fix and restore decision, not automated undo. Its guidance states that deploying an older build isn't guaranteed to reverse solution downgrades, removed components, unmanaged layers, or data migrations. Retry guidance is conservative: confirm the previous Dataverse operation finished, resolve pending upgrades or conflicts, and rerun the same build. Hooks are expected to be repeatable, and redeploying may skip a same-version solution import while still running hooks, activation, and publishing.

Records supporting audit and recovery are build versions and source tags, `deployed/<environment>` pointers, GitHub predecessor gate tags in manual mode, provider run logs, and Environment Analysis reports. They show what was deployed where and in what order; they aren't backups and can't reconstruct a deleted artefact. Retention settings and Release cleanup determine whether an older build remains available, which [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) treats as yours to own.

The optional `alm4d` CLI exposes deployment, approval, environment setting, and comparison requests through the provider's authorisation model; see [approval commands](https://alm4dataverse.github.io/stable/cli/approval/), [DEPLOY commands](https://alm4dataverse.github.io/stable/cli/deploy/), [COMPARE commands](https://alm4dataverse.github.io/stable/cli/compare/), and [environment commands](https://alm4dataverse.github.io/stable/cli/environment/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for backups, retention, retries and recovery evidence, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a recovery control ALM4Dataverse doesn't provide, but the recovery mechanics and their evidence become your team's engineering product.

### Custom Azure DevOps pipeline

Azure Pipelines natively provides environments, deployment jobs, approvals and checks, deployment history, run logs, pipeline artefacts with retention policies and tags, and service connections with workload identity federation. Power Platform Build Tools adds `PowerPlatformBackupEnvironment@2`, `PowerPlatformRestoreEnvironment@2` and solution import and upgrade tasks, and the Power Platform CLI's `pac admin backup` and `pac admin restore` commands cover the same environment backup and restore operations.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform recovery layer: retained numbered artefacts and tags that outlast your approval and recovery window, with backup labels recorded in deployment job summaries; a consistent way to identify the last known good build, the settings applied and the approver from retained run logs and deployment history; handling for timeouts such as `PowerPlatformImportSolution@2` as an unknown state that requires inspecting the target and confirming the previous operation finished before retrying; a rehearsed restore and roll-forward runbook kept with the pipeline code that prefers a non-production target for diagnosis after review; and a drift-comparison equivalent to Environment Analysis. You would also need to make it explicit that redeploying an earlier artefact re-imports the package without undoing schema or data changes, and that restoring a backup is not the same as redeploying an older package.

### Custom GitHub Actions workflow

GitHub Actions natively provides workflows, environments with protection rules and required reviewers where the plan allows, OIDC federation, Releases, workflow artefacts with retention controls, deployment history and run logs. Power Platform Actions such as `backup-environment@v1`, `restore-environment@v1`, `import-solution@v1` and `upgrade-solution@v1`, plus the Power Platform CLI's `pac admin backup` and `pac admin restore` commands, cover the underlying deployment, backup and restore operations.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform recovery layer: GitHub Releases or long-retention workflow artefacts for every production build, with the commit, run ID, settings version and backup label recorded in a deployment summary or issue; a consistent way to find the last known good commit and approved artefact from deployment history and run logs; handling for workflow timeouts as an unknown state, because a provider timeout doesn't stop a server-side import, so the target must be checked and the first operation confirmed ended before another deployment starts; a rehearsed recovery runbook stored with the workflows that prefers a separate target for diagnosis after review; and a drift-comparison equivalent to Environment Analysis. You would also need to make clear that re-importing an older package doesn't reverse data migrations or deleted components, and that restoring a backup is not the same as redeploying an older package.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and deployment targets.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged solutions, dependencies, lifecycle, and layers.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for backup, restore and deployment steps in custom pipelines.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) and [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — how long runs, artefacts, and retained builds remain available, and cleanup behaviour.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform ALM delivery pipeline](delivery-pipeline.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
