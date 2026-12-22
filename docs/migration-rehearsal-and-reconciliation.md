---
description: "Migration rehearsal, cutover and reconciliation for Dataverse data: baseline, timed load, layered evidence, exception register and go/no-go honesty."
---

# Migration rehearsal, cutover and reconciliation

A migration plan that has never moved real volumes against a realistic target is a hypothesis. Rehearsal is where the hypothesis gets its timings, failure modes and human steps tested while they are still cheap to fix: the same extract, transform and load sequence, against a disposable target, with representative users and the clock running. Cutover then becomes a repeat of a proven performance rather than a first night.

Reconciliation is the other half of the honesty. Counts agreeing proves little on its own; keys, relationships, business assertions and named exceptions prove the data is complete and usable. A migration is finished when the business can use the data and someone owns every exception — not when the load finishes without an error message.

Rehearsal, cutover and that evidence are set out below. For choosing the mechanism and planning the movement, see [Data movement, migration and reconciliation](data-migration-and-reconciliation.md).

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

### Why build 184 failed its first rehearsal

| Cases by owner | Expected | Loaded | Decision |
| --- | ---: | ---: | --- |
| North | 60 | 59 | Find the missing case |
| South | 40 | 41 | Check the unexpected owner |
| Total | 100 | 100 | Hold cutover |

The rehearsal fixture mapped one owner to the wrong team. The data owner corrected that input outside the release package. The team reset the target, ran the same build again and retained both reports. The data owner can accept a documented cosmetic discrepancy. Wrong access, missing records or too little time left to recover means stop. Agree those limits before starting the clock.

![Migration lifecycle from mapping and baseline through rehearsal, freeze and cutover, reconciliation and sign-off or recovery, with exceptions looping back](assets/diagrams/migration-rehearsal-cutover-reconciliation.svg)

*Figure 1. Rehearse the same load sequence, cut over in a controlled window and reconcile until every exception has an owner and the business can use the data.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports safe migration rehearsal outside the release path. At BUILD it uses the branch's own validation environment (`validationEnvironment` in `alm-config.psd1`) or a disposable target you provide, and DEPLOY applies solutions and configuration around the migration. Reconcile counts, keys and business assertions into an owned exception register.

To configure this, add a validation environment for each rehearsing branch in guided setup's branch step (or as `validationEnvironment` in `alm-config.psd1`). A dedicated migration engine's run history becomes retained evidence, and preview comparison never substitutes for row-level proof. For more information see [data migration and reconciliation](data-migration-and-reconciliation.md) and [deployment assurance](https://alm4dataverse.github.io/stable/usage/deployment-assurance/).

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps Services, configure approvals and an exclusive lock on `PROD` outside YAML. This deployment job assumes a pool and a verified `release` Pipeline Artifact from this run. The example script is yours: authenticate with the scoped identity, check the business freeze, load, write a sanitised report and exit non-zero on mismatch. Replace the names and paths with yours.

```yaml
jobs:
- deployment: Cutover
  environment: PROD
  strategy:
    runOnce:
      deploy:
        steps:
        - download: current
          artifact: release
        - pwsh: |
            New-Item -ItemType Directory -Force -Path "$(Pipeline.Workspace)/evidence"
            & "$(Pipeline.Workspace)/release/cutover.ps1" -ReportPath "$(Pipeline.Workspace)/evidence"
        - publish: '$(Pipeline.Workspace)/evidence'
          artifact: reconciliation-$(System.JobAttempt)
          condition: succeededOrFailed()
```

In GitHub Actions, gate the job with the production environment. Run the same script and use a pinned `actions/upload-artifact` step with `if: ${{ !cancelled() }}` and `if-no-files-found: error`. Keep a failed check failed. Deliberately swap a test owner and confirm the job blocks promotion but retains the discrepancy. A cancelled runner may never publish; persist checkpoints separately for recovery.

## References and implementation resources

- [Azure DevOps deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-deployment?view=azure-pipelines) and [exclusive locks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — job structure and protected resources.

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [create a schema](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) - schema, export, import, logging and limitations.
- [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) and [service protection limits](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) - commands for rehearsal loads and the throttling they must respect.
- [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) - declarative migration definitions, run history and recovery, with current maturity limits.
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse carries in-release, and where the separate migration process begins.

## Related reading

- [Data movement, migration and reconciliation](data-migration-and-reconciliation.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
