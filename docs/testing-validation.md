---
description: "Compare validation, testing and deployment success in Power Platform ALM, covering test portfolios, test data, gates, limits and provider routes."
---

# Power Platform ALM testing and validation

A successful deployment proves that a pipeline imported a package and completed its steps. It doesn't prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

This chapter separates validation, testing and deployment success, covers the test portfolio, test data and where checks run, then explains how ALM4Dataverse — the primary enterprise implementation route this guide uses — adds checks and gates and compares custom Azure DevOps pipelines and custom GitHub Actions workflows on native capability and extension work. [Approaches compared](approach-comparison.md) covers the wider landscape.

## Validation, testing, and deployment success are different

**Validation** asks whether an artefact is fit to enter an environment: static analysis, package and dependency checks, settings checks, and an import or upgrade into a representative target. **Testing** asks whether behaviour matches expectations. **Deployment success** is only the pipeline record that automation completed; as [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) notes, a success tag records completion of automation, not functional acceptance testing. Figure 1 shows gates from pull request to production; each reduces a specific risk, and none replaces the others.

![Quality gates from pull request checks through build validation, testing, business acceptance, and production](assets/diagrams/quality-gates.svg)

*Figure 1. Quality gates combine automated checks, deployment validation, testing, and human acceptance; each gate produces evidence and a clear pass or fail decision.*

| Question | Activity | Typical evidence | What it cannot show |
| --- | --- | --- | --- |
| Will the package build and pass static rules? | Build validation and static analysis | Packed solutions, checker report, unit results | Runtime behaviour, target state, user experience |
| Will it import or upgrade here? | Deployment validation in a compatible environment | Import status, solution history, hook and settings logs | Business outcomes or production traffic behaviour |
| Does a component work with Dataverse? | Integration and component tests | API assertions, record states, flow and plug-in results | Whether users complete end-to-end tasks |
| Can users complete journeys in the app? | UI end-to-end and exploratory tests | Browser results, screenshots, defect records | Scale, resilience, or all accessibility needs |
| Does it meet a real business need? | User acceptance testing (UAT) and feedback | Approval decisions, acceptance criteria, sign-off | Long-term operational health without monitoring |

Treating a green deployment as a finished release, or a large UI suite as sufficient validation, concentrates risk in the gaps between gates.

> [!IMPORTANT]
> **Passing a gate is not the same as working software.** Build checks, import tests,
> integration suites and smoke tests answer different questions; record what each gate
> proves and keep acceptance testing explicit.

## A test portfolio for Power Platform

A test portfolio only earns its keep when it fits how your app is built and what a failed gate lets through. Power Platform apps mix configuration, Power Fx, JavaScript, plug-ins, flows, integrations, data and permissions, so no single tool covers everything. The familiar test pyramid still helps, but this mix of technologies means ordering checks by speed and cost: fast static checks on every change, slower environment tests before promotion, and human acceptance for judgement, risk and usability.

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

- **Solution Checker is static analysis, not a test suite.** It checks unmanaged solutions against best-practice rules for web resources, plug-in registrations, flows, workflow activities and Power Fx; passing doesn't guarantee import because it can't know the target environment. Managed environments can warn or block imports with critical findings; review rule severity and exclusions.
- **Server-side code needs its own tests.** Dataverse ships no testing framework; official docs point to community frameworks such as FakeXrmEasy with a .NET test framework, which Microsoft doesn't support. Mocked unit tests catch logic mistakes quickly; fewer integration tests confirm behaviour against real Dataverse. [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) covers the fake-based tests, compile-time analysers and package-time checker rules in depth.
- **UI automation requires deliberate tool choice.** Test Studio is a low-code canvas option limited by components, PCF controls, nested galleries and media controls. Test Engine was deprecated in April 2026; Microsoft's replacement is the open-source Power Platform Playwright samples framework for canvas, model-driven, custom pages and Gen UX. Focus UI tests on high-value journeys; selectors and data are costly to maintain. Run them as representative personas rather than an administrator, keep the journey list short enough that a failure is investigated the same day, and treat flakiness as a defect in the suite — a gate that cries wolf trains everyone to ignore real failures.
- **Performance testing is not a casual pipeline step.** Well-Architected guidance recommends defined scenarios, gradual load, multiple test identities where appropriate, and avoiding request bursts that trigger throttling. Test with realistic data volume, not an empty developer environment.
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

## Where checks run: pull request, scheduled, and release gates

Gates are most useful when they match the risk. Pull request checks should be fast and deterministic enough for every change; deployment validation should run against a realistic target before promotion; scheduled checks catch drift and regressions that change-based gates miss; release gates combine technical evidence with human approval and operational readiness.

![Validation and acceptance sequence from developer commit through pull request checks, Solution Checker, validation environment, test environment, business acceptance and production smoke checks](assets/diagrams/testing-sequence.svg)

*Figure 2. One release candidate moves from pull request checks through validation, testing, acceptance, and production, carrying evidence rather than being rebuilt at each stage.*

