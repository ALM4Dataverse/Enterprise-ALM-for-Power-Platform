---
description: "Compare Power Platform ALM validation and testing approaches, from Solution Checker and build validation to integration, UI, load, and UAT checks."
---

# Power Platform ALM testing and validation

A successful deployment proves that a pipeline imported a package and completed its steps. It does not prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

This page separates **validation** (will this artifact package, import, and upgrade in a compatible environment?), **testing** (does the app behave as required for its users, data, and integrations?), and **deployment success** (did automation finish?). Figure 1 shows gates from pull request to production; each reduces a specific risk, and none replaces the others.

![Quality gates from pull request checks through build validation, testing, business acceptance, and production](assets/diagrams/quality-gates.svg)

*Figure 1. Quality gates combine automated checks, deployment validation, testing, and human acceptance; each gate produces evidence and a clear pass or fail decision.*

## Validation, testing, and deployment success are different

Validation asks whether an artifact is fit to enter an environment: static analysis, package and dependency checks, settings checks, and an import or upgrade into a representative target. Testing asks whether behavior matches expectations. Deployment success is only the pipeline record that automation completed; as [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) notes, a success tag records completion of automation, not functional acceptance testing.

| Question | Activity | Typical evidence | What it cannot show |
| --- | --- | --- | --- |
| Will the package build and pass static rules? | Build validation and static analysis | Packed solutions, checker report, unit results | Runtime behavior, target state, user experience |
| Will it import or upgrade here? | Deployment validation in a compatible environment | Import status, solution history, hook and settings logs | Business outcomes or production traffic behavior |
| Does a component work with Dataverse? | Integration and component tests | API assertions, record states, flow and plug-in results | Whether users complete end-to-end tasks |
| Can users complete journeys in the app? | UI end-to-end and exploratory tests | Browser results, screenshots, defect records | Scale, resilience, or all accessibility needs |
| Does it meet a real business need? | User acceptance testing (UAT) and feedback | Approval decisions, acceptance criteria, sign-off | Long-term operational health without monitoring |

Treating a green deployment as a finished release, or a large UI suite as sufficient validation, concentrates risk in the gaps between gates.

## A test portfolio for Power Platform

The familiar test pyramid still helps, but a Power Platform application mixes configuration, Power Fx, JavaScript, plug-ins, flows, integrations, data, and permissions. The practical portfolio orders checks by speed and cost: fast static checks on every change, slower environment tests before promotion, and human acceptance for judgment, risk, and usability.

| Layer | What it answers | Typical tools or techniques | When and where |
| --- | --- | --- | --- |
| Static and packaging | Does the solution follow rules and pack correctly? | Solution Checker, compiler and linter output, package inspection | Every build and pull request; static checks need no target environment |
| Unit and component | Does custom code behave in isolation? | .NET test frameworks with a mocked Dataverse context, JavaScript and TypeScript tests | Developer machine and CI, on every commit |
| Dataverse integration | Do plug-ins, flows, rules, and APIs work with real data? | API tests against a dedicated environment; assertions on records, statuses, and messages | Pre-merge when feasible, and in validation or test environments |
| UI and end-to-end | Can a user complete critical journeys? | Test Studio for canvas apps; Playwright samples for canvas, model-driven, custom pages, and Gen UX | Nightly, pre-release, or post-deployment against seeded data |
| Performance and load | Does latency or throughput degrade under expected concurrency? | Scenario-based load tests with Azure Load Testing or another tool; telemetry | Periodically and before major releases |
| Security, roles, and data | Do personas see and change only what they should? | Negative tests with least-privilege users, role and field checks, DLP review, data assertions | Test environments with realistic personas; regression cycles |
| Acceptance and exploratory | Does the solution fit the business process and remain usable? | Azure Test Plans or similar; structured UAT and exploratory sessions | UAT environment before release approval |

A few platform-specific realities shape the portfolio:

