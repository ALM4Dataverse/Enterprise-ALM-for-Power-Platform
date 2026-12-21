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
| Destination tables | Only if you add them yourself | Dataflows don't pull in required components; add the tables they load to the solution explicitly |
| Loaded data | No | Definitions only — refresh after deployment to recreate the data |
| Connection credentials | No | Edit connections in the maker portal after import, on updates and upgrades too, even when the definition didn't change |
| Incremental refresh configuration | No | Reapply after deployment |
| Links to other dataflows | No | Edit the connection after deployment |
| Schedule | Only once connections work | A dataflow can't be scheduled to run until its connections are edited |

Two absences decide everything else. Dataflows **can't use connection references for any connector** and **can't use environment variables** — the two mechanisms every other component uses to bind target values at deployment simply don't exist here. There is no deployment-settings file that fixes a dataflow's source connection for you. The target connection is created with real credentials, by a real user, in the target environment, every time.

## Connections are a post-deployment step, not a deployment setting

Because credentials aren't persisted in solutions — for security reasons — a deployed dataflow has no working source connection until someone edits it in the maker portal (Power Apps → Dataverse → Dataflows → Edit; you can't do this from the Solutions page).

That edit is not a defect or a workaround to be embarrassed about; it *is* the target-configuration step for this component, the equivalent of supplying connection IDs for everything else, except manual and unbindable.

Treat it accordingly:

- **Name the owner of the edit.** A named person with access to the target source, permissions to consent the connection, and time in the release window does the edit immediately after deployment — and again after every update or upgrade, because connections must be updated on both import modes whether or not the dataflow changed.
- **Budget it in the release plan.** Cutover, communications and go/no-go (see [migration rehearsal and reconciliation](migration-rehearsal-and-reconciliation.md)) aren't finished when the import succeeds. They're finished when connections are edited, the dataflow is published, a first refresh succeeds and row counts reconcile.
- **Keep the edit to connections.** Definition changes belong in development and go through a new build. If the post-deployment edit drifts into redesigning queries, the target is forking from source and the next deployment will fight it (see ownership below).

> [!WARNING]
> **A successful import is not a working dataflow.** The import can succeed while the dataflow has no usable connection, no schedule and no data. Verify a real refresh in the target before calling the release done.

## Ownership, deployment identities and the unmanaged layer

Dataflow ownership is where managed deployment quietly breaks down. Microsoft's limitations are blunt:

- **Application users (service principals) can't deploy dataflows**, including pipeline stages that deploy as a service principal. Your automated deployment identity may not be able to import the dataflow at all; the deployment path for a dataflow solution needs a user-capable identity, tested in a real target before you promise it in a runbook.
- **Updating a dataflow owned by another user in the target isn't supported** and can mislead: the import reports success, the new definition sits in the managed layer, and the dataflow keeps running the *previous* unmanaged definition.
- To import at all, the dataflow plugin performs **unmanaged customisations** during the asynchronous import step — and dataflows aren't blocked even in environments with *Block unmanaged customizations* enabled. Managed lockdown, the control you'd normally rely on downstream, does not apply here.

So the managed-deployment pattern fights the component: import creates an unmanaged layer anyway, your connection edit creates or edits another one, and ownership mismatches can leave you running the old definition under a green pipeline.

Ownership also drifts operationally: the dataflow belongs to whoever created or last edited it, scheduled refresh depends on that owner's connections and access, and when that person leaves, changes team or loses source permission, refreshes fail with nobody obviously accountable.

Make ownership deliberate. In each target, a dedicated, licensed service account (the same class of identity that owns processes after deployment — see [deployment identities](deployment-identities.md)) should own the dataflow: it fixes connections after every deployment, owns the schedule, and is the name attached to refresh failures. Never let a maker's personal account be the production owner by accident of who clicked import.

This is also why **preferred solutions are unsupported for dataflows** — don't use one; editing from the Dataflows page can duplicate the dataflow into it.

## Monitoring in the maker portal

A dataflow that isn't monitored fails silently: stale data, wrong numbers, and nobody paged. Monitoring is maker-portal work, owned by the same service account:

- **Refresh history in the Dataflows list.** The last-refresh status (including the warning icon and downloadable report on failure) is the first place to look — and the place most teams never look after go-live.
- **Refresh history tables.** Each refresh writes history you can report over (`DataflowRefreshHistory` and `EntityRefreshHistory`), but only the last 50 refreshes and roughly 90 days are retained. Extract what you need into your own table or report if you need a longer trail; don't discover the retention limit during an audit.
- **Failure notifications.** A cloud flow on the *When a dataflow refresh completes* trigger can email or open a ticket on `Failed` the moment a refresh ends — the difference between knowing at 06:00 and knowing when Finance spots the numbers at month-end.
- **A support habit, not just tooling.** Assign who checks refresh status, how often, and what "failed" triggers (fix connections, source outage, ownership lapse?). Connect it upward: refresh failures are operational evidence in [governance and operations](governance-and-operations.md), and unexplained staleness is a data-quality incident, not a scheduling nuisance.