| Stage | Typical trigger | What it should prove | If it fails |
| --- | --- | --- | --- |
| Local and pre-commit | Developer action or hook | Code compiles, lint and unit checks pass | Fix before sharing; do not rely on local checks alone |
| Pull request CI | Commit or pull request | Packages build, static threshold and unit tests pass, reviews are present | Block merge via policy or ruleset; return reports |
| Build deployment validation | Branch build | Artefact imports or upgrades in a compatible environment, hooks complete | Fail the build; inspect target state before retrying |
| Integration and UI tests | Test deployment, nightly, or pre-release | Critical APIs, flows, and journeys work with seeded data and personas | Stop promotion, fix source, build again |
| Scheduled and continuous checks | Timer, drift comparison, alert | Environment still matches expectations, dependencies are supported, performance is stable | Investigate; correct the environment or release new code |
| Release and post-deployment | Approval and production deployment | Change is authorised, recovery is ready, smoke checks and monitoring confirm health | Pause promotion, recover or forward-fix, record the decision |

Figure 3 shows the feedback loop: every failed gate returns to a source fix and a new artefact. Retrying the same bad package, or editing a target so a check passes, hides the defect and creates drift.

![Validation gates from a branch change through fast checks, immutable artefact, deployment validation, integration testing, UAT approval and production smoke tests, with failures returning to source](assets/diagrams/testing-gates-flow.svg)

*Figure 3. Gates fail back to source changes and a new build; environment edits and repeated retries are not substitutes for fixing the artefact.*

Pre-deployment checks cover static findings, package composition, settings, identities, dependencies, backup readiness and target compatibility. Post-deployment checks observe solution versions and layers, process activation, connection and variable values, configuration data, hook results, smoke tests and monitoring. Both should produce evidence an approver can read without opening every log.

Keep observing separate from mutating. A read-only preflight earns its place because it can fail before anything changes: it answers "will this deployment work here, and can we prove it?" while the target is still untouched, and its failure leaves evidence instead of a half-applied release. Verification afterwards is a different question, answered by independent observation — installed versions, activated processes, applied values — not by repeating the deployment log's claim that it succeeded. The moment a check "fixes" the target so it can pass, it stops being a check and becomes an unreviewed change; that's why backup readiness belongs in preflight, before you need it. Tooling can automate any of this, but the ordering principle needs no product: observe first, mutate once the evidence says you may, then observe again.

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

**Read-only comparison with Environment Analysis.** **PREVIEW:** COMPARE is a preview feature whose results may be incomplete or incorrect. It compares an environment with its last deployed and proposed builds, reporting drift and potential impact for solutions, data, settings, security, infrastructure and other items. Confirmed drift fails a scheduled or manual run; impact alone doesn't. The report doesn't simulate deployment, marks some areas not assessed or partially assessed, and doesn't gate DEPLOY; scheduled analysis is off by default. COMPARE selects the same package DEPLOY would use — managed solutions by default, unmanaged where configured — and resolves connection references through the same mapping, so a comparison that disagrees with deployment settings is a finding to investigate, not a modelling difference to accept. See [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report) and [Environment analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis).