- **Solution Checker is static analysis, not a test suite.** It checks unmanaged solutions against best-practice rules across web resources, plug-in registrations, flows, workflow activities, and Power Fx. Passing does not guarantee import because it cannot know the target environment. Managed environments can warn or block imports with critical findings; keep rule severity and exclusions under review.
- **Server-side code needs its own tests.** Dataverse ships no testing framework; official docs point to community frameworks such as FakeXrmEasy with a .NET test framework, for which Microsoft provides no support. Mocked unit tests catch logic mistakes quickly; fewer integration tests confirm behavior against real Dataverse.
- **UI automation requires deliberate tool choice.** Test Studio is a low-code option for canvas apps with limitations including components, PCF controls, nested galleries, and media controls. Test Engine was deprecated effective April 2026; Microsoft's replacement is the open-source Power Platform Playwright samples framework for canvas, model-driven, custom pages, and Gen UX, with authentication helpers and CI/CD support. Keep UI tests focused on high-value journeys because selectors and data are costly to maintain.
- **Performance testing is not a casual pipeline step.** Well-Architected guidance recommends defined scenarios, gradual load, multiple test identities where appropriate, and avoiding request bursts that trigger throttling and distort results. Test with realistic data volume, not an empty developer environment.
- **Security needs negative tests.** Testing only as a System Administrator hides missing privileges, business unit scope errors, and field-level security problems. Include one persona per major role, and confirm that DLP policies and connectors match the environment design.

## Managing test data and shared environments

Tests are only as trustworthy as their data and environment. Test data should be deterministic enough to assert on, isolated enough that parallel runs do not collide, and approved for its environment. Synthetic data generated by scripts is easiest to control and reset. Production copies need privacy and residency review, masking where necessary, and a controlled process; never add production personal data to source control or lower environments without justification.

For isolation, use unique keys or prefixes per run, create fixtures through APIs or scripts, and clean up or recreate environments on a schedule. Seeding can use Configuration Migration Tool schemas and the PowerShell module, `pac data`, Dataverse Web API scripts, or hooks. When hooks are shared with production deployments, make them target-aware so sample data is skipped in production, as shown in [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target). Test data should stay out of production release artifacts unless it is genuinely production configuration.

Shared validation and test environments create hazards. A validation environment shared by several branches can receive concurrent imports, hooks, and data changes that interfere with each other. It is not reset automatically after validation, upgrades are not reversed by a later baseline deployment, and its state drifts from production in ways that change what validation proves. Options include serializing runs, separate targets per active branch, deliberate refresh from a known baseline, and limited hook side effects. Managed Environments add governance such as checker enforcement, but do not make a shared environment an isolated test fixture.

Validation can also be destructive. Solution upgrades can remove components and data; app package installation cannot be rolled back; migrations and hooks change records; flows can send real emails or call paid services. Prefer a disposable sandbox that is safe to rebuild. Verify backups and restore procedures, and use test endpoints or disabled integrations for outbound actions. If a validation target must closely resemble production, treat resetting and refreshing it as a defined operation with an owner.

## Where checks run: PR gates, scheduled checks, and release gates

Gates are most useful when they match the risk being controlled. Pull request checks should be fast and deterministic enough to run on every change. Deployment validation should run against a realistic target before promotion. Scheduled checks catch drift and regressions that change-based gates miss. Release gates combine technical evidence with human approval and operational readiness.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant PR as Pull request checks
    participant SC as Solution checker
    participant Val as Validation environment
    participant Test as Test environment
    participant UAT as Business acceptance
    participant Prod as Production

    Dev->>PR: Commit changes
    PR->>PR: Build, lint, and run unit tests
    PR->>SC: Analyze packed solutions
    SC-->>PR: Rule findings and threshold result
    PR->>Val: Import or upgrade candidate into validation target
    Val-->>PR: Import, upgrade, and hook result
    PR-->>Dev: Reports and status
    PR->>Test: Deploy the same validated artifact
    Test-->>PR: Integration, UI, security, and data results
    PR->>UAT: Release candidate with evidence
    UAT-->>PR: Acceptance decision
    PR->>Prod: Deploy approved artifact
    Prod-->>PR: Smoke and health checks
