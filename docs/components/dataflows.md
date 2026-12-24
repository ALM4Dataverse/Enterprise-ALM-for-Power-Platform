---
description: "What dataflows change about a Power Platform release: credentials, schedules and data don't travel, and an old definition can keep running unnoticed."
---

# Dataflows

A Power Platform dataflow is a Power Query refresh definition that extracts data from a source — a file, a service, another dataflow — transforms it and loads Dataverse tables. It looks like a solution component and behaves like one just long enough to mislead you: the definition travels in a solution beautifully, and almost everything needed to *run* it in the target doesn't.

That makes dataflows the component where "deploy the solution and you're done" is most visibly false. Every deployment finishes with target-side work in the maker portal: edit the connections, republish, schedule, refresh, verify. Plan that work as part of the release — owned, evidenced and rehearsed — or the pipeline will report success on a dataflow that has never loaded a row.

## What travels, and what doesn't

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

## Somebody has to edit the connection

Because credentials aren't persisted in solutions — for security reasons — a deployed dataflow has no working source connection until someone edits it in the maker portal (Power Apps → Dataverse → Dataflows → Edit; you can't do this from the Solutions page).

- **Name the owner of the edit.** A named person with access to the target source, permissions to consent the connection, and time in the release window does the edit immediately after deployment — and again after every update or upgrade, because connections must be updated on both import modes whether or not the dataflow changed.
- **Budget it in the release plan.** Cutover, communications and go/no-go (see [Data migration](../data-migration-and-reconciliation.md)) aren't finished when the import succeeds. They're finished when connections are edited, the dataflow is published, a first refresh succeeds and row counts reconcile.
- **Limit edits to target settings.** Definition changes belong in development and go through a new build. If the post-deployment edit drifts into redesigning queries, the target is forking from source and the next deployment will fight it (see ownership below).

## Who can deploy and own it?

- **Application users (service principals) can't deploy dataflows**, including pipeline stages that deploy as a service principal. Your automated deployment identity may not be able to import the dataflow at all; the deployment path for a dataflow solution needs a user-capable identity, tested in a real target before you promise it in a runbook.
- **Updating a dataflow owned by another user in the target isn't supported** and can mislead: the import reports success, the new definition sits in the managed layer, and the dataflow keeps running the *previous* unmanaged definition.
- To import at all, the dataflow plugin performs **unmanaged customisations** during the asynchronous import step — and dataflows aren't blocked even in environments with *Block unmanaged customizations* enabled. Managed lockdown, the control you'd normally rely on downstream, does not apply here.

So the managed-deployment pattern fights the component: import creates an unmanaged layer anyway, your connection edit can change that shared unmanaged layer, and ownership mismatches can leave you running the old definition under a green pipeline.

Make ownership deliberate. In each target, a dedicated, licensed service account (the same class of identity that owns processes after deployment — see [Identities and access](../deployment-identities.md)) should own the dataflow: it fixes connections after every deployment, owns the schedule, and is the name attached to refresh failures. Never let a maker's personal account be the production owner by accident of who clicked import.

## Deploy it unmanaged, on purpose

I'd isolate the dataflow definition in a small solution and treat unmanaged deployment as an exception, not a requirement of the platform. Keep shared table definitions and the notification flow in managed solutions where possible. Install the schema first and test the split in a clean target. If a table has to travel with the dataflow, include it explicitly and review the extra unmanaged scope before approving it.

1. **Prepare the hand-off.** Retain the reviewed package, record its identity and name the licensed operator who can import and maintain the dataflow. Rehearse with that account, including an update, in test.
2. **Pause automated promotion.** Have the authorised user import the selected unmanaged package. Record the import result and verify the active definition and owner. Don't give the operator a different export to use on the night.
3. **Restore target settings.** Edit credentials, incremental refresh and linked sources as required, then publish. A query or mapping change goes back to development.
4. **Run a new refresh.** Record its start time, outcome, row counts and a business check. An earlier successful run doesn't qualify. Restore the schedule and check alert delivery before releasing the hold.
5. **Watch for silence.** If no completion arrives by the agreed deadline, alert support even if there's no failure event. Check the schedule, owner and source access.

If policy forbids the unmanaged exception, stop and rehearse a managed route with consistent ownership and verification of the effective definition, or choose another data movement mechanism. Don't weaken the policy for the whole environment.

![Diagram showing a managed dataflow definition layer beneath an unmanaged maker-portal fix-up layer containing connection credentials, incremental refresh and linked-dataflow connections](../assets/diagrams/dataflow-layer-and-portal-fixup.svg)

*Figure 1. A deployed dataflow can keep running an older definition when an unmanaged portal fix-up layer sits above the managed solution layer.*

## Watch the refreshes

- **Refresh history in the Dataflows list.** The last-refresh status (including the warning icon and downloadable report on failure) is the first place to look — and the place most teams never look after go-live.
- **Refresh history tables.** Each refresh writes history you can report over (`DataflowRefreshHistory` and `EntityRefreshHistory`), but only the last 50 refreshes and roughly 90 days are retained. Extract what you need into your own table or report if you need a longer trail; don't discover the retention limit during an audit.
- **Failure notifications.** A cloud flow on the *When a dataflow refresh completes* trigger can email or open a ticket on `Failed` the moment a refresh ends — the difference between knowing at 06:00 and knowing when Finance spots the numbers at month-end.
- **A support habit, not just tooling.** Assign who checks refresh status, how often, and what "failed" triggers (fix connections, source outage, ownership lapse?). Connect it upward: refresh failures are operational evidence in [Governance and operations](../governance-and-operations.md), and unexplained staleness is a data-quality incident, not a scheduling nuisance.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Deploy the supporting schema first](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence). Don't send the dataflow itself through a service-principal deployment, and don't expect `deployUnmanaged` to help: it changes the package, not who imports it.

## References and implementation resources

- [Dataflows in solutions](https://learn.microsoft.com/en-us/power-query/dataflows/dataflow-solution-awareness) - solution-aware dataflows, updating connections after import, and the known limitations quoted above.
- [Send a notification when a dataflow refresh completes](https://learn.microsoft.com/en-us/power-query/dataflows/send-notification-when-dataflow-refresh-completes) - the trigger pattern for failure alerting.
- [Dataflows aren't blocked](https://learn.microsoft.com/en-us/power-platform/alm/block-unmanaged-customizations#dataflows-arent-blocked) - why unmanaged-customisation blocking doesn't stop dataflow import.

## Related reading

- [Solution layers](../solution-layers.md): why the old definition can keep running.
- [Data migration](../data-migration-and-reconciliation.md): when a dataflow is the wrong tool.
- [Identities and access](../deployment-identities.md): the account that should own it.
