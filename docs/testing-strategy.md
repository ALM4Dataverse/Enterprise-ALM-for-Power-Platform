---
description: "Build a Power Platform test portfolio, manage test data and shared environments, place checks in pull request and release gates, and see ALM's limits."
---

# A Power Platform testing strategy for ALM

A test portfolio only earns its keep when it fits how your app is built and what a failed gate lets through. Power Platform apps mix configuration, Power Fx, JavaScript, plug-ins, flows, integrations, data and permissions, so no single tool covers everything. This page covers the test layers, test data, where checks run and what ALM can and cannot prove, with implementation guidance for ALM4Dataverse — the primary enterprise route this book uses — and a capability comparison for custom Azure DevOps pipelines and custom GitHub Actions workflows. For the distinction between validation, testing and deployment success, see [Power Platform ALM testing and validation](testing-validation.md).

## A test portfolio for Power Platform

The familiar test pyramid still helps, but this mix of technologies means ordering checks by speed and cost: fast static checks on every change, slower environment tests before promotion, and human acceptance for judgement, risk and usability.

| Layer | What it answers | Typical tools or techniques | When and where |
| --- | --- | --- | --- |
| Static and packaging | Does the solution follow rules and pack correctly? | Solution Checker, compiler and linter output, package inspection | Every build and pull request; no target environment needed |
| Unit and component | Does custom code behave in isolation? | .NET test frameworks with a mocked Dataverse context, JavaScript and TypeScript tests | Developer machine and CI, on every commit |
| Dataverse integration | Do plug-ins, flows, rules, and APIs work with real data? | API tests against a dedicated environment; assertions on records, statuses, and messages | Pre-merge when feasible, and in validation or test environments |
| UI and end-to-end | Can a user complete critical journeys? | Test Studio for canvas apps; Playwright samples for canvas, model-driven, custom pages, and Gen UX | Nightly, pre-release, or post-deployment against seeded data |
| Performance and load | Does latency or throughput degrade under expected concurrency? | Scenario-based load tests with Azure Load Testing or another tool; telemetry | Periodically and before major releases |
| Security, roles, and data | Do personas see and change only what they should? | Negative tests with least-privilege users, role and field checks, DLP review, data assertions | Test environments with realistic personas; regression cycles |
| Acceptance and exploratory | Does the solution fit the business process and remain usable? | Azure Test Plans or similar; structured UAT and exploratory sessions | UAT environment before release approval |

A few platform-specific realities shape the portfolio:

- **Solution Checker is static analysis, not a test suite.** It checks unmanaged solutions against best-practice rules across web resources, plug-in registrations, flows, workflow activities and Power Fx; passing doesn't guarantee import because it can't know the target environment. Managed environments can warn or block imports with critical findings; review rule severity and exclusions.
- **Server-side code needs its own tests.** Dataverse ships no testing framework; official docs point to community frameworks such as FakeXrmEasy with a .NET test framework, which Microsoft doesn't support. Mocked unit tests catch logic mistakes quickly; fewer integration tests confirm behaviour against real Dataverse.
- **UI automation requires deliberate tool choice.** Test Studio is a low-code canvas app option limited by components, PCF controls, nested galleries and media controls. Test Engine was deprecated effective April 2026; Microsoft's replacement is the open-source Power Platform Playwright samples framework for canvas, model-driven, custom pages and Gen UX, with authentication helpers and CI/CD support. Focus UI tests on high-value journeys; selectors and data are costly to maintain.
- **Performance testing is not a casual pipeline step.** Well-Architected guidance recommends defined scenarios, gradual load, multiple test identities where appropriate, and avoiding request bursts that trigger throttling and distort results. Test with realistic data volume, not an empty developer environment.
- **Security needs negative tests.** Testing only as a System Administrator hides missing privileges, business unit scope errors and field-level security problems. Include one persona per major role, and confirm DLP policies and connectors match the environment.

## Managing test data and shared environments

Tests are only as trustworthy as their data and environment. Test data should be deterministic enough to assert on, isolated enough that parallel runs don't collide, and approved for its environment. Script-generated synthetic data is easiest to control and reset. Production copies need privacy and residency review, masking where necessary and a controlled process; never put production personal data in source control or lower environments without justification.

