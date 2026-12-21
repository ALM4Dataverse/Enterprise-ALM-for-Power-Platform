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

![Migration lifecycle from mapping and baseline through rehearsal, freeze and cutover, reconciliation and sign-off or recovery, with exceptions looping back](assets/diagrams/migration-rehearsal-cutover-reconciliation.svg)

*Figure 1. Rehearse the same load sequence, cut over in a controlled window and reconcile until every exception has an owner and the business can use the data.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports safe migration rehearsal outside the release path. At BUILD it uses the branch's own validation environment (`validationEnvironment` in `alm-config.psd1`) or a disposable target you provide, and DEPLOY applies solutions and configuration around the migration. Reconcile counts, keys and business assertions into an owned exception register.

To configure this, add a validation environment for each rehearsing branch in guided setup's branch step (or as `validationEnvironment` in `alm-config.psd1`). A dedicated migration engine's run history becomes retained evidence, and preview comparison never substitutes for row-level proof. For more information see [data migration and reconciliation](data-migration-and-reconciliation.md) and [deployment assurance](https://alm4dataverse.github.io/stable/usage/deployment-assurance/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Rehearsal is a pipeline purpose, not a deployment step: the same extract, transform and load against a disposable target, timed, then reconciliation queries whose output you keep.

```yaml
# GitHub Actions — rehearsal workflow on a scratch environment
on: workflow_dispatch
jobs:
  rehearse:
    runs-on: windows-latest
    steps:
      - run: ./scripts/restore-baseline.ps1          # known starting state, every time
      - run: pac data import --environment $env:DATAVERSE_URL --data ./data/customers.zip
      - run: pwsh ./reconciliation/assert-counts.ps1 # non-zero exit fails the rehearsal
      - uses: actions/upload-artifact@<full-commit-sha>
        with: { name: reconciliation, path: ./evidence }
```

```yaml
# Azure DevOps — lock the target during cutover, publish reconciliation as an artefact
- job: Cutover
  environment: PROD
  steps:
  - pwsh: pac data import --environment $(DATAVERSE_URL) --data ./data/customers.zip
  - pwsh: ./reconciliation/assert-counts.ps1
  - publish: ./evidence
    artifact: reconciliation
```

Provisioning and resetting rehearsal targets is the expensive part and neither platform does it for you. The cutover clock — freeze, delta load, smoke tests, sign-off — is a runbook the pipeline merely timestamps. If rehearsal overruns its window, change the plan; a pipeline that hides that fact is worse than none.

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

