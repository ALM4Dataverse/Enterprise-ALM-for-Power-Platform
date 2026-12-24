---
description: "Recover safely from a failed Power Platform deployment: weigh forward fixes, redeploys, backups and rebuilds, and retain artefacts and evidence for recovery."
---

# Recovering from a failed Power Platform deployment

"Roll back the deployment" sounds reassuring, as if you can press undo and get exactly the environment you had before. In Dataverse deployments that's rarely true, because solutions, data and environment configuration each move in one direction.

Recovery offers more than a rollback button, so plan backups, retention and communication around it. For the wider picture of promotion, gates and approvals, see [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md) and the [delivery pipeline overview](delivery-pipeline.md).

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

### When the deployment is green but work has stopped

[Build 184](delivery-pipeline.md#follow-build-184) reached production on Friday evening. Every step passed. Nobody approved a supplier that night, so the check the approver asked for never happened.

1. **Monday 09:10: hear about it.** Finance hasn't received a supplier since Friday. Don't redeploy 184. It would install the same thing and leave the same fault.
2. **09:20: inspect.** The flow is on and has the right owner. Its last seven runs failed because the finance system refused the request. The account behind the production connection can sign in, but nobody gave it permission to create suppliers.
3. **09:40: repair.** The finance system's owner grants the permission. Don't resubmit the failed runs yet.
4. **09:50: reconcile.** Compare the seven approved suppliers with finance. Two are already there because somebody got tired of waiting and typed them in. Record their references and send only the other five.
5. **10:30: reopen.** Follow one new supplier into finance and check its payment term. Record who will watch the next few.

A restore would have lost Monday's work and fixed nothing. The lasting repairs are to test the production account's access before go-live and to [alert when an approved supplier doesn't arrive](governance-and-operations.md#when-nothing-fails-but-nothing-arrives).

### When an import times out

1. **Contain.** Stop further deployments to the target and pause any processing that depends on the change.
2. **Inspect.** The runner has stopped, but solution history may show the import is still active. If so, don't retry. Check pending upgrades, hooks and queued work.
3. **Decide.** Once the server finishes, check the installed version and which steps never ran. If you need to restore instead, have the data owner agree a recovery point and identify later transactions to replay or reconcile.
4. **Reopen.** Complete the outstanding steps, prove one business transaction end to end and record what still needs watching.

### Backups, restore, and disaster recovery

Power Platform automatically backs up environments with a Dataverse database and allows manual backups of production, sandbox, and developer environments. Default retention is seven days; production managed environments can extend it to 28 days. Official guidance notes constraints for a recovery plan:

- Production and sandbox backups restore to sandbox environments. Default environment backups have a different route: restore to a developer environment. Restoring production means switching it to sandbox, restoring, and switching back, with retention and risk implications.
- A restore needs capacity, can take many hours, and may leave the environment in administration mode.
- After a restore, solution flows are off, connection references need connections re-created or reauthorised, and some app identities differ.
- Audit logs are excluded from manual restores unless included, and region and policy constraints apply.

**Disaster recovery** covers wider loss: region failure, accidental deletion, or late-discovered corruption. Agree recovery point and time objectives, rehearse a restore into a disposable environment, and record who can retrieve the credentials, which connections need repair and what to do afterwards. A deployment artefact isn't an environment backup.

> [!TIP]
> **Rehearse recovery before an incident.** Restore a backup into a disposable environment,
> confirm who can retrieve a retained package, and check that connections, flows and
> identities can be repaired after restore.

### Retain and communicate what recovery needs

- Keep packages needed for redeployment or baselines, subject to cost and sensitivity. Platform artefacts expire or are cleaned up according to retention settings.
- Treat tags and pointers as evidence of identity and order, not copies of content; a pointer can outlive its package.
- Keep deployment logs and approval records for the audit or incident-review period, removing secrets and personal data.
- Record how to obtain and deploy a retained package during an incident, including who may deploy and approve outside normal hours.
- Tell users, service desk, and data owners what changed and what is unavailable. After recovery, verify the environment, remove temporary access, and record follow-up actions.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Decide whether to retry or start a new deployment](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery). Retries run hooks again. [Backup checkpoints](https://alm4dataverse.github.io/stable/usage/deployment-assurance/) are **PREVIEW**, off by default and never an automatic rollback.

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps, use a separately authorised service connection for backup operations where required. In GitHub Actions, put recovery credentials behind a protected environment. Check backup eligibility and completion before the risky operation. Keep the recovery point and the release identity together outside the runner.

After a timeout, block the next writer until someone checks active operations, pending upgrades and external effects. Practise this in a disposable environment: interrupt the client, check solution history and demonstrate that a second job won't start another import whilst the first is active. Require a fresh decision for a restore.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and deployment targets.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged solutions, dependencies, lifecycle, and layers.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — platform tasks and actions for backup, restore and deployment steps in custom pipelines.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) and [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — how long runs, artefacts, and retained builds remain available, and cleanup behaviour.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
