---
description: "Migration rehearsal, cutover and reconciliation for Dataverse data: baseline, timed load, layered evidence, exception register and go/no-go honesty."
---

# Migration rehearsal, cutover and reconciliation

A migration plan that has never moved real volumes against a realistic target is a hypothesis. Rehearsal is where the hypothesis gets its timings, failure modes and human steps tested while they are still cheap to fix: the same extract, transform and load sequence, against a disposable target, with representative users and the clock running. Cutover then becomes a repeat of a proven performance rather than a first night.

Reconciliation is the other half of the honesty. Counts agreeing proves little on its own; keys, relationships, business assertions and named exceptions prove the data is complete and usable. A migration is finished when the business can use the data and someone owns every exception — not when the load finishes without an error message. This chapter covers rehearsal, cutover and that evidence. For choosing the mechanism and planning the movement, see [Data movement, migration and reconciliation](data-migration-and-reconciliation.md).


## Rehearse, then cut over

Rehearse the same extract, transform and load sequence against a disposable target at least once before the real cutover, ideally more than once:

1. **Start from a known baseline.** Apply the release's solutions and configuration data, reset or rebuild the target, and record the starting state.
2. **Measure a sample or full load.** Record duration, throughput, failures and manual interventions; tune batches against target limits, not a developer workstation.
3. **Reconcile early.** Compare counts, key totals and business aggregates before users see the data; investigate exceptions rather than adjusting totals to match.
4. **Test with realistic users.** Sign in as representative roles, run key workflows and reports, check ownership and business-unit boundaries, and confirm flows behave. Test missing values, long text, large attachments and duplicates.
5. **Rehearse the cutover clock.** Include extraction windows, data freeze, load, reconciliation, smoke tests, approvals and communication; if rehearsal overruns, change the plan or window.

For cutover, freeze source changes or run a controlled delta load, confirm the target baseline, and run the rehearsed sequence with named owners. Log times, counts and decisions. If cutover fails, decide early whether to fix forward, restore or extend the window; a partly loaded target is not ready.

## Reconcile in layers

Reconciliation is the evidence that migration worked. Use several layers, because each catches different mistakes:

- **Row counts and control totals.** Compare counts per table and segment, plus sums or balances for financial and quantity fields; record why out-of-scope records were excluded.
- **Keys and relationships.** Confirm unique keys, no unintended duplicates or orphaned lookups, and that owner teams, business units and status values match agreed rules; check attachments and notes belong to the right records.
- **Business assertions.** Validate the rules users depend on — open cases have an owner, active accounts have the right segment, totals reconcile to source ledgers — and get the business owner to agree them.
- **Exception register.** Record every rejected, transformed or manually fixed row with source key, reason, owner and resolution. Re-run after corrections and keep the final report as release evidence.
- **User verification.** Have representative users confirm critical records and journeys, naming the exact target, extract date and migration run in the sign-off.

Review the report and exception register before go/no-go. After go-live, monitor duplicates, failed integrations, ownership and support tickets during hypercare. A migration is finished when the business can use the data and someone owns the exceptions.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

Be clear about the boundary: ALM4Dataverse deploys the schema, configuration and code around a migration inside the release, and its declarative `data` and bounded `dataMigrations` hook handle in-release configuration and schema-transition movement. Rehearsal and cutover of business data are a separate, evidenced process around that release. If you use a dedicated engine such as [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/), its run history, checkpoints and captured row errors become part of the reconciliation evidence — retained with the release record, not left in a console. Environment Analysis can show identifiers and changed columns before deployment, but it is not a row-level reconciliation and never substitutes for the exception register. Rehearse against disposable or resettable targets; a shared validation environment that other work depends on is the wrong stage for a cutover rehearsal.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Providers supply environments, approvals and scheduling natively; rehearsal discipline and reconciliation evidence are yours to build in either custom route.

### Custom Azure DevOps pipeline

Azure Pipelines provides environments with approvals and locks, scheduled stages and artefact retention, and Power Platform Build Tools provides data import and environment backup tasks. To match the baseline you would build and maintain rehearsal provisioning and reset, timed cutover runbooks with freeze and delta handling, reconciliation queries and exception reporting tied to the release record, and go/no-go evidence an approver can read. The pipeline runs the steps; it does not decide whether the data is right.

### Custom GitHub Actions workflow

GitHub Actions provides scheduled workflows, environments with protection rules where the plan allows, and Power Platform actions for data operations. Matching the baseline means the same surrounding process: rehearsal targets that can be rebuilt, a controlled cutover window so concurrent change cannot corrupt the load, layered reconciliation with named owners per exception, and retained evidence per migration run. Plan limits on approvals and scheduled-workflow reliability shape how much of that must be procedural — design for it explicitly.

## References and implementation resources

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [create a schema](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) - schema, export, import, logging and limitations.
- [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) and [service protection limits](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) - commands for rehearsal loads and the throttling they must respect.
- [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) - declarative migration definitions, run history and recovery, with current maturity limits.
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse carries in-release, and where the separate migration process begins.

## Related reading

- [Data movement, migration and reconciliation](data-migration-and-reconciliation.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