**Deployment assurance.** **PREVIEW:** Opt-in `deploymentAssurance` checks bracket a deployment with evidence instead of hope. Preflight is read-only — credentials, service accounts, runtime values, solution state and CMR readiness — and fails before anything mutates, leaving a `failed_preflight` receipt; when enabled it also appears in the COMPARE report. Verification runs afterwards: installed versions, runtime values, process activation and ownership, data and plug-in managed identities, plus any `hooks.postDeployVerification` checks you define. Backup checkpoints can be taken for listed environments before deployment. Receipts are published even on failure, which is the point: a failed preflight you can show an approver beats a half-applied deployment you have to explain. See [Configure deployment assurance](https://alm4dataverse.github.io/stable/setup/deployment-assurance/).

**Playwright UI tests.** The `playwright` configuration runs your browser tests against deployed applications at `preExport`, `preDeploy` or `postDeploy`, with per-environment test-account slots (`ALM_TEST_<slot>_…`) by password or by certificate, your choice of whether failures stop the operation, and a generated manual workflow for the inner loop. HTML and JUnit reports are published as artefacts. COMPARE reports Playwright as configured but unassessed — it can't tell you the tests passed. See [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/).

**What you still own.** ALM4Dataverse supplies no unit or load tests, or UAT sign-off, and its Playwright support runs only the browser tests you author and account for. Code-level tests and static analysis are covered in [unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md). Test data seeding and cleanup remain yours, often through scripts, hooks or environment automation. Hooks run during validation and must be safe against the validation target. Use the [troubleshooting guide](https://alm4dataverse.github.io/stable/usage/troubleshooting/) for checker, hook and import failures.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for test orchestration and gates, and what you would extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but the validation layer and its evidence become your team's engineering product. Third-party and community tools add specialised capabilities such as mocking, UI automation and test management; [Tools and building blocks](tools-and-building-blocks.md) catalogues them. Unit, UI, load, security and acceptance testing remain your responsibility in every route.

A sensible progression starts with static checks and deployment validation, adds unit tests around frequently changing code, automates a few critical user journeys, and keeps UAT focused on risk and outcomes. Whether validation is a hard merge gate or a pre-release checkpoint depends on change risk and environment maturity.

### Custom Azure DevOps pipeline

Azure DevOps natively supplies branch policies and build validation, environments with approvals and checks, pipeline templates, test tasks and script steps for Pester and Playwright, artefact report publication, retention and deployment history. Microsoft's Power Platform Build Tools adds tasks such as `PowerPlatformChecker@2`, `PowerPlatformImportSolution@2`, `PowerPlatformApplySolutionUpgrade@2` and `PowerPlatformPublishCustomizations@2`, and the Power Platform CLI covers solution check, import, upgrade and data operations, so the underlying actions are available.

What you would have to build and maintain to match ALM4Dataverse is the validation layer itself: configuration-driven checker thresholds, rule sets and report publication; a consistent deployment-validation sequence that renders target settings, packages the artefact and runs the normal deployment script with hooks against a disposable or serialised environment; hook and evidence handling tied to the build identity; shared templates that keep validation environments, test steps and result publication aligned across repositories; and a drift-comparison equivalent to Environment Analysis, including its scope limits and honest reporting. Test authoring, data lifecycle, triage, representative-role smoke verification and UAT sign-off stay with your team in either case.

### Custom GitHub Actions workflow

GitHub Actions natively supplies workflows, reusable workflows, composite actions, rulesets and required status checks, environments with protection rules and reviewers where the plan allows, OpenID Connect federation (OIDC), artefacts, Releases and run history. Microsoft's Power Platform Actions, including `check-solution@v1`, `import-solution@v1`, `upgrade-solution@v1` and `publish-solution@v1`, and the Power Platform CLI provide solution check, import, upgrade, publish and data operations; test steps can run Playwright, Pester, API and data checks and upload reports as workflow artefacts.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform validation layer: checker configuration, threshold enforcement and report retention; a packaged-artefact validation flow that renders deployment settings and validates against a disposable or serialised environment without rebuilding; reusable workflows that keep test steps, environment targeting and evidence consistent across repositories and respect plan limits on required reviewers; plan-aware guidance where recorded stage order must stand in for independent approval; and a drift-comparison equivalent to Environment Analysis with comparable scope and caveats. Functional tests, data isolation, representative-role smoke verification and acceptance testing still belong to your team.

## References and implementation resources

These official references map to the validation, testing and provider layers described above.

### Solution quality and static analysis

- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) and [Solution checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker) — rule coverage, severities, report columns, warn and block modes, exclusions and the caveat that a pass does not guarantee import success.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Microsoft.PowerApps.Checker.PowerShell overview](https://learn.microsoft.com/en-us/powershell/powerapps/get-started-powerapps-checker?view=pa-ps-latest) — `pac solution check`, import, upgrade and automated checker calls.

### Automated testing, load, and security checks

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server), [Testing tools for client-side development](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/testing-tools-client) and [Test Studio](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/test-studio) — unit testing, FakeXrmEasy and canvas test limits.
- [Power Platform Playwright samples overview](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview), [Playwright samples repository](https://github.com/microsoft/power-platform-playwright-samples), [Playwright documentation](https://playwright.dev) and [Important changes and deprecations in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) — end-to-end automation and the Test Engine deprecation.
- [What is Azure Test Plans?](https://learn.microsoft.com/en-us/azure/devops/test/overview) — manual, exploratory and automated test plans and UAT.
- [Recommendations for performance testing](https://learn.microsoft.com/en-us/power-platform/well-architected/performance-efficiency/performance-test), [Set up and run load tests for Dynamics 365 solutions](https://learn.microsoft.com/en-us/dynamics365/guidance/resources/test-scale-dynamics-365-solution), [What is Azure Load Testing?](https://learn.microsoft.com/en-us/azure/app-testing/load-testing/overview-what-is-azure-load-testing) and [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — scenarios, load testing and throttling.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — permission and connector test controls.

### Environment isolation, data, and recovery

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) and [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — disposable and recoverable test or validation targets.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — governance features, enforcement and licensing prerequisites.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools), [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — capturing and moving configuration and test data.

### Pipeline gates and provider tools

- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies) and [Approvals and approvables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — build validation and release approval controls.
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — required checks, environment protection and provider task/action tooling.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/), [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/), [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse build, validation, configuration and limits.
- [Configure deployment assurance](https://alm4dataverse.github.io/stable/setup/deployment-assurance/) and [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/) — opt-in preflight and verification, and the browser-test configuration.

### ALM guidance and background

- [Application lifecycle management with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm), [Environment strategy for ALM](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) and [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — the wider lifecycle, environment model and deprecated migration guidance.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Building and validating a Power Platform release](build-process.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
