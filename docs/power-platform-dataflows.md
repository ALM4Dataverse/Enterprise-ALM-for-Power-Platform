---
description: "Power Platform dataflows in enterprise ALM: portable definitions, unportable connections, ownership, maker-portal monitoring, and the unmanaged-deploy pattern."
---

# Power Platform dataflows in ALM

A Power Platform dataflow is a Power Query refresh definition that extracts data from a source — a file, a service, another dataflow — transforms it and loads Dataverse tables. It looks like a solution component and behaves like one just long enough to mislead you: the definition travels in a solution beautifully, and almost everything needed to *run* it in the target doesn't.

Connection credentials aren't persisted, incremental refresh and linked-dataflow connections aren't carried, and the data itself is recreated only when the dataflow refreshes after deployment.

That makes dataflows the component where "deploy the solution and you're done" is most visibly false. Every deployment finishes with target-side work in the maker portal: edit the connections, republish, schedule, refresh, verify. Plan that work as part of the release — owned, evidenced and rehearsed — or the pipeline will report success on a dataflow that has never loaded a row.

## What travels in a solution, and what doesn't

| Part of a dataflow | Travels in the solution? | Consequence |
| --- | --- | --- |
| Query definition and table mappings | Yes | Author once in development; deploy the definition, don't recreate it per target |
| Destination tables | Only if you add them yourself | Dataflows don't pull in required components; supply tables explicitly in this solution or as a tested prerequisite |
| Loaded data | No | Definitions only — refresh after deployment to recreate the data |
| Connection credentials | No | Edit connections in the maker portal after import, on updates and upgrades too, even when the definition didn't change |
| Incremental refresh configuration | No | Reapply after deployment |
| Links to other dataflows | No | Edit the connection after deployment |
| Schedule | Only once connections work | A dataflow can't be scheduled to run until its connections are edited |

Two absences decide everything else. Dataflows **can't use connection references for any connector** and **can't use environment variables** — two mechanisms commonly used to bind target values at deployment simply don't exist here. There is no deployment-settings file that fixes a dataflow's source connection for you. The target connection is created with real credentials, by a real user, in the target environment, every time.

## Connections are a post-deployment step, not a deployment setting

Because credentials aren't persisted in solutions — for security reasons — a deployed dataflow has no working source connection until someone edits it in the maker portal (Power Apps → Dataverse → Dataflows → Edit; you can't do this from the Solutions page).

That edit is not a defect or a workaround to be embarrassed about; it *is* the target-configuration step for this component, the equivalent of supplying connection IDs for everything else, except manual and unbindable.

Treat it accordingly:

- **Name the owner of the edit.** A named person with access to the target source, permissions to consent the connection, and time in the release window does the edit immediately after deployment — and again after every update or upgrade, because connections must be updated on both import modes whether or not the dataflow changed.
- **Budget it in the release plan.** Cutover, communications and go/no-go (see [migration rehearsal and reconciliation](migration-rehearsal-and-reconciliation.md)) aren't finished when the import succeeds. They're finished when connections are edited, the dataflow is published, a first refresh succeeds and row counts reconcile.
- **Limit edits to target settings.** Definition changes belong in development and go through a new build. If the post-deployment edit drifts into redesigning queries, the target is forking from source and the next deployment will fight it (see ownership below).

> [!WARNING]
> **A successful import is not a working dataflow.** The import can succeed while the dataflow has no usable connection, no schedule and no data. Verify a real refresh in the target before calling the release done.

## Ownership, deployment identities and the unmanaged layer

Dataflow ownership is where managed deployment quietly breaks down. Microsoft's limitations are blunt:

- **Application users (service principals) can't deploy dataflows**, including pipeline stages that deploy as a service principal. Your automated deployment identity may not be able to import the dataflow at all; the deployment path for a dataflow solution needs a user-capable identity, tested in a real target before you promise it in a runbook.
- **Updating a dataflow owned by another user in the target isn't supported** and can mislead: the import reports success, the new definition sits in the managed layer, and the dataflow keeps running the *previous* unmanaged definition.
- To import at all, the dataflow plugin performs **unmanaged customisations** during the asynchronous import step — and dataflows aren't blocked even in environments with *Block unmanaged customizations* enabled. Managed lockdown, the control you'd normally rely on downstream, does not apply here.

So the managed-deployment pattern fights the component: import creates an unmanaged layer anyway, your connection edit can change that shared unmanaged layer, and ownership mismatches can leave you running the old definition under a green pipeline.

Ownership also drifts operationally: the dataflow belongs to whoever created or last edited it, scheduled refresh depends on that owner's connections and access, and when that person leaves, changes team or loses source permission, refreshes fail with nobody obviously accountable.

Make ownership deliberate. In each target, a dedicated, licensed service account (the same class of identity that owns processes after deployment — see [deployment identities](deployment-identities.md)) should own the dataflow: it fixes connections after every deployment, owns the schedule, and is the name attached to refresh failures. Never let a maker's personal account be the production owner by accident of who clicked import.