For isolation, use unique keys or prefixes per run, create fixtures through APIs or scripts, and clean up or recreate environments on a schedule. Seeding can use Configuration Migration Tool schemas, PowerShell modules such as `Rnwood.Dataverse.Data.PowerShell`, `pac data`, Dataverse Web API scripts or hooks. When hooks are shared with production deployments, make them target-aware so sample data is skipped in production, as shown in [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target). Keep test data out of production release artefacts unless it's genuinely production configuration.

Shared validation and test environments create hazards. A validation environment shared by several branches can receive concurrent imports, hooks and data changes that interfere with each other. It isn't reset automatically after validation, upgrades aren't reversed by a later baseline deployment, and its state drifts from production in ways that change what validation proves. Options include serialising runs, separate targets per active branch, deliberate refresh from a known baseline, and limited hook side effects. Managed Environments add governance such as checker enforcement, but don't make a shared environment an isolated test fixture.

Validation can also be destructive. Solution upgrades can remove components and data; app package installation can't be rolled back; migrations and hooks change records; flows can send real emails or call paid services. Prefer a disposable sandbox that's safe to rebuild; verify backups and restore procedures, and use test endpoints or disabled integrations for outbound actions. If a validation target must resemble production, treat resetting and refreshing it as a defined operation with an owner.

> [!WARNING]
> **Test data and validation can be destructive or sensitive.** Use synthetic or approved
> data, keep test data out of production artefacts, and prefer disposable targets where
> hooks, flows or migrations can send real messages or change records.

## Where checks run: PR gates, scheduled checks, and release gates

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

Scheduled checks include drift comparison, role and DLP review, dependency and runner maintenance, inactive or failing flows, and periodic performance tests. Evidence should identify the exact build and environment, match the retention policy, avoid secrets or personal data, and tie to a release candidate for audit or incident use.

> [!TIP]
> **Map every gate to one risk.** If a check passes and no plausible failure becomes harder to
> reach, replace it. If a failure mode has no cheap automated check, add monitoring or a
> manual control instead of pretending the gate covers it.

## What ALM can and cannot prove

Automation is bounded by what it observes. Being explicit about those bounds keeps teams from overstating a green pipeline.

| Claim | Can gates prove it? | Complementary control |
| --- | --- | --- |
| The package imports or upgrades | Yes, in a compatible validation environment | Keep it representative; confirm production prerequisites before release |
| The solution avoids static anti-patterns | Partially, via rules and thresholds | Rule review, code review, and runtime monitoring |
| Plug-in or script logic is correct | Only where tests assert it | Unit and integration tests with meaningful cases |
| Users complete business journeys | No | UI tests, exploratory testing, and UAT with real personas |
| Security and data policies are appropriate | Partially, via role and policy checks | Security review, DLP administration, access reviews, and audits |
| Performance meets expectations under load | No | Scenario-based load tests and production monitoring |
| A failed release can be reversed safely | No | Backups, restore rehearsals, and a tested recovery plan |
| Data is accurate, complete, and lawful | No | Data ownership, validation rules, reconciliation, and privacy review |

In short, ALM proves a specific artefact can be built, moved and applied under defined conditions. It doesn't prove the business process is satisfied, partners behave correctly or production traffic will be healthy; that needs testing, monitoring and human judgement.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

**PAC Solution Checker in BUILD.** When `solutionCheck.enabled` is true globally or per solution, BUILD runs `pac solution check` against packed solution zips before deployment validation. Findings at or above `solutionCheck.failThreshold` (default `Critical`) fail the build and stop validation deployment. Configuration covers geography, rule sets, exclusions, rule overrides and concurrency; reports include a summary Markdown file, aggregate JSON, per-solution output and a report artefact where supported. Guided setup enables Solution Checker automatically with BUILD validation unless you review the checker step. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#pac-solution-checker), [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check) and [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/).

