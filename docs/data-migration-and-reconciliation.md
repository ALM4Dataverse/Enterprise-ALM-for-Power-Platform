---
description: "How to plan and deliver reliable Dataverse data migration and reconciliation: scope, mapping, load strategy, rehearsal, cutover and evidence."
---

# Dataverse data migration and reconciliation in ALM

Configuration and reference data can usually travel with a deployment; business data rarely can. Master records, transactions, attachments, ownership, statuses and history often come from an old system, spreadsheets or another Dataverse environment, and must arrive in production in a state users and downstream processes can trust.

Data migration sits beside ALM rather than inside a solution package. The schema and configuration arrive through solutions; the business records arrive through a migration process that needs its own scope, source control, rehearsal and evidence. Treating migration as a one-off release-night script is how teams discover half-loaded lookups, duplicates, wrong owners and no proof of what transferred. The implementation tabs at the end show how each enterprise route places migration tasks around solution deployment.

## Separate migration from deployment

Start by classifying what is moving:

- **Configuration data** is the small set of rows the application requires to behave correctly: categories, templates, queues, SLA items and reference lists. It can travel as declarative configuration data in a release artefact, using natural keys and repeatable upserts; see [Configuration and reference data in ALM](artifacts/configuration-reference-data.md).
- **Business data** is the records users create and maintain: accounts, contacts, cases, orders, projects, activities, notes and attachments. It belongs in a migration or integration process with its own owner, source mapping, cutover plan and reconciliation.
- **Ongoing integrations** keep data synchronised between systems after go-live. They are not a one-way migration and shouldn't be scheduled as a cutover job.

A release may contain all three, with different jobs, failure modes and approval evidence. Keep large or sensitive datasets out of Git, solutions, artefacts and deployment logs: migration code can live in source control; the records must not.

## Plan the migration before choosing a tool

A migration plan answers these questions:

- **What are the sources of truth?** List source systems, extracts, spreadsheets and owners, and record which field wins when sources disagree and who resolves conflicts.
- **What is in scope, and what is deliberately left behind?** Historic closed records, audit history, old attachments and archived cases may be retained in a read-only archive rather than migrated. Document exclusions so nobody expects them in the new system.
- **How does the target schema map to the source?** Map every target table, column, option set, lookup and owner field; decide how natural keys match records, how business units, teams and security roles are assigned, and how statuses and transitions are represented.
- **Is the target empty or live?** A greenfield migration, an environment already holding reference data and a live system with records need different controls; existing rows may need deduplication, merging or update-in-place logic.
- **What depends on what?** Load parents and reference rows before children, teams and business units before owners, and resolve lookups after their targets exist; handle cyclic lookups in two passes rather than temporary keys.
- **What are the volumes and timings?** Estimate rows, attachments, throughput and total cutover time with realistic data; API limits, asynchronous jobs, plug-ins, flows and duplicate detection all affect throughput.
- **What business logic will fire?** Creating records can trigger plug-ins, workflows, cloud flows, rollup fields and integrations. Design around them, temporarily disable selected automations through a controlled runbook, or stage data and enable automations afterwards; never leave controls disabled after cutover without a restore check.

> [!IMPORTANT]
> **A successful migration job isn't reconciliation.** Row counts can match while owners, statuses, lookups, attachments or balances are wrong. Define the business checks that prove the data is usable before you trust the job's success message.

## Changing schema during an upgrade

Upgrading an existing app can change the schema underneath live records: a column splits or merges, text becomes a lookup, option values change, or a new table replaces an old one. Deploying that as one destructive change is risky. Dataverse upgrades components in place while older apps, flows and integrations may still expect the old shape, and redeploying an older solution won't restore removed data.

Use an expand-migrate-contract sequence across releases:

