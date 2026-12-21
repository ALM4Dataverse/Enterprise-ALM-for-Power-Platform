---
description: "Test data, shared validation environments and quality gates for Power Platform ALM: deterministic fixtures, isolation, gate placement and evidence."
---

# Test data, validation environments and quality gates

Tests are only as trustworthy as their data and their environment. A precise assertion against colliding, drifting fixtures teaches you nothing. A gate placed after the expensive deployment it was meant to protect is theatre.

The operating discipline underneath [testing and validation](testing-validation.md) decides where test data comes from, how shared validation environments interfere with each other, and where checks belong between pull request and production.

Two principles run through it. **Isolation before realism:** a check nobody else can disturb beats a realistic one that fails because another branch deployed into it. Serialise, separate or rebuild the target until contention stops being the explanation.

**Failures return to source:** a failed gate means a new reviewed change and a new build, never a retry of the same package or an edit to the target until it passes. Retrying hides defects; editing the target destroys the evidence.

## Managing test data and shared environments

Test data should be deterministic enough to assert on, isolated enough that parallel runs do not collide, and approved for its environment. Script-generated synthetic data is easiest to control and reset. Production copies need privacy and residency review, masking where necessary, and a controlled process. Never put production personal data in source control or lower environments without justification.

For isolation, use unique keys or prefixes per run, create fixtures through APIs or scripts, and clean up or recreate environments on a schedule. Seeding can use Configuration Migration Tool schemas, PowerShell modules such as `Rnwood.Dataverse.Data.PowerShell`, `pac data`, Dataverse Web API scripts or hooks.

When hooks are shared with production deployments, make them target-aware so sample data is skipped in production, as [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target) describes. Keep test data out of production release artefacts unless it is genuinely production configuration.

Shared validation and test environments create hazards. A validation environment shared by several branches can receive concurrent imports, hooks and data changes that interfere with each other. It is not reset automatically after validation, upgrades are not reversed by a later baseline deployment, and its state drifts from production in ways that change what validation proves.

Options include serialising runs, separate targets per active branch, deliberate refresh from a known baseline, and limited hook side effects. Managed Environments add governance such as checker enforcement, but they do not make a shared environment an isolated test fixture.

Validation can also be destructive. Solution upgrades can remove components and data. App package installation cannot be rolled back. Migrations and hooks change records. Flows can send real emails or call paid services. Prefer a disposable sandbox that is safe to rebuild, verify backups and restore procedures, and use test endpoints or disabled integrations for outbound actions.

If a validation target must resemble production, treat resetting and refreshing it as a defined operation with an owner.

> [!WARNING]
> **Test data and validation can be destructive or sensitive.** Use synthetic or approved
> data, keep test data out of production artefacts, and prefer disposable targets where
> hooks, flows or migrations can send real messages or change records.

## Where checks run: pull request, scheduled, and release gates

Gates are most useful when they match the risk. Pull request checks should be fast and deterministic enough for every change. Deployment validation should run against a realistic target before promotion. Scheduled checks catch drift and regressions that change-based gates miss. Release gates combine technical evidence with human approval and operational readiness.

**Gate warnings manage exceptions, not noise.** A warning can be fixed or suppressed for a narrow scope with a recorded justification, owner and review date; an invalid or blanket suppression should remain visible. ALM4Dataverse's repository configuration warnings and scoped suppressions are **PREVIEW** capabilities; where available they report stable warning identifiers with documentation links so a team can act on them. A confirmation prompt is not a gate: it does not verify anything and should not be the only barrier protecting a high-impact target.

![Validation and acceptance sequence from developer commit through pull request checks, Solution Checker, validation environment, test environment, business acceptance and production smoke checks](assets/diagrams/testing-sequence.svg)

*Figure 1. One release candidate moves from pull request checks through validation, testing, acceptance and production, carrying evidence rather than being rebuilt at each stage.*

| Stage | Typical trigger | What it should prove | If it fails |
| --- | --- | --- | --- |
| Local and pre-commit | Developer action or hook | Code compiles, lint and unit checks pass | Fix before sharing; do not rely on local checks alone |
| Pull request CI | Commit or pull request | Packages build, static threshold and unit tests pass, reviews are present | Block merge via policy or ruleset; return reports |
| Build deployment validation | Branch build | Artefact imports or upgrades in a compatible environment, hooks complete | Fail the build; inspect target state before retrying |
| Integration and UI tests | Test deployment, nightly, or pre-release | Critical APIs, flows and journeys work with seeded data and personas | Stop promotion, fix source, build again |
| Scheduled and continuous checks | Timer, drift comparison, alert | Environment still matches expectations, dependencies are supported, performance is stable | Investigate; correct the environment or release new code |
| Release and post-deployment | Approval and production deployment | Change is authorised, recovery is ready, smoke checks and monitoring confirm health | Pause promotion, recover or forward-fix, record the decision |

