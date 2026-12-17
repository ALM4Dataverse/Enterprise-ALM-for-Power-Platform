---
description: "Recover safely from a failed Power Platform deployment: weigh forward fixes, redeploys, backups and rebuilds, and retain artefacts and evidence for recovery."
---

# Recovering from a failed Power Platform deployment

"Roll back the deployment" sounds reassuring, as if you can press undo and get exactly the environment you had before. In Dataverse deployments that's rarely true. An older package may be blocked over a newer solution, may not remove later components, or may restore old behaviour while the data stays in a new format.

This page explains what recovery really offers, how to plan backups, retention and communication around it, and how common approaches compare. For the wider picture of promotion, gates and approvals, see [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md).

## Recovery is a set of options, not a rollback button

"Roll back the deployment" suggests a symmetric undo. Dataverse deployments rarely are. An older package may be blocked over a newer solution, may not remove later components, or may restore old behaviour while data stays in a new format. Unmanaged changes in a target can block or shadow an upgrade. Restoring an environment changes identities and connections and needs follow-up work.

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

## Comparing recovery across approaches

All approaches share Dataverse's import, backup, and restore constraints. They differ in how they identify the artefact, how much recovery is built in, and how much of the process you have to design and rehearse yourself.

| Approach | What recovery looks like | Limits and fit |
| --- | --- | --- |
| Manual export and import | Direct import wizard access; works when automation is down | Weak artefact identity and audit trail; easy to bypass order; manual recovery; poor for repeatable delivery |
| Built-in Git integration | Source review and history for the code and solutions in the repository | Not a deployment mechanism, approval gate or environment backup; needs a separate release and recovery path |
| Power Platform Pipelines | If the pipeline setting allows it, users can redeploy previous solution versions from run history | Otherwise only higher versions can deploy, with manual version editing and import as the workaround; doesn't restore backups or reverse data migrations; one solution per deployment, managed targets, no unmanaged target deploy |
| Custom Azure DevOps or GitHub pipelines | Provider gates and environments; you can script build selection, verification and forward fixes | Doesn't ensure retries are safe, pointers are recorded or solutions are staged in dependency order; you implement and maintain build identity, idempotency, retention and runbooks; provider plan limits apply |
| ALM4Dataverse | Forward-fix and restore decision with numbered build versions, source tags, `deployed/<environment>` pointers, run logs and Environment Analysis reports | Doesn't guarantee recovery, create environments or restore backups; records show what was deployed where and in what order but can't reconstruct a deleted artefact; retention and cleanup are yours |

A hybrid model can work, but no approach removes the need for a release owner, backups, or a recovery runbook.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse treats recovery as a forward-fix and restore decision, not automated undo. Its guidance states that deploying an older build isn't guaranteed to reverse solution downgrades, removed components, unmanaged layers, or data migrations. Retry guidance is conservative: confirm the previous Dataverse operation finished, resolve pending upgrades or conflicts, and rerun the same build. Hooks are expected to be repeatable, and redeploying may skip a same-version solution import while still running hooks, activation, and publishing.

Records supporting audit and recovery are build versions and source tags, `deployed/<environment>` pointers, GitHub predecessor gate tags in manual mode, provider run logs, and Environment Analysis reports. They show what was deployed where and in what order; they aren't backups and can't reconstruct a deleted artefact. Retention settings and Release cleanup determine whether an older build remains available, which [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) treats as yours to own.

The optional `alm4d` CLI exposes deployment, approval, environment setting, and comparison requests through the provider's authorisation model; see [approval commands](https://alm4dataverse.github.io/stable/cli/approval/), [DEPLOY commands](https://alm4dataverse.github.io/stable/cli/deploy/), [COMPARE commands](https://alm4dataverse.github.io/stable/cli/compare/), and [environment commands](https://alm4dataverse.github.io/stable/cli/environment/).

</aside>

## References and custom-pipeline building blocks

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and pipeline targets.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged solutions, dependencies, lifecycle, and layers.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, managed environment requirements, rollback behaviour, and limits.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) and [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — how long runs, artefacts, and retained builds remain available, and cleanup behaviour.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