1. **Expand.** Add new columns, tables or relationships alongside old ones; keep old paths working and remove nothing yet.
2. **Migrate idempotently.** Move values while both schemas exist. Read old values, map them to the new model, upsert by natural or alternate key, and checkpoint batches. Check what's already migrated, avoid duplicate side effects from plug-ins and flows, and fail loudly with safe logs so a rerun can resume.
3. **Verify and switch.** Reconcile counts, mapped values, lookups, owners and business totals; test the new code path; then switch apps, flows and integrations in a reviewed release.
4. **Contract.** Remove old columns or tables in a later release once the new path is trusted. Removal is destructive and redeploying an older package won't bring the data back.

A deployment migration hook fits the middle step, not the expand or contract steps. Make it target-aware and version-guarded: hooks also run during validation and import, and a retried deployment can call them again after a timeout. Check that the solution upgrade completed and check a migration marker or data state before moving batches. Keep huge or long-running business migrations in a separate process instead of holding a deployment open, and record moved rows and exceptions with the release evidence. See [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and [Testing and validation](testing-validation.md).

## Choose a load strategy and tooling

There is no single Dataverse migration tool that suits every volume and shape of data. Match the mechanism to the dataset:

| Approach | Fits well | Watch out for |
| --- | --- | --- |
| Configuration Migration Tool and `pac data` | Configuration and reference rows, lookup tables, small to medium datasets that follow a schema | Not a general bulk migration engine; schema definitions and filters need testing; check natural keys and idempotency before reruns |
| Dataverse Web API, SDK or `pac` scripts | Controlled transformations, upserts using alternate keys, orchestrating business logic and retries | Team owns throttling, batching, error handling, retry safety and performance; API limits and plug-ins slow large loads |
| Dataflows, Azure Data Factory, Synapse or Fabric ETL | Large, historical or recurring datasets; complex joins, transformations and incremental loads | Identity, gateway/network access, mapping, error rows, monitoring and data-residency review are additional design work |
| Dual-write or integration platform | Ongoing synchronisation with Finance and Operations or another system | Not a one-off migration; sequencing, ownership and conflict handling must be designed |
| Manual import and data entry | Very small corrections or late additions | Error-prone, hard to reconcile and almost impossible to repeat consistently |

Version extract queries, mappings, transformation code and import configuration like deployment code, and record tool versions and extract timestamps. Keep one-off migration scripts separate from permanent deployment hooks: hooks run during validation, import and retries, so a destructive script in a hook can run somewhere it shouldn't.

## Rehearse, then cut over

Migrations improve by rehearsal. Run the same extract, transform and load sequence against a disposable target at least once before the real cutover, ideally more than once:

1. **Start from a known baseline.** Apply the solutions and configuration data the production release will use, reset or rebuild the target, and record the starting state.
2. **Run a sample or full load and measure.** Record duration, throughput, failures and manual interventions; tune batches and workers against target limits, not a developer workstation.
3. **Reconcile early.** Compare counts, key totals and business aggregates before users see the data, and investigate exceptions rather than adjusting totals to match.
4. **Test with realistic users and processes.** Sign in as representative roles, open records, run key workflows and reports, check ownership and business-unit boundaries, and confirm flows and integrations behave. Test exceptions too: missing optional values, long text, special characters, large attachments and duplicate candidates.
5. **Rehearse the cutover clock.** Include extraction windows, data freeze, preparation, load, reconciliation, smoke tests, approvals and communication. If rehearsal overruns, change the plan or the window rather than hoping production is faster.

For the real cutover, freeze source changes or run a controlled delta load, confirm the target schema and configuration baseline, and run the rehearsed sequence with named owners. Keep a log of start and finish times, counts and decisions. If cutover fails, decide early whether to fix forward, restore or extend the window; a partly loaded target isn't ready because most rows arrived.

## Reconcile in layers

Reconciliation is the evidence that migration worked. Use several layers, because each catches different mistakes:

- **Row counts and control totals.** Compare source and target counts per table and segment, plus sums, averages or balances for financial and quantity fields; record why out-of-scope records were excluded.
- **Key and relationship checks.** Confirm unique keys, no unintended duplicates or orphaned lookups, and that owner teams, business units and status values match the agreed rules; check attachments and notes belong to the right records with expected counts and sizes.
- **Business assertions.** Validate the rules users depend on — open cases have an owner, active accounts have the right segment, totals reconcile to source ledgers, dates fall in expected ranges — and get the business or product owner to agree them.
- **Exception register.** Record every rejected, transformed or manually fixed row with its source key, reason, owner and resolution. An empty exception list is rare; an unmanaged one is a risk. Re-run the migration after corrections and keep the final reconciliation report with the release evidence.
- **User and smoke verification.** Have representative users confirm critical records and journeys in the target. Name the exact target, extract date and migration run in the sign-off, and keep the report with the build and approval records.

Schedule the reconciliation report and exception register for review before go/no-go. After go-live, monitor duplicate detection, failed integrations, record ownership and support tickets during the hypercare period. A migration isn't finished when the job completes; it's finished when the business can use the data and someone owns the exceptions.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse provides a `dataMigrations` hook at the migration point in deployment, after solutions upgrade and before later deployment steps, alongside general deployment hooks. Use it for bounded, idempotent old-to-new schema data movement during an upgrade, not for a one-off business-data cutover. Because deployment hooks also run during BUILD validation, IMPORT and retried deployments, guard on the target environment, schema version and migration state before moving anything.

    Configuration and reference data also travel through the `data` setting, which uses natural keys and deletion markers to make small, repeatable configuration movement safe. Keep large or one-off business migrations in a separate process with their own reconciliation and approval evidence, and use ALM4Dataverse to deploy the schema, configuration and code around that release. See [Configuration and reference data](artifacts/configuration-reference-data.md), [Data, assets and hooks](data-assets-hooks.md), [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md), and [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Put schema changes in managed solutions and run data migration as its own ordered step after the solution upgrade: import with `PowerPlatformImportSolution@2`, staging with `HoldingSolution: true` and applying with `PowerPlatformApplySolutionUpgrade@2` when upgrading, then run the migration step. Use `PowerPlatformBackupEnvironment@2` before a destructive production change, take row counts or a reconciliation report before and after, and run `PowerPlatformImportData@2` or a reviewed PowerShell or Web API script with stable keys and idempotent checks. Don't hide large business-data loads inside solution import.

    Record the schema version, script version, commit, backup label, row counts and reconciliation result with the pipeline run. Rehearse the upgrade and migration against a copy of production, including rerunning the migration script and testing the forward-fix plan.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Deploy the managed solution with `import-solution@v1` and `upgrade-solution@v1`, then run data migration in a separate workflow job. Run `backup-environment@v1` or `pac admin backup` before destructive changes, and run idempotent scripts or `import-data@v1` with Configuration Migration Tool schemas.

    Record row counts, checksums, before-and-after reconciliation, the backup label and the script commit in the workflow summary and attach the evidence to the environment deployment. Rehearse on a restored copy, test repeating the migration, and remember that redeploying an earlier solution doesn't reverse a data migration.

## References and implementation resources

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) — schema-based configuration data movement.
- [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data` export and import commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic data creation and upsert patterns.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — throttling behaviour to design into load throughput and retry handling.
- [Environment variables in Power Platform solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — keeping source and target endpoints out of migration code and artefacts.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — per-environment configuration for the release around a migration.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup and restore prerequisites before cutover.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Azure DevOps tasks and GitHub Actions for backup, solution and data steps in custom pipelines.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Moving data and assets safely in ALM](data-movement-principles.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Data, assets and hooks by approach](data-assets-approaches.md)
- [Configuration and reference data in ALM](artifacts/configuration-reference-data.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Environment roles and topology](environment-topology.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Glossary](glossary.md)
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