**Deployment validation in BUILD.** A branch can name a validation environment. BUILD authenticates, checks `WhoAmI`, packages the artefact, and runs the normal deployment script from the artefact there, importing or upgrading solutions and running hooks; any import, upgrade or hook failure fails the build. An optional baseline release can deploy first so validation starts from the target's installed-solution baseline, but doesn't reset or downgrade the environment. One shared validation environment can serve several branches, so serialisation or separate targets matter. Successful validation proves deployment completed, not that end-user behaviour is correct. See [BUILD validation](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation), [Dataverse validation environment](https://alm4dataverse.github.io/stable/usage/building-releases/#dataverse-validation-environment) and [Optional baseline release](https://alm4dataverse.github.io/stable/usage/building-releases/#optional-baseline-release).

**Provider-side merge gates.** BUILD workflows trigger on pushes and branch builds; ALM4Dataverse doesn't create branch protection. Make validation a merge gate with an Azure DevOps build validation branch policy or a GitHub ruleset or required check on the BUILD status. On GitHub, BUILD triggers on pushes rather than `pull_request`, so merge-result validation needs a separate pull-request workflow. See [Use BUILD as a merge gate](https://alm4dataverse.github.io/stable/usage/building-releases/#use-build-as-a-merge-gate).

**Read-only comparison with Environment Analysis.** PREVIEW: COMPARE compares an environment with its last deployed and proposed builds, reporting drift and potential impact for solutions, data, settings, security, infrastructure and other items. Confirmed drift fails a scheduled or manual run; impact alone doesn't. The report doesn't simulate deployment and marks some areas not assessed or partially assessed. Scheduled analysis is off by default. See [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report) and [Environment analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis).

**What you still own.** ALM4Dataverse supplies no unit, UI or load tests, or UAT sign-off. Test data seeding and cleanup remain yours, often through scripts, hooks or environment automation. Hooks run during validation and must be safe against the validation target. Use the [troubleshooting guide](https://alm4dataverse.github.io/stable/usage/troubleshooting/) for checker, hook and import failures.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for test orchestration and gates, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a test control ALM4Dataverse doesn't provide, but the test layer and its evidence become your team's engineering product.

### Custom Azure DevOps pipeline

Azure DevOps natively provides the automation around tests: Azure Pipelines test tasks and script steps can run Pester, Playwright, API and data checks, TRX, JUnit or HTML results can be published as artefacts, branch policies can require validation, environments and approvals control promotion, and deployment history and run logs record what ran. Power Platform Build Tools adds `PowerPlatformChecker@2` and solution import, upgrade and publish tasks, so the checker and validation operations are available as building blocks.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform test layer around those primitives: configuration-driven Solution Checker settings, thresholds and report publication; a deployment-validation sequence that runs the packaged artefact, rendered settings and hooks via the normal deployment script in a disposable or serialised environment; consistent merge-gate wiring and evidence tied to the build identity; shared templates that keep test identities, data and smoke checks safe across repositories; and a drift-comparison equivalent to Environment Analysis that states its coverage limits honestly. Test authoring, test data lifecycle, result triage and post-deployment verification with representative roles remain yours in both routes.

### Custom GitHub Actions workflow

GitHub Actions natively provides workflows, reusable workflows and composite actions that can run Playwright, Pester, API and data checks, upload reports and logs as workflow artefacts, require status checks through rulesets, and gate promotion through environment protection where the plan supports it. Power Platform Actions such as `check-solution@v1`, `import-solution@v1`, `upgrade-solution@v1` and `publish-solution@v1`, plus the Power Platform CLI, provide the checker, import, upgrade and publish operations as building blocks.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform test layer: checker configuration, threshold enforcement and report retention; a reusable validation flow that renders deployment settings and runs the packaged artefact and hooks against a disposable or serialised environment without rebuilding; consistent required-check wiring and evidence tied to the tested commit and environment; plan-aware guidance for approval gates, including where recorded stage order must stand in for independent approval; and a drift-comparison equivalent to Environment Analysis with comparable scope and caveats. Functional tests, data isolation and representative-role smoke verification still belong to your team.

## References and implementation resources

- [Improve component performance, stability, and reliability with solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker), [Solution checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker), and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution).
- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) and [Power Platform Playwright samples overview](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview).
- [Recommendations for performance testing](https://learn.microsoft.com/en-us/power-platform/well-architected/performance-efficiency/performance-test).
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment), and [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data).
- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies), [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — branch, ruleset and provider tooling for validation gates on custom pipelines.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