```

*Figure 2. One release candidate moves from pull request checks through validation, testing, acceptance, and production, carrying evidence rather than being rebuilt at each stage.*

| Stage | Typical trigger | What it should prove | If it fails |
| --- | --- | --- | --- |
| Local and pre-commit | Developer action or hook | Code compiles, lint and unit checks pass | Fix before sharing; do not rely on local checks alone |
| Pull request CI | Commit or pull request | Packages build, static threshold and unit tests pass, reviews are present | Block merge via policy or ruleset; return reports |
| Build deployment validation | Branch build | Artifact imports or upgrades in a compatible environment, hooks complete | Fail the build; inspect target state before retrying |
| Integration and UI tests | Test deployment, nightly, or pre-release | Critical APIs, flows, and journeys work with seeded data and personas | Stop promotion, fix source, build again |
| Scheduled and continuous checks | Timer, drift comparison, alert | Environment still matches expectations, dependencies are supported, performance is stable | Investigate; correct the environment or release new code |
| Release and post-deployment | Approval and production deployment | Change is authorized, recovery is ready, smoke checks and monitoring confirm health | Pause promotion, recover or forward-fix, record the decision |

Figure 3 shows the feedback loop: every failed gate returns to a source fix and a new artifact. Retrying the same bad package, or editing a target so a check passes, hides the defect and creates drift.

```mermaid
flowchart LR
    A["Change on branch"] --> B["Fast checks<br/>lint, unit tests, Solution Checker"]
    B -->|"fail"| X["Fix source and rebuild"]
    B -->|"pass"| C["Immutable release artifact"]
    C --> D["Deployment validation<br/>import, upgrade, hooks"]
    D -->|"fail"| X
    D -->|"pass"| E["Integration, UI, security,<br/>and performance tests"]
    E -->|"fail"| X
    E -->|"pass"| F["UAT, approval, and release gate"]
    F -->|"fail"| X
    F -->|"pass"| G["Production deployment<br/>and smoke tests"]
    G -->|"issue"| X
    X -.-> A

    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class A,C,D,E,F,G core
    class B neutral
    class X warn
