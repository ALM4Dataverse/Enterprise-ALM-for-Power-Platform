---
description: "Recover from a failed Power Platform deployment: work out what's still running, choose between a forward fix and a restore, and rehearse your backups."
---

# Recovery

"Roll back the deployment" sounds reassuring, as if you can press undo and get exactly the environment you had before. In Dataverse deployments that's rarely true, because solutions, data and environment configuration each move in one direction.

## You have options, not an undo button

It's tempting to treat recovery as a symmetric undo, but Dataverse deployments rarely are. An older package may be blocked over a newer solution, may not remove later components, or may restore old behaviour while data stays in a new format. Unmanaged changes in a target can block or shadow an upgrade. Restoring an environment changes identities and connections and needs follow-up work.

| Recovery option | What it restores | Important limits |
| --- | --- | --- |
| Forward fix | Corrected application state while keeping newer data and platform changes | Needs a new build, checks, and approval; may be too slow if the environment is unusable |
| Redeploy earlier build | Solution files and hooks from a retained package | Not guaranteed to downgrade solutions, remove components, reverse data migrations, or reset settings |
| Restore Dataverse backup | Database and supported configuration at a recovery point | Restored to a sandbox, not directly over production; needs capacity, time, and repair |
| Recreate or reset environment | Known environment state from configuration | Destroys local state and data unless rebuilt or reimported |

![Recovery decision path from a failed deployment through forward fix, previous build redeploy, environment restore, reconciliation and verified incident evidence](assets/diagrams/recovery-decision-path.svg)

*Figure 1. A recovery decision tree. Redeploy is considered only when the target can accept the older package and the data impact is understood; otherwise restore or rebuild is safer.*

## When an import times out

1. **Contain.** Stop further deployments to the target and pause any processing that depends on the change.
2. **Inspect.** The runner has stopped, but solution history may show the import is still active. If so, don't retry. Check pending upgrades, hooks and queued work.
3. **Decide.** Once the server finishes, check the installed version and which steps never ran. If you need to restore instead, have the data owner agree a recovery point and identify later transactions to replay or reconcile.
4. **Reopen.** Complete the outstanding steps, prove one business transaction end to end and record what still needs watching.

## When the deployment is green but work has stopped

Don't redeploy. The same build will install the same fault. Find out what each transaction did before you send anything again:

1. **Inspect** the run history, the owner and what the receiving system said.
2. **Repair** the cause, but leave the failed runs alone.
3. **Reconcile** both sides record by record. Somebody has probably typed one in by hand.
4. **Resend** only what's missing.
5. **Follow one new transaction** to the end, then say it's fixed.

[The release that went wrong](release-story.md#monday-morning) shows this minute by minute. Restoring a backup would have lost Monday's work and repaired nothing.

## Backups and restore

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

## Keep what recovery needs

- Keep packages needed for redeployment or baselines, subject to cost and sensitivity. Platform artefacts expire or are cleaned up according to retention settings.
- Treat tags and pointers as evidence of identity and order, not copies of content; a pointer can outlive its package.
- Keep deployment logs and approval records for the audit or incident-review period, removing secrets and personal data.
- Record how to obtain and deploy a retained package during an incident, including who may deploy and approve outside normal hours.
- Tell users, service desk, and data owners what changed and what is unavailable. After recovery, verify the environment, remove temporary access, and record follow-up actions.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Decide whether to retry or start a new deployment](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery). Retries run hooks again. [Backup checkpoints](https://alm4dataverse.github.io/stable/usage/deployment-assurance/) are **PREVIEW**, off by default and never an automatic rollback.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.

## Related reading

- [Builds and release artefacts](build-process.md): keep the package you'd need.
- [Governance and operations](governance-and-operations.md): find out before your users do.
- [Data migration](data-migration-and-reconciliation.md): the changes hardest to reverse.