Figure 2 shows the feedback loop: every failed gate returns to a source fix and a new artefact. Retrying the same bad package, or editing a target so a check passes, hides the defect and creates drift.

![Validation gates from a branch change through fast checks, immutable artefact, deployment validation, integration testing, UAT approval and production smoke tests, with failures returning to source](assets/diagrams/testing-gates-flow.svg)

*Figure 2. Gates fail back to source changes and a new build; environment edits and repeated retries are not substitutes for fixing the artefact.*

Pre-deployment checks cover static findings, package composition, settings, identities, dependencies, backup readiness and target compatibility. Post-deployment checks observe solution versions and layers, process activation, connection and variable values, configuration data, hook results, smoke tests and monitoring. Both should produce evidence an approver can read without opening every log.

Keep observing separate from mutating. A read-only preflight earns its place because it can fail before anything changes. It answers "will this deployment work here, and can we prove it?" while the target is still untouched, and its failure leaves evidence instead of a half-applied release.

Verification afterwards is a different question, answered by independent observation — installed versions, activated processes, applied values — not by repeating the deployment log's claim that it succeeded. The moment a check "fixes" the target so it can pass, it stops being a check and becomes an unreviewed change.

That is why backup readiness belongs in preflight, before you need it. Tooling can automate any of this, but the ordering principle needs no product: observe first, mutate once the evidence says you may, then observe again.

Scheduled checks include drift comparison, role and DLP review, dependency and runner maintenance, inactive or failing flows, and periodic performance tests. Evidence should identify the exact build and environment, match the retention policy, avoid secrets or personal data, and tie to a release candidate for audit or incident use.

> [!TIP]
> **Map every gate to one risk.** If a check passes and no plausible failure becomes harder to
> ship, the gate is costing time without buying control. Remove it, or replace it with one that
> fails on something you actually fear.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse makes test data and quality gates part of the same release flow. Declarative `data` entries carry natural keys, `dependsOn` ordering and `dataJobs.maxParallel`; target-aware hooks and pinned scripted loads handle the rest. A baseline deployment updates in place and resets nothing, so give validation its own environment or serialise shared use; place gates by cost — fast checks blocking merges, slow checks before promotion and read-only preflight before anything mutates.

To configure this, add each data entry in guided setup's data step (or in `alm-config.psd1`); Configuration Migration schemas convert into entries. Where the **PREVIEW** warning diagnostics are available, record scoped suppressions and justifications through guided setup or in `alm-config.psd1`; do not suppress broadly. Generate data per target and skip it in production. For more information see [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target).

## Implementing this in your own Azure DevOps or GitHub pipelines

Gate placement is pipeline structure: fast checks on every pull request, slow checks before promotion, read-only checks before anything mutates.

```yaml
# GitHub Actions: seed, test, and keep the evidence
jobs:
  validate:
    runs-on: windows-latest
    steps:
      - run: ./scripts/seed-test-data.ps1 -TargetEnvironment $env:TEST_URL   # deterministic, target-aware
      - run: ./tests/run-integration.ps1
      - uses: actions/upload-artifact@<full-commit-sha>
        if: failure()
        with: { name: gate-evidence, path: ./evidence }
```

Azure DevOps expresses the same order with stages: `dependsOn` the build, and keep the slow gate behind `condition: succeeded()`.

Seeded data must be deterministic and isolated, with unique prefixes per run and cleanup or disposable targets. A gate whose failures are really collisions trains everyone to ignore it. Publish evidence per build identity, and make failures return to source; retrying the same artefact or editing the target until it passes destroys the signal the gate exists to provide.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) and [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — disposable and recoverable test or validation targets.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — governance features, enforcement and licensing prerequisites.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools), [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — capturing and moving configuration and test data.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — permission and connector test controls.
- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies), [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — gate placement controls on both platforms.

## Related reading

- [Review and quality at agent speed](pro-code/review-and-quality.md)
- [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md)
- [Building and validating a Power Platform release](build-process.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
