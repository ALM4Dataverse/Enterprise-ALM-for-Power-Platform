---
description: "Plan safe Dataverse data movement, migration and reconciliation with ALM4Dataverse: ETL choices, ordering, retry safety, rehearsal, cutover and evidence."
---

# Data movement, migration and reconciliation

Once a release carries more than solution metadata, hard questions start. Should a reference row be declarative or a script? What happens if a job times out halfway through? Who owns the exported JSON, the hook script and the state in your repository? And how do you move business records into production with evidence users and auditors trust?

This chapter covers safe data movement alongside a release, then planning, rehearsal, cutover and reconciliation for migration. ALM4Dataverse is the primary route; custom Azure DevOps pipelines and custom GitHub Actions workflows are compared at the end. For packaging configuration data, assets and hooks, see [data, configuration and hooks in a release](data-assets-hooks.md).

## Declarative, imperative or external ETL

Every piece of content has a shape and lifecycle. **Declarative configuration** relies on repeatable upserts with explicit matching keys. **Imperative scripts or hooks** fit conditionals, transformations, cross-system calls or schema transitions. **External extract, transform and load (ETL)** fits volume, history, scheduling and integration outside Dataverse.

![Routing content into Dataverse solutions, declarative configuration export, imperative scripts or release hooks, or external ETL, with coordinated deployment and target verification](assets/diagrams/data-asset-routing.svg)

*Figure 1. Classify content by shape and lifecycle before choosing declarative configuration, imperative scripting or an external data process.*

| Aspect | Declarative configuration data | Imperative script or hook | External ETL or integration |
| --- | --- | --- | --- |
| Best for | Small structured reference rows | Transformations, conditionals, schema steps, custom APIs | Volume, recurring sync, master data, history |
| Repeatability | Keys match; upserts; deletes reversed | Author designs idempotency and order | Integration keys; workflow manages order |
| Fit boundary | Small rows the app needs | Release-specific transitions and custom work | Continuous data, migrations, warehouse loads |