This is also why **preferred solutions are unsupported for dataflows** — don't use one; editing from the Dataflows page can duplicate the dataflow into it.

## Monitoring in the maker portal

Name the support team that investigates a missed load. Give them access to the evidence as well as a way to reach the dataflow owner:

- **Refresh history in the Dataflows list.** The last-refresh status (including the warning icon and downloadable report on failure) is the first place to look — and the place most teams never look after go-live.
- **Refresh history tables.** Each refresh writes history you can report over (`DataflowRefreshHistory` and `EntityRefreshHistory`), but only the last 50 refreshes and roughly 90 days are retained. Extract what you need into your own table or report if you need a longer trail; don't discover the retention limit during an audit.
- **Failure notifications.** A cloud flow on the *When a dataflow refresh completes* trigger can email or open a ticket on `Failed` the moment a refresh ends — the difference between knowing at 06:00 and knowing when Finance spots the numbers at month-end.
- **A support habit, not just tooling.** Assign who checks refresh status, how often, and what "failed" triggers (fix connections, source outage, ownership lapse?). Connect it upward: refresh failures are operational evidence in [governance and operations](governance-and-operations.md), and unexplained staleness is a data-quality incident, not a scheduling nuisance.

## The recommended pattern: deploy unmanaged, then fix connections

I'd isolate the dataflow definition in a small solution and treat unmanaged deployment as an exception, not a requirement of the platform. Keep shared table definitions and the notification flow in managed solutions where possible. Install the schema first and test the split in a clean target. If a table has to travel with the dataflow, include it explicitly and review the extra unmanaged scope before approving it.

1. **Prepare the hand-off.** Retain the reviewed package, record its identity and name the licensed operator who can import and maintain the dataflow. Rehearse with that account, including an update, in test.
2. **Pause automated promotion.** Have the authorised user import the selected unmanaged package. Record the import result and verify the active definition and owner. Don't give the operator a different export to use on the night.
3. **Restore target settings.** Edit credentials, incremental refresh and linked sources as required, then publish. A query or mapping change goes back to development.
4. **Run a new refresh.** Record its start time, outcome, row counts and a business check. An earlier successful run doesn't qualify. Restore the schedule and check alert delivery before releasing the hold.
5. **Watch for silence.** If no completion arrives by the agreed deadline, alert support even if there's no failure event. Check the schedule, owner and source access.

If policy forbids the unmanaged exception, stop and rehearse a managed route with consistent ownership and verification of the effective definition, or choose another data movement mechanism. Don't weaken the policy for the whole environment.

![Diagram showing a managed dataflow definition layer beneath an unmanaged maker-portal fix-up layer containing connection credentials, incremental refresh and linked-dataflow connections](assets/diagrams/dataflow-layer-and-portal-fixup.svg)

*Figure 1. A deployed dataflow can keep running an older definition when an unmanaged portal fix-up layer sits above the managed solution layer.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Don't send a dataflow through a service-principal DEPLOY. In guided setup's solutions step, list the prerequisite schema and monitoring solutions in `alm-config.psd1` for normal EXPORT, BUILD and DEPLOY. Keep the dataflow in a separate release path with a reviewed package and a named user for import. Setting `deployUnmanaged = $true` changes the package type, not the identity.

Hold promotion until the operator has restored settings and proved a new refresh. For more information see [the automated deployment sequence for prerequisites](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence).

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps, end the automated stage after prerequisites and use a server job with `ManualValidation@1` before verification. Set a timeout that rejects the run. In GitHub Actions, put verification behind a protected environment with required reviewers where the plan supports it. Otherwise require a recorded external decision that the next job checks.

Give the operator the target, package digest and checklist. Require evidence of the user import, settings, owner and new refresh before resuming. Check the refresh belongs to this target and occurred after publication. Reject a missing report, an old success or incorrect totals. Neither an approval nor a service connection performs the portal work.

## References and implementation resources

- [Dataflows in solutions](https://learn.microsoft.com/en-us/power-query/dataflows/dataflow-solution-awareness) - solution-aware dataflows, updating connections after import, and the known limitations quoted above.
- [Monitor dataflow refreshes with Power BI](https://learn.microsoft.com/en-us/power-query/dataflows/monitor-dataflow-refreshes) - refresh-history tables, retention and the monitoring dashboard template.
- [Send a notification when a dataflow refresh completes](https://learn.microsoft.com/en-us/power-query/dataflows/send-notification-when-dataflow-refresh-completes) - the trigger pattern for failure alerting.
- [Dataflows aren't blocked](https://learn.microsoft.com/en-us/power-platform/alm/block-unmanaged-customizations#dataflows-arent-blocked) - why unmanaged-customisation blocking doesn't stop dataflow import.
- [Load data in a Dataverse table and build a dataflows monitoring report](https://learn.microsoft.com/en-us/power-query/dataflows/load-dataflow-metadata-into-dataverse-table) - recording refresh metadata for reporting.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - ALM4Dataverse deployment behaviour and boundaries.

## Related reading

- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
