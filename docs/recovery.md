---
description: "Recover safely from a failed Power Platform deployment: weigh forward fixes, redeploys, backups and rebuilds, and retain artefacts and evidence for recovery."
---

# Recovering from a failed Power Platform deployment

"Roll back the deployment" sounds reassuring, as if you can press undo and get exactly the environment you had before. In Dataverse deployments that's rarely true, because solutions, data and environment configuration each move in one direction.

This page explains what recovery really offers, how to plan backups, retention and communication around it, and how each enterprise route implements recovery controls. For the wider picture of promotion, gates and approvals, see [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md).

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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse treats recovery as a forward-fix and restore decision, not automated undo. Its guidance states that deploying an older build isn't guaranteed to reverse solution downgrades, removed components, unmanaged layers, or data migrations. Retry guidance is conservative: confirm the previous Dataverse operation finished, resolve pending upgrades or conflicts, and rerun the same build. Hooks are expected to be repeatable, and redeploying may skip a same-version solution import while still running hooks, activation, and publishing.

    Records supporting audit and recovery are build versions and source tags, `deployed/<environment>` pointers, GitHub predecessor gate tags in manual mode, provider run logs, and Environment Analysis reports. They show what was deployed where and in what order; they aren't backups and can't reconstruct a deleted artefact. Retention settings and Release cleanup determine whether an older build remains available, which [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) treats as yours to own.

    The optional `alm4d` CLI exposes deployment, approval, environment setting, and comparison requests through the provider's authorisation model; see [approval commands](https://alm4dataverse.github.io/stable/cli/approval/), [DEPLOY commands](https://alm4dataverse.github.io/stable/cli/deploy/), [COMPARE commands](https://alm4dataverse.github.io/stable/cli/compare/), and [environment commands](https://alm4dataverse.github.io/stable/cli/environment/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Retain numbered pipeline artefacts and tags longer than your approval and recovery window, and record the backup label in the deployment job summary. Before a destructive production change, run `PowerPlatformBackupEnvironment@2` or `pac admin backup --environment <target> --label <label>`; to diagnose, restore with `PowerPlatformRestoreEnvironment@2` or `pac admin restore` into a copy after review. Redeploying an earlier artefact re-imports the package but doesn't undo schema or data changes.

    Use environment deployment history and retained run logs to identify the last known good build, the settings that were applied and the approver. A timeout in `PowerPlatformImportSolution@2` is an unknown state: inspect the target, confirm the previous operation finished and record the observed solution versions before retrying. Rehearse restore and roll-forward on a non-production environment and keep the runbook with the pipeline code.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Keep GitHub Releases or long-retention workflow artefacts for every production build, and record the commit, run ID, settings version and backup label in the deployment summary or issue. Before destructive changes, run `backup-environment@v1` or `pac admin backup`; restore to a separate target with `restore-environment@v1` or `pac admin restore` after review. Re-importing an older package through `import-solution@v1` doesn't reverse data migrations or deleted components.

    Use environment deployment history and run logs to find the last known good commit and approved artefact. GitHub workflow timeouts don't stop a server-side import, so check the target and confirm the first operation ended before another deployment starts. Rehearse recovery on a non-production environment and store the runbook with the workflows.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and pipeline targets.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged solutions, dependencies, lifecycle, and layers.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for backup, restore and deployment steps in custom pipelines.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — context on the platform-native alternative, its capabilities, managed environment requirements, rollback behaviour and limits.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) and [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — how long runs, artefacts, and retained builds remain available, and cleanup behaviour.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
