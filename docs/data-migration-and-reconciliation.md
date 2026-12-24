---
description: "Plan a Dataverse data migration, change schema under live records without losing data, rehearse the cutover and prove the result by reconciling it."
---

# Data migration

A migration plan that has never moved real volumes against a realistic target is a hypothesis. Rehearsal is where the hypothesis gets its timings, failure modes and human steps tested while they are still cheap to fix: the same extract, transform and load sequence, against a disposable target, with representative users and the clock running. Cutover then becomes a repeat of a proven performance rather than a first night.

## Configuration, business data or integration?

- **Configuration data** is the small set of rows the application needs to behave correctly: categories, templates, queues, service-level agreement items and reference lists. It can travel as declarative configuration data in a release artefact using natural keys and repeatable upserts; see [configuration and reference data](data-assets-hooks.md#configuration-and-reference-data).
- **Business data** is the records users create and maintain: accounts, contacts, cases, orders, projects, activities, notes and attachments. It belongs in a migration or integration process with its own owner, mapping, cutover plan and reconciliation.
- **Ongoing integrations** keep systems synchronised after go-live. They are not a one-way migration and should not be scheduled as a cutover job.

A release may contain all three, with different jobs, failure modes and evidence. Configuration data usually travels with deployment; business data rarely can. Migration sits beside ALM rather than inside a solution package: schema and configuration arrive through solutions, while business records arrive through a process with its own scope, source control, rehearsal and evidence.

## Plan before choosing a tool

A migration plan names the migration owner, business approver, operator and exception owner, and answers these questions:

- **Sources of truth.** List systems, extracts and owners; record which field wins when sources disagree and who resolves conflicts.
- **Scope.** Decide what is deliberately left behind: historic closed records, audit history and archived cases may stay in a read-only archive. Document exclusions.
- **Mapping.** Map every target table, column, option set, lookup and owner field; decide how natural keys match records, teams and roles are assigned and statuses are represented.
- **Target state.** Greenfield, an environment holding reference data, and a live system need different controls; existing rows may need deduplication, merging or update-in-place logic.
- **Dependencies.** Load parents and reference rows before children, teams and business units before owners, and resolve lookups after targets exist; handle cycles in two passes.
- **Volumes and timings.** Estimate rows, throughput and cutover time with realistic data; API limits, asynchronous jobs, plug-ins, flows and duplicate detection affect throughput.
- **Business logic.** Creating records triggers plug-ins, workflows, cloud flows, rollup fields and integrations. Design around them, disable automations through a controlled runbook or stage data and enable them afterwards; never leave controls disabled.

## Choose the mechanism

| Approach | Fits well | Watch out for |
| --- | --- | --- |
| Configuration Migration Tool and `pac data` | Configuration and reference rows, lookup tables, small to medium datasets | Not a bulk migration engine; test schemas, filters, keys and idempotency |
| Dataverse Web API, SDK or `pac` scripts | Controlled transformations, upserts using alternate keys, orchestrating business logic and retries | Team owns throttling, batching, errors, retries and performance; plug-ins slow large loads |
| [Dataflows](components/dataflows.md), Azure Data Factory, Synapse or Fabric ETL | Large, historical or recurring datasets; complex joins, transformations and incremental loads | Identity, network access, mapping, error rows, monitoring and data residency add design work |
| Dual-write or integration platform | Ongoing synchronisation with Finance and Operations or another system | Not a one-off migration; sequencing, ownership and conflicts must be designed |
| Declarative migration engine such as Migration4Dataverse | Reviewable migration definitions run as a separate, rehearsed step with checkpoints and captured row errors | Check maturity and connector coverage first; run it as its own evidenced step, not a deployment hook |

Version extract queries, mappings, transformation code and import configuration like deployment code, and record tool versions and extract timestamps. Keep one-off migration scripts out of permanent hooks: hooks run during validation, import and retries.

## Changing schema during an upgrade

Upgrading an app can change the schema underneath live records: a column splits or merges, text becomes a lookup, option values change or a new table replaces an old one. Dataverse upgrades in place while older apps and integrations may expect the old shape, and redeploying an older solution will not restore removed data. Use expand-migrate-contract across releases:

1. **Expand.** Add new columns, tables or relationships alongside old ones; keep old paths working and remove nothing.
2. **Migrate idempotently.** Move values while both schemas exist: map old values to the new model, upsert by natural or alternate key, checkpoint batches and fail loudly with safe logs so a rerun can resume.
3. **Verify and switch.** Reconcile counts, mapped values, lookups, owners and totals; test the new code path; then switch apps, flows and integrations in a reviewed release.
4. **Contract.** Remove old columns or tables in a later release once the new path is trusted; redeploying an older package will not bring removed data back.

A deployment migration hook fits the middle step, not expand or contract. Make it target-aware and version-guarded: hooks also run during validation and import, and retries can call them again after a timeout. Check the upgrade and migration marker before moving batches. Keep huge migrations in a separate process and record moved rows and exceptions as evidence. See [Configuration data, assets and hooks](data-assets-hooks.md) and [Testing](testing-validation.md).

For [payment terms](release-story.md), build 184 adds the lookup and keeps the old text column. The backfill runs after the payment terms rows load, because the lookup needs something to point to. In ALM4Dataverse that's an `afterData` hook; `dataMigrations` would be too early. It fills only empty lookups, so running it again doesn't overwrite a term somebody has since corrected. Remove the text column in a later upgrade, after checking reports and integrations as well as Dataverse dependencies. Rehearse it to find out whether it fits the release window.

## Rehearse, then cut over

Rehearse the same extract, transform and load sequence against a disposable target at least once before the real cutover, ideally more than once:

1. **Start from a known baseline.** Apply the release's solutions and configuration data, reset or rebuild the target, and record the starting state.
2. **Measure a sample or full load.** Record duration, throughput, failures and manual interventions; tune batches against target limits, not a developer workstation.
3. **Reconcile early.** Compare counts, key totals and business aggregates before users see the data; investigate exceptions rather than adjusting totals to match.
4. **Test with realistic users.** Sign in as representative roles, run key workflows and reports, check ownership and business-unit boundaries, and confirm flows behave. Test missing values, long text, large attachments and duplicates.
5. **Rehearse the cutover clock.** Include extraction windows, data freeze, load, reconciliation, smoke tests, approvals and communication; if rehearsal overruns, change the plan or window.

For cutover, freeze source changes or run a controlled delta load, confirm the target baseline, and run the rehearsed sequence with named owners. Log times, counts and decisions. If cutover fails, decide early whether to fix forward, restore or extend the window; a partly loaded target is not ready.

## Reconcile in layers

> [!IMPORTANT]
> **A successful migration job is not reconciliation.** Counts can match while owners, statuses, lookups, attachments or balances are wrong. Define the business checks that prove the data is usable before trusting the job's success message.

- **Row counts and control totals.** Compare counts per table and segment, plus sums or balances for financial and quantity fields; record why out-of-scope records were excluded.
- **Keys and relationships.** Confirm unique keys, no unintended duplicates or orphaned lookups, and that owner teams, business units and status values match agreed rules; check attachments and notes belong to the right records.
- **Business assertions.** Validate the rules users depend on — open cases have an owner, active accounts have the right segment, totals reconcile to source ledgers — and get the business owner to agree them.
- **Exception register.** Record every rejected, transformed or manually fixed row with source key, reason, owner and resolution. Re-run after corrections and keep the final report as release evidence.
- **User verification.** Have representative users confirm critical records and journeys, naming the exact target, extract date and migration run in the sign-off.

Review the report and exception register before go/no-go. After go-live, monitor duplicates, failed integrations, ownership and support tickets during hypercare. A migration is finished when the business can use the data and someone owns the exceptions.

### Why build 179 was rejected

The team rehearses the [payment terms change](release-story.md) on an access-restricted copy of production, with outbound connections pointed at test systems. The app has 412 suppliers:

| Old text | Suppliers | New term | Decision |
| --- | ---: | --- | --- |
| 30 days | 241 | Net 30 | Accept |
| Net 30 | 102 | Net 30 | Accept |
| 60 days | 46 | Net 60 | Accept |
| 30 EOM | 23 | None | Stop: nobody mapped it |

A developer's guess would be Net 30. Finance explains that "30 EOM" means 30 days from the end of the month, so guessing would have paid 23 suppliers on the wrong date. The development data only contained "30 days" and "Net 30", which is why nobody had seen it.

The term and mapping both ship in the package, so the team rejects 179, adds them in reviewed source and builds again. By then the number is 184. They reset the target to 171 and rehearse from the start: 343 Net 30, 46 Net 60, 23 end of month, none missing. Keep both reports. Don't fix the 23 by hand in the rehearsal environment, or you'll have proved a process that production won't follow.

![Migration lifecycle from mapping and baseline through rehearsal, freeze and cutover, reconciliation and sign-off or recovery, with exceptions looping back](assets/diagrams/migration-rehearsal-cutover-reconciliation.svg)

*Figure 1. Rehearse the same load sequence, cut over in a controlled window and reconcile until every exception has an owner and the business can use the data.*

## Keep the records out of your repository

Migration extracts, mappings, exception registers and reconciliation reports need the same care: code can live in source control, but records must not. Keep large or sensitive datasets out of Git, solutions, artefacts and logs, restrict access to migration outputs and agree retention.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Run a migration between staging and upgrade](https://alm4dataverse.github.io/stable/usage/writing-hooks/#choose-the-hook-point). Records in `data` load after upgrades finish, so a `dataMigrations` hook can't rely on them. Keep large or regulated moves outside the release.

[Rehearse the previous release followed by the candidate](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation). BUILD doesn't reset the environment or reconcile your records. Start from a known copy and don't let two builds share it.

## References and implementation resources

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — schema, export, import, logging and limitations.
- [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — commands, programmatic upserts and throttling.
- [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) — the declarative `.m4d` migration engine, its CLI, connectors and current maturity warnings.

## Related reading

- [Configuration data, assets and hooks](data-assets-hooks.md): the hook that runs a small migration.
- [Solutions](solutions.md#install-update-or-upgrade): the upgrade that removes the old column.
- [Recovery](recovery.md): decide what you'd restore before you start.