```

*Figure 3. Gates fail back to source changes and a new build; environment edits and repeated retries are not substitutes for fixing the artifact.*

Pre-deployment checks focus on anticipation: static findings, package composition, settings, identities, dependencies, backup readiness, and target compatibility. Post-deployment checks focus on observation: solution versions and layers, process activation, connection and variable values, configuration data, hook results, smoke tests, and monitoring. Both should produce evidence an approver can read without opening every log.

Scheduled checks include drift comparison, role and DLP review, dependency and runner maintenance, inactive or failing flows, and periodic performance tests. Evidence should identify the exact build and environment, match the retention policy, and avoid secrets or personal data; a report not tied to a release candidate is hard to use in an audit or incident.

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

In short, ALM proves that a specific artifact can be built, moved, and applied under defined conditions. It does not prove that the business process is satisfied, that partners behave correctly, or that production traffic will be healthy; those need testing, monitoring, and human judgment.

## Comparing testing and validation across approaches

The approaches differ in how much validation is built in, how easily tests run, and where approval sits.

| Approach | Built-in validation | Test execution and gating | Fit and limitations |
| --- | --- | --- | --- |
| Manual checks and maker portals | Solution Checker in the maker portal; manual import | People run tests; gates rely on discipline | Small teams and low-risk changes; weak repeatability and evidence |
| Git integration and Power Platform Pipelines | Target pre-deployment checks for dependencies, connections, and environment variables; managed environment checker enforcement | Approvals and delegated deployments; custom host extensions add pre-export, pre-approval, and pre-deployment logic via Power Automate | Maker-centric, solution-focused teams; arbitrary test suites need external integration or custom host work; targets require managed environments and licensing |
| Custom Azure DevOps or GitHub pipelines | Whatever you script: checker, unit, integration, UI, load, and security checks | Branch policies, required status checks, environment approvals, artifact retention | Maximum flexibility and maintenance burden; needs engineering capacity and secure runner and secret design |
| ALM4Dataverse | Optional Solution Checker and deployment validation in BUILD; preview read-only environment comparison | Validation fails the build; merge gating is configured in the source-control provider; COMPARE reviews drift and impact | Teams on GitHub Actions or Azure Pipelines wanting configurable validation and evidence without building pipelines from scratch; no functional test suite |
| Third-party and community tools | Varies; community frameworks add unit testing, mocking, and UI automation | Integration depends on pipeline support and licensing | Useful complements, especially for .NET unit tests and Playwright UI tests; evaluate maintenance and support |

### Manual checks and maker portals

Running Solution Checker in the maker portal and importing manually gives immediate feedback with no pipeline. Manual smoke tests and UAT remain essential for judgment and exploration. The limitation is consistency: a checker run someone chooses to perform is not a gate, manual steps leave uneven evidence, and shared environments accumulate changes that make comparisons hard.

### Git integration and Power Platform Pipelines

Pipelines in Power Platform validate solution deployments against the target before deployment, catching missing dependencies and invalid connection or environment variable values. Approvals and delegated deployments separate the requester from the deploying identity. Automated tests beyond that rely on Power Automate gated extensions in a custom host or external CI/CD integration. This fits maker-led, solution-centric teams; teams with large custom codebases, UI suites, or load tests generally use a developer pipeline.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines can implement the whole portfolio: checker tasks, .NET and JavaScript runners, Playwright UI tests, API integration suites, load tests, policy scans, and report publishing. Azure Pipelines provides branch policies, approvals, and test reporting; GitHub offers rulesets, required status checks, and environment protection. These capabilities depend on pinned dependencies, least-privilege identities, isolated environments, deterministic data, and timeouts that do not orphan state. Azure Test Plans can organize manual UAT alongside automated results.

### Other test tooling and accelerators

Test Studio, Playwright samples, FakeXrmEasy, Azure Load Testing, and Azure Test Plans complement rather than complete an ALM strategy. ALM Accelerator for Power Platform is deprecated and should not be chosen for new implementations. ALM4Dataverse and commercial products package validation and promotion mechanics, but you still decide what to test and what evidence is required.

## How ALM4Dataverse approaches this

ALM4Dataverse makes two validation steps optional parts of BUILD, alongside a preview comparison workflow. Detailed rules live in the linked guides; this summary places them in a test strategy.

**PAC Solution Checker in BUILD.** When `solutionCheck.enabled` is true globally or per solution, BUILD runs `pac solution check` against packed solution zips before deployment validation. Findings at or above `solutionCheck.failThreshold` (default `Critical`) fail the build and stop validation deployment. Configuration covers geography, rule sets, exclusions, rule overrides, and concurrency; reports include a summary Markdown file, aggregate JSON, per-solution output, and a dedicated report artifact where supported. Guided setup enables Solution Checker automatically when BUILD validation is enabled unless you review the checker step. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#pac-solution-checker), [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check), and [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/).

**Deployment validation in BUILD.** A branch can name a validation environment. BUILD authenticates, checks `WhoAmI`, packages the artifact, and runs the normal deployment script from the artifact there, importing or upgrading solutions and running hooks; a failure in import, upgrade, or hook fails the build. An optional baseline release can deploy first so validation starts from the target's installed-solution baseline, but does not reset or downgrade the environment. One shared validation environment can serve several branches, so serialization or separate targets matter. Successful validation proves deployment completed, not that end-user behavior is correct. See [BUILD validation](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation), [Dataverse validation environment](https://alm4dataverse.github.io/stable/usage/building-releases/#dataverse-validation-environment), and [Optional baseline release](https://alm4dataverse.github.io/stable/usage/building-releases/#optional-baseline-release).

**Provider-side merge gates.** BUILD workflows trigger on pushes and branch builds; ALM4Dataverse does not create branch protection. Make validation a merge gate with an Azure DevOps build validation branch policy or a GitHub ruleset or branch protection required check for the BUILD status. On GitHub, BUILD triggers on pushes rather than `pull_request`, so merge-result validation needs a separate pull-request workflow. See [Use BUILD as a merge gate](https://alm4dataverse.github.io/latest/usage/building-releases/#use-build-as-a-merge-gate).

**Read-only comparison with Environment Analysis.** PREVIEW: COMPARE compares an environment with its last deployed build and a proposed build, reporting drift and potential impact for solutions, data, settings, security, infrastructure, and other items. Confirmed drift fails a scheduled or manual run, while impact risks alone do not; the report does not simulate deployment and marks some areas not assessed or partially assessed. Scheduled analysis is off by default. See [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report) and [Environment analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis).

**What you still own.** ALM4Dataverse supplies no unit, UI, or load tests, or UAT sign-off. Test data seeding and cleanup remain yours, often through scripts, hooks, or environment automation. Hooks run during validation and must be safe against the validation target. Use the [troubleshooting guide](https://alm4dataverse.github.io/stable/usage/troubleshooting/) for checker, hook, and import failures.

## Strengths, limitations, and fit boundaries

Every approach benefits from a deliberate test portfolio. The differences are in how much of the lifecycle is automated, how easy it is to add checks, and who owns the evidence.

| Approach | Strengths | Limitations | Better fit |
| --- | --- | --- | --- |
| Manual checks and maker portal tools | Minimal setup; quick feedback; people judge usability and business fit | Inconsistent gates; limited repeatability and reporting; easy to skip under pressure | Exploratory work, prototypes, small low-risk releases |
| Git integration and Power Platform Pipelines | Low-friction target validation; admin governance; approvals and delegated deployment | Tests beyond built-in checks rely on extensions or external pipelines; managed environment and licensing requirements; one solution per deployment | Maker-centric teams with modest custom code and solution-focused releases |
| Custom Azure DevOps or GitHub pipelines | Broadest automation; strong branch, approval, and reporting controls; any test tool | You own design, security, maintenance, runtime cost, and flaky test management | Teams with engineering capacity, multiple solution and asset types, or demanding compliance evidence |
| ALM4Dataverse | Configurable Solution Checker and deployment validation; artifacts and hooks tested as deployed; reports kept with builds; preview drift comparison | Optional checks are not automatic gates; shared validation state needs discipline; no built-in functional or load tests; preview limits | GitHub or Azure DevOps teams wanting repeatable build validation and evidence while running functional tests separately |
| Third-party and community tools | Specialized capabilities such as mocking, UI automation, and test management | Support, licensing, and integration effort vary; not a complete governance model alone | Complementing any approach where a specific test capability is missing |

A sensible progression starts with static checks and deployment validation, adds unit tests around frequently changing code, automates a few critical user journeys, and keeps UAT focused on risk and outcomes. Whether validation is a hard merge gate or a pre-release checkpoint depends on change risk and environment maturity. Validation environments must stay representative and safe to mutate, test data must be controlled, and reports must tie to an exact build and be retained for release decisions and incident reviews.

## References and custom-pipeline building blocks

These official references map to the main validation and testing layers described above.

### Solution quality and static analysis

- [Improve component performance, stability, and reliability with solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — component coverage, rule list, severities, report columns, and the caveat that a pass does not guarantee import success.
- [Solution checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker) — warn and block modes, rule exclusions, and administrator notifications during import.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pac solution check`, `pac solution import`, `pac solution upgrade`, and related commands with parameters.
- [Microsoft.PowerApps.Checker.PowerShell overview](https://learn.microsoft.com/en-us/powershell/powerapps/get-started-powerapps-checker?view=pa-ps-latest) — calling the checker service from automation.

### Automated testing tools

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) — Dataverse's guidance on unit testing and community frameworks such as FakeXrmEasy.
- [Testing tools for client-side development](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/testing-tools-client) — options for model-driven client-side code.
- [Test Studio](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/test-studio) — canvas app test authoring, suites, assertions, and known coverage limitations.
- [Power Platform Playwright samples overview](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview), [Playwright samples repository](https://github.com/microsoft/power-platform-playwright-samples), and [Playwright documentation](https://playwright.dev) — current end-to-end framework for canvas and model-driven apps, custom pages, and Gen UX.
- [Important changes and deprecations in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) — confirms the Test Engine deprecation and replacement guidance.
- [What is Azure Test Plans?](https://learn.microsoft.com/en-us/azure/devops/test/overview) — manual, exploratory, and automated test plans and UAT management.

### Performance, load, and security validation

- [Recommendations for performance testing](https://learn.microsoft.com/en-us/power-platform/well-architected/performance-efficiency/performance-test) — scenario design, load testing in CI/CD, and Power Platform facilitation.
- [Set up and run load tests for Dynamics 365 solutions](https://learn.microsoft.com/en-us/dynamics365/guidance/resources/test-scale-dynamics-365-solution) — load-testing approach for model-driven and Dynamics 365 applications using Azure Load Testing.
- [What is Azure Load Testing?](https://learn.microsoft.com/en-us/azure/app-testing/load-testing/overview-what-is-azure-load-testing) — managed load-testing service and CI/CD integration.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — throttling limits that affect load tests and data seeding.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — permission and connector controls to include in test scenarios.

### Environment isolation, data, and recovery

- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment), and [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — creating, refreshing, and recovering disposable test or validation targets.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — governance features, enforcement, and licensing prerequisites.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) and [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — capturing and moving configuration and test data, including PowerShell automation.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export` and `pac data import` for configuration data packages.

### Pipeline gates, extension points, and approvals

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — pre-deployment validation, managed environment requirements, and run behavior.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — pre-export, pre-approval, approval, and pre-deployment gated extensions through Dataverse business events and Power Automate.
- [Create a pipeline using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) and [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — governed hosts and delegated identities.
- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies) and [Approvals and approvables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — build validation and release approval controls.
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — required status checks and environment protection.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for custom validation pipelines.

### ALM guidance and background

- [Application lifecycle management with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [Environment strategy for ALM](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — the wider lifecycle and environment model.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/)
- [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
