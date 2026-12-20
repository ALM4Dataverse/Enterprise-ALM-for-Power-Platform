---
description: "Test data, shared validation environments and quality gates for Power Platform ALM: deterministic fixtures, isolation, gate placement and evidence."
---

# Test data, validation environments and quality gates

Tests are only as trustworthy as their data and their environment. A precise assertion against colliding, drifting fixtures teaches you nothing, and a gate placed after the expensive deployment it was meant to protect is theatre. This chapter covers the operating discipline underneath [testing and validation](testing-validation.md): where test data comes from, how shared validation environments interfere with each other, and where checks belong between pull request and production.

Two principles run through everything below. **Isolation before realism**: a check nobody else can disturb beats a realistic one that fails because another branch deployed into it — serialise, separate or rebuild the target until contention stops being the explanation. **Failures return to source**: a failed gate means a new reviewed change and a new build, never a retry of the same package or an edit to the target until it passes. Retrying hides defects; editing the target destroys the evidence.

## Managing test data and shared environments

Tests are only as trustworthy as their data and environment. Test data should be deterministic enough to assert on, isolated enough that parallel runs don't collide, and approved for its environment. Script-generated synthetic data is easiest to control and reset. Production copies need privacy and residency review, masking where necessary and a controlled process; never put production personal data in source control or lower environments without justification.

For isolation, use unique keys or prefixes per run, create fixtures through APIs or scripts, and clean up or recreate environments on a schedule. Seeding can use Configuration Migration Tool schemas, PowerShell modules such as `Rnwood.Dataverse.Data.PowerShell`, `pac data`, Dataverse Web API scripts or hooks. When hooks are shared with production deployments, make them target-aware so sample data is skipped in production, as shown in [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target). Keep test data out of production release artefacts unless it's genuinely production configuration.

Shared validation and test environments create hazards. A validation environment shared by several branches can receive concurrent imports, hooks and data changes that interfere with each other. It isn't reset automatically after validation, upgrades aren't reversed by a later baseline deployment, and its state drifts from production in ways that change what validation proves. Options include serialising runs, separate targets per active branch, deliberate refresh from a known baseline, and limited hook side effects. Managed Environments add governance such as checker enforcement, but don't make a shared environment an isolated test fixture.

Validation can also be destructive. Solution upgrades can remove components and data; app package installation can't be rolled back; migrations and hooks change records; flows can send real emails or call paid services. Prefer a disposable sandbox that's safe to rebuild; verify backups and restore procedures, and use test endpoints or disabled integrations for outbound actions. If a validation target must resemble production, treat resetting and refreshing it as a defined operation with an owner.

> [!WARNING]
> **Test data and validation can be destructive or sensitive.** Use synthetic or approved
> data, keep test data out of production artefacts, and prefer disposable targets where
> hooks, flows or migrations can send real messages or change records.

## Where checks run: pull request, scheduled, and release gates

Gates are most useful when they match the risk. Pull request checks should be fast and deterministic enough for every change; deployment validation should run against a realistic target before promotion; scheduled checks catch drift and regressions that change-based gates miss; release gates combine technical evidence with human approval and operational readiness.

![Validation and acceptance sequence from developer commit through pull request checks, Solution Checker, validation environment, test environment, business acceptance and production smoke checks](assets/diagrams/testing-sequence.svg)

*Figure 1. One release candidate moves from pull request checks through validation, testing, acceptance, and production, carrying evidence rather than being rebuilt at each stage.*

| Stage | Typical trigger | What it should prove | If it fails |
| --- | --- | --- | --- |
| Local and pre-commit | Developer action or hook | Code compiles, lint and unit checks pass | Fix before sharing; do not rely on local checks alone |
| Pull request CI | Commit or pull request | Packages build, static threshold and unit tests pass, reviews are present | Block merge via policy or ruleset; return reports |
| Build deployment validation | Branch build | Artefact imports or upgrades in a compatible environment, hooks complete | Fail the build; inspect target state before retrying |
| Integration and UI tests | Test deployment, nightly, or pre-release | Critical APIs, flows, and journeys work with seeded data and personas | Stop promotion, fix source, build again |
| Scheduled and continuous checks | Timer, drift comparison, alert | Environment still matches expectations, dependencies are supported, performance is stable | Investigate; correct the environment or release new code |
| Release and post-deployment | Approval and production deployment | Change is authorised, recovery is ready, smoke checks and monitoring confirm health | Pause promotion, recover or forward-fix, record the decision |