## The recommended pattern: deploy unmanaged, then fix connections

The pattern follows from those constraints:

1. **Author in development** in an unmanaged solution, with the destination tables added to the solution by hand. Test a full refresh there.
2. **Deploy the solution unmanaged** to the target (unmanaged for that solution, or an import-style deployment), through a user-capable deployment identity — not a service principal.
3. **Immediately edit the dataflow in the maker portal**: fix every connection's credentials, reapply incremental refresh, repair links to other dataflows, publish.
4. **Refresh and reconcile**: run a first refresh, check counts and business assertions against expectations ([migration rehearsal and reconciliation](migration-rehearsal-and-reconciliation.md)), then schedule.
5. **Monitor as operations**: dedicated service-account ownership, failure notifications, periodic refresh-history review.

Yes, that deliberately deploys an unmanaged solution downstream, normally an anti-pattern this guide warns against (see [principles](principles.md)). Here it is the honest exception: the managed path buys a lockdown the dataflow import bypasses anyway, plus a stale-definition risk when owners mismatch, while still forcing the same post-import edits.

Keep the exception scoped: definitions stay reviewed in source control, target edits are connection-only, and every deployment repeats steps 3–5 as a checklist with evidence. If a future platform change makes dataflow connections bindable like other components, retire the exception and use the normal managed path.

![Diagram showing a managed dataflow definition layer beneath an unmanaged maker-portal fix-up layer containing connection credentials, incremental refresh and linked-dataflow connections](assets/diagrams/dataflow-layer-and-portal-fixup.svg)

*Figure 1. A deployed dataflow can keep running an older definition when an unmanaged portal fix-up layer sits above the managed solution layer.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse deploys dataflows through the solution that contains them, then leaves the target-side steps to you: edit connections in the maker portal, reapply incremental refresh and linked-dataflow connections, publish, refresh and reconcile before scheduling. Application users and service principals cannot deploy dataflows, so that stage needs a user-capable identity path; prove it in a test target first. Loaded data is recreated by refresh, not carried in the artefact.

To configure this, put each dataflow and its destination tables in a solution listed in `alm-config.psd1` (guided setup's solutions step discovers it), choose `deployUnmanaged = $true` for that solution, and deploy the failure-notification flow in the same solution. For more information see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Implementing this in your own Azure DevOps or GitHub pipelines

No YAML fixes a dataflow's connections: the platform offers no bindable mechanism here, and forbids service-principal deployment. Your pipeline can deploy the unmanaged solution through an identity allowed to, then gate the release on verified refresh evidence.

```yaml
# GitHub Actions — import unmanaged, then the manual portal step
- run: pac solution import --environment $env:DATAVERSE_URL --path ./out/ContosoDataflows.zip
  # requires a user-capable identity: application users and service principals cannot deploy dataflows
# runbook: Dataflows -> Edit -> fix connection credentials -> publish -> first refresh
- run: pwsh ./scripts/verify-dataflow-refresh.ps1
  shell: pwsh
```

```yaml
# Azure DevOps — same shape, with the portal step kept in the checklist
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoDataflows.zip'
- pwsh: ./scripts/verify-dataflow-refresh.ps1
  displayName: Verify first refresh and counts after portal edit
```

The connection edit stays a named person's portal task. Budget it, evidence it, and don't let a green import step close the release. The notification flow that alerts on failed refreshes deploys with the solution or alongside it.

## References and implementation resources

- [Dataflows in solutions](https://learn.microsoft.com/en-us/power-query/dataflows/dataflow-solution-awareness) - solution-aware dataflows, updating connections after import, and the known limitations quoted above.
- [Monitor dataflow refreshes with Power BI](https://learn.microsoft.com/en-us/power-query/dataflows/monitor-dataflow-refreshes) - refresh-history tables, retention and the monitoring dashboard template.
- [Send a notification when a dataflow refresh completes](https://learn.microsoft.com/en-us/power-query/dataflows/send-notification-when-dataflow-refresh-completes) - the trigger pattern for failure alerting.
- [Dataflows aren't blocked](https://learn.microsoft.com/en-us/power-platform/alm/block-unmanaged-customizations#dataflows-arent-blocked) - why unmanaged-customisation blocking doesn't stop dataflow import.
- [Load data in a Dataverse table and build a dataflows monitoring report](https://learn.microsoft.com/en-us/power-query/dataflows/load-dataflow-metadata-into-dataverse-table) - recording refresh metadata for reporting.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - ALM4Dataverse deployment behaviour and boundaries.

## Related reading

- [Data movement, migration and reconciliation](data-migration-and-reconciliation.md)
- [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Deployment identities and authentication](deployment-identities.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