The boundary is not absolute. Declarative approaches still need identity design: primary keys differ between environments, so use natural keys and explicit matching, and omit cyclic lookups on the first pass. The `data` setting supports `idProperties`, `matchOn`, `ignoreProperties`, `noUpdateColumns` and deletion markers; see [version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/#use-natural-keys).

## Ordering, idempotency and retry safety

Ordering mistakes cause deployments that succeed halfway and then fail. A safe sequence is:

1. Confirm target identity, permissions and environment settings.
2. Apply infrastructure and prerequisites that solutions or data depend on.
3. Import or upgrade solutions in dependency order.
4. Run schema-transition migrations after the upgrade applies while old and new schema coexist: expand additively, backfill idempotently, verify, then remove old schema in a later release; see [changing schema during an upgrade](#changing-schema-during-an-upgrade).
5. Publish customisations and activate processes.
6. Apply configuration data in dependency order, process removals in reverse order, then run post-deployment logic and verification.

Retry safety asks what happens if a step runs twice or stops between steps. Upserts should match logical records without duplication; deletes should tolerate an absent row; scripts should check for completed work and fail on unexpected state. A timeout does not prove the server stopped, so confirm target state before retrying; see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [recovery](recovery.md).

> [!WARNING]
> **Removing rows is a production data change.** Ignore removals, deactivate records or delete only after testing repeated runs and state transitions in a non-production environment.

## Privacy, secrets and ownership

Configuration data is still data. Before exporting a table, decide who owns it, why each column is needed, whether it holds personal information and how long it stays in repository history; prefer synthetic values in tests and examples.

Assets are executable deployment content. Hook scripts, templates and portal files can change environments using pipeline credentials, so restrict write access, review changes like code, pin dependencies and keep credentials out. Exported JSON, Terraform state, variable files and build output can hold sensitive values; filename filters are not a substitute for keeping secrets out of Git. Assign every data set, module, template and hook an owner, test approach and recovery responsibility.

Migration extracts, mappings, exception registers and reconciliation reports need the same care: code can live in source control, but records must not. Keep large or sensitive datasets out of Git, solutions, artefacts and logs, restrict access to migration outputs and agree retention.

## Separate migration from deployment

Data movement spans more than a one-off migration. Classify what is moving:

- **Configuration data** is the small set of rows the application needs to behave correctly: categories, templates, queues, service-level agreement items and reference lists. It can travel as declarative configuration data in a release artefact using natural keys and repeatable upserts; see [configuration and reference data](data-assets-hooks.md#configuration-and-reference-data).
- **Business data** is the records users create and maintain: accounts, contacts, cases, orders, projects, activities, notes and attachments. It belongs in a migration or integration process with its own owner, mapping, cutover plan and reconciliation.
- **Ongoing integrations** keep systems synchronised after go-live. They are not a one-way migration and should not be scheduled as a cutover job.

A release may contain all three, with different jobs, failure modes and evidence. Configuration data usually travels with deployment; business data rarely can. Migration sits beside ALM rather than inside a solution package: schema and configuration arrive through solutions, while business records arrive through a process with its own scope, source control, rehearsal and evidence. A release-night script is how teams discover half-loaded lookups, duplicates, wrong owners and no proof of what transferred.

## Plan the migration before choosing a tool

A migration plan names the migration owner, business approver, operator and exception owner, and answers these questions:

- **Sources of truth.** List systems, extracts and owners; record which field wins when sources disagree and who resolves conflicts.
- **Scope.** Decide what is deliberately left behind: historic closed records, audit history and archived cases may stay in a read-only archive. Document exclusions.
- **Mapping.** Map every target table, column, option set, lookup and owner field; decide how natural keys match records, teams and roles are assigned and statuses are represented.
- **Target state.** Greenfield, an environment holding reference data, and a live system need different controls; existing rows may need deduplication, merging or update-in-place logic.
- **Dependencies.** Load parents and reference rows before children, teams and business units before owners, and resolve lookups after targets exist; handle cycles in two passes.
- **Volumes and timings.** Estimate rows, throughput and cutover time with realistic data; API limits, asynchronous jobs, plug-ins, flows and duplicate detection affect throughput.
- **Business logic.** Creating records triggers plug-ins, workflows, cloud flows, rollup fields and integrations. Design around them, disable automations through a controlled runbook or stage data and enable them afterwards; never leave controls disabled.

> [!IMPORTANT]
> **A successful migration job is not reconciliation.** Counts can match while owners, statuses, lookups, attachments or balances are wrong. Define the business checks that prove the data is usable before trusting the job's success message.

## Changing schema during an upgrade

Upgrading an app can change the schema underneath live records: a column splits or merges, text becomes a lookup, option values change or a new table replaces an old one. Dataverse upgrades in place while older apps and integrations may expect the old shape, and redeploying an older solution will not restore removed data. Use expand-migrate-contract across releases:

1. **Expand.** Add new columns, tables or relationships alongside old ones; keep old paths working and remove nothing.
2. **Migrate idempotently.** Move values while both schemas exist: map old values to the new model, upsert by natural or alternate key, checkpoint batches and fail loudly with safe logs so a rerun can resume.
3. **Verify and switch.** Reconcile counts, mapped values, lookups, owners and totals; test the new code path; then switch apps, flows and integrations in a reviewed release.
4. **Contract.** Remove old columns or tables in a later release once the new path is trusted; redeploying an older package will not bring removed data back.

A deployment migration hook fits the middle step, not expand or contract. Make it target-aware and version-guarded: hooks also run during validation and import, and retries can call them again after a timeout. Check the upgrade and migration marker before moving batches. Keep huge migrations in a separate process and record moved rows and exceptions as evidence. See [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and [testing and validation](testing-validation.md).

## Choose a load strategy and tooling

There is no single Dataverse migration tool for every volume and shape. Match the mechanism to the dataset:

| Approach | Fits well | Watch out for |
| --- | --- | --- |
| Configuration Migration Tool and `pac data` | Configuration and reference rows, lookup tables, small to medium datasets | Not a bulk migration engine; test schemas, filters, keys and idempotency |
| Dataverse Web API, SDK or `pac` scripts | Controlled transformations, upserts using alternate keys, orchestrating business logic and retries | Team owns throttling, batching, errors, retries and performance; plug-ins slow large loads |
| Dataflows, Azure Data Factory, Synapse or Fabric ETL | Large, historical or recurring datasets; complex joins, transformations and incremental loads | Identity, network access, mapping, error rows, monitoring and data residency add design work |
| Dual-write or integration platform | Ongoing synchronisation with Finance and Operations or another system | Not a one-off migration; sequencing, ownership and conflicts must be designed |
| Declarative migration engine such as Migration4Dataverse | Reviewable migration definitions run as a separate, rehearsed step with checkpoints and captured row errors | Check maturity and connector coverage first; run it as its own evidenced step, not a deployment hook |

Version extract queries, mappings, transformation code and import configuration like deployment code, and record tool versions and extract timestamps. Keep one-off migration scripts out of permanent hooks: hooks run during validation, import and retries.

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

ALM4Dataverse treats the release as a composite artefact and provides two data-movement mechanisms: the declarative `data` setting for configuration and reference records, and the `dataMigrations` hook for bounded schema-transition work during an upgrade.

**Configuration data through `data`.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders. DEPLOY, IMPORT and build deployment validation apply records in configured order after customisations are published, process deletion markers in reverse dependency order, then run `postDeploy`. Entries support column selection, filters, FetchXML, natural keys (`idProperties`, `matchOn` fallbacks, `ignoreProperties`, `noUpdateColumns`), deletion options (`delete`, `deactivate`, `none` or a scriptblock), dependency-aware parallel jobs and `dataJobs.maxParallel`; break circular lookups with `ignoreProperties` and set them in a later entry. The setting is for application-owned configuration, not an environment backup or migration service. Environment Analysis (**PREVIEW**) reports identifiers and changed columns, not all values, marks ambiguities and file columns unassessed; verify findings in the target.

**Migration hook through `dataMigrations`.** It runs during DEPLOY, IMPORT and BUILD validation after solutions are staged and before upgrades are applied in staged multi-solution managed deployments. A single solution uses `Auto` mode, which may complete its upgrade before this hook, so do not assume removed components remain available; design a staged release when old components are needed. Use the hook for bounded, idempotent old-to-new schema movement, not a one-off business cutover. Guard on target environment, schema version and migration state.

**Hooks caveats.** Deployment hooks also run during build deployment validation, IMPORT and retried deployments, and skipping an unchanged solution import does not skip surrounding hooks. A timeout does not prove the server stopped. Hooks are trusted PowerShell you own, with no automatic rollback; package every script through `assets` or a data folder, declare extra modules in `scriptDependencies` so they are version-locked with the build, and rebuild after a hook change. Environment Analysis never runs hooks and marks their effects unassessed.

Keep large, one-off or regulated migrations in a separate process with their own reconciliation and approval evidence; ALM4Dataverse deploys the schema, configuration and code around that release. It does not replace ETL, master data management or end-to-end tests. A separate declarative migration engine such as [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) fits that slot — its `.m4d` definitions, named connections and run history are reviewable and resumable — but treat it as an externally evidenced migration with its own reconciliation sign-off, not as an in-release hook, and check its current maturity limits before any production use. See [data, configuration and hooks in a release](data-assets-hooks.md), [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative data for small structured rows, a hook only for release-specific logic and external integration for large or continuous movement.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route and provides the configuration data contract, migration hook and deployment records described above. Custom Azure DevOps pipelines and custom GitHub Actions workflows achieve similar outcomes only by composing provider tasks or actions with your own ordering, guards, idempotency and evidence steps. See [tools and building blocks](tools-and-building-blocks.md).

### Custom Azure DevOps pipeline

Azure Pipelines provides templates, environments with approvals and checks, variable groups, service connections and deployment history. Power Platform Build Tools adds `PowerPlatformImportSolution@2`, holding-solution import, `PowerPlatformApplySolutionUpgrade@2`, `PowerPlatformBackupEnvironment@2` and `PowerPlatformImportData@2`, with `pac data` and Dataverse APIs for custom steps. These move whole schemas or data sets; they provide no per-solution declarative data contract tied to build identity and solution order, and no migration hook lifecycle around staged upgrades. To match ALM4Dataverse you would build and maintain configured data entries with matching and deletion options; ordering that applies data after schema publishing and reverse-order removals; build and deployment validation and idempotent reruns; a guarded migration step with reconciliation, labelling, version capture and forward-fix runbooks; a comparison limited to identities and changed columns; concurrency protection; evidence; and production data out of Git.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, environments with protection rules and reviewers, variables and secrets, OIDC federation, artefacts and Releases. Microsoft's Power Platform Actions add `import-solution@v1`, `upgrade-solution@v1`, `backup-environment@v1`, `import-data@v1` and `export-data@v1`, with `pac data` and `pac admin backup`, using Configuration Migration Tool schemas and packages. They lack the same declarative data contract linked to build identity and solution order, migration hook lifecycle and locked script dependencies. To match ALM4Dataverse you would build and maintain configured data entries with matching and deletion options; ordering including reverse-order removals; build and deployment validation and idempotent reruns; guarded migration jobs around staged upgrades, CMT schema handling, checksums, reconciliation and evidence; a comparison report limited to identities and changed columns; and rehearsal against restored copies. Imports need stable keys, upsert configuration, target scoping and a concurrency lock, production data stays out of Git, and you own action pinning and workflow maintenance.

## References and implementation resources

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [create a schema](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data), [import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) and [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — schema, export, import, logging and limitations.
- [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data), [Dataverse Web API](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview), [Organization service](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) and [service protection limits](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — commands, programmatic upserts and throttling.
- [Environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [pre-populate connection references and environment variables](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — target configuration outside migration code.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions.
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — `data`, hooks, deployment sequence and limits.
- [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) — the declarative `.m4d` migration engine, its CLI, connectors and current maturity warnings.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Managing release artefacts](artifact-management.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Data, configuration and hooks in a release](data-assets-hooks.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Recovery](recovery.md)
- [Glossary](glossary.md)