Figure 2 shows the feedback loop: every failed gate returns to a source fix and a new artefact. Retrying the same bad package, or editing a target so a check passes, hides the defect and creates drift.

![Validation gates from a branch change through fast checks, immutable artefact, deployment validation, integration testing, UAT approval and production smoke tests, with failures returning to source](assets/diagrams/testing-gates-flow.svg)

*Figure 2. Gates fail back to source changes and a new build; environment edits and repeated retries are not substitutes for fixing the artefact.*

Pre-deployment checks cover static findings, package composition, settings, identities, dependencies, backup readiness and target compatibility. Post-deployment checks observe solution versions and layers, process activation, connection and variable values, configuration data, hook results, smoke tests and monitoring. Both should produce evidence an approver can read without opening every log.

Keep observing separate from mutating. A read-only preflight earns its place because it can fail before anything changes: it answers "will this deployment work here, and can we prove it?" while the target is still untouched, and its failure leaves evidence instead of a half-applied release. Verification afterwards is a different question, answered by independent observation — installed versions, activated processes, applied values — not by repeating the deployment log's claim that it succeeded. The moment a check "fixes" the target so it can pass, it stops being a check and becomes an unreviewed change; that's why backup readiness belongs in preflight, before you need it. Tooling can automate any of this, but the ordering principle needs no product: observe first, mutate once the evidence says you may, then observe again.

Scheduled checks include drift comparison, role and DLP review, dependency and runner maintenance, inactive or failing flows, and periodic performance tests. Evidence should identify the exact build and environment, match the retention policy, avoid secrets or personal data, and tie to a release candidate for audit or incident use.

> [!TIP]
> **Map every gate to one risk.** If a check passes and no plausible failure becomes harder to

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

Seed data through the mechanisms that already travel with your release: declarative `data` entries for configuration and reference rows, Configuration Migration Tool schemas (guided setup can convert one into declarative entries), target-aware hooks, and `pac data` or a pinned PowerShell module such as `Rnwood.Dataverse.Data.PowerShell` for scripted seeding. Keep generation target-aware so shared hooks skip sample data in production, as [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) describes. BUILD validation runs the normal deployment, hooks included, against its validation environment — serialise shared use or give branches separate targets, and remember a baseline deployment doesn't reset or downgrade anything. Gate placement is configuration, not code edits: Playwright tests can run at `preExport`, `preDeploy` or `postDeploy`, and opt-in deployment assurance puts read-only preflight before mutation and verification after it. The checker, Environment Analysis and merge-gate mechanics are covered in [testing and validation](testing-validation.md).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Providers supply triggers, policies and environments natively; the data lifecycle and gate discipline below are yours to build in either custom route.

### Custom Azure DevOps pipeline

Azure DevOps natively provides build validation policies, environments with approvals and locks, and script steps for seeding and test execution. What you would have to build and maintain is the isolation story: per-branch or serialised validation targets with reset discipline, deterministic seed generation and cleanup that never touches production data, gate placement that runs fast checks on every pull request and slow ones before promotion, and evidence records tying each result to the exact build. Without shared templates, every repository reinvents that story differently.

### Custom GitHub Actions workflow

GitHub Actions natively provides required status checks and rulesets, environments with protection rules where the plan allows, and runners for test execution. Matching the baseline means building the same operating layer: reusable workflows that place gates consistently, ephemeral or serialised validation environments, fixture generation and cleanup, and retained reports per build identity. Plan limits on required reviewers then shape where your hard gates can live — a constraint to design around, not to discover after the first bypass.

## References and implementation resources

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) and [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) - disposable and recoverable test or validation targets.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - governance features, enforcement and licensing prerequisites.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools), [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) - capturing and moving configuration and test data.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) - permission and connector test controls.
- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies), [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) - gate placement controls on both providers.

## Related reading

- [Power Platform ALM testing and validation](testing-validation.md)
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md)
- [Building and validating a Power Platform release](build-process.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

