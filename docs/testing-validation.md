---
description: "Compare validation, testing and deployment success in Power Platform ALM, covering test portfolios, test data, gates, limits and platform routes."
---

# Power Platform ALM testing and validation

A successful deployment proves that a pipeline imported a package and completed its steps. It doesn't prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

Don't confuse validation, testing and deployment success. The test portfolio, test data and where checks run decide which claims you can actually support. [Approaches compared](approach-comparison.md) covers the wider tooling landscape.

## Validation, testing, and deployment success are different

**Validation** asks whether an artefact is fit to enter an environment: static analysis, package and dependency checks, settings checks, and an import or upgrade into a representative target. **Testing** asks whether behaviour matches expectations.

**Deployment success** is only the pipeline record that automation completed; as [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) notes, a success tag records completion of automation, not functional acceptance testing. Figure 1 shows gates from pull request to production; each reduces a specific risk, and none replaces the others.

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

A test portfolio only earns its keep when it fits how your app is built and what a failed gate lets through. Power Platform apps mix configuration, Power Fx, JavaScript, plug-ins, flows, integrations, data and permissions, so no single tool covers everything.

The familiar test pyramid still helps, but this mix of technologies means ordering checks by speed and cost: fast static checks on every change, slower environment tests before promotion, and human acceptance for judgement, risk and usability.

When changes arrive faster, or from contributors and agents with limited testing experience, put more weight on the cheap, deterministic end of the portfolio. A fast fake-based test or analyser finding teaches and blocks at the same time; a long environment test queue becomes easy to ignore. A confirmation prompt is not a test. [Review and quality at agent speed](pro-code/review-and-quality.md) covers reviewer capacity, and [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) covers what happens when people cannot judge every prompt.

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
- **UI automation requires deliberate tool choice.** Test Studio is a low-code canvas option limited by components, PCF controls, nested galleries and media controls. Test Engine was deprecated in April 2026; Microsoft's replacement is the open-source Power Platform Playwright samples framework for canvas, model-driven, custom pages and Gen UX. Focus UI tests on high-value journeys; selectors and data are costly to maintain. Run them as representative personas rather than an administrator, and keep the journey list short enough that a failure is investigated the same day. Treat flakiness as a defect in the suite: a gate that cries wolf trains everyone to ignore real failures.
- **Performance testing is not a casual pipeline step.** Well-Architected guidance recommends defined scenarios, gradual load, multiple test identities where appropriate, and avoiding request bursts that trigger throttling. Test with realistic data volume, not an empty developer environment.
- **Security needs negative tests.** Testing only as a System Administrator hides missing privileges, business unit scope errors and field-level security problems. Include one persona per major role, and confirm DLP policies and connectors match the environment.

Where test data comes from, how shared validation environments interfere with each other, and where each gate sits between pull request and production are covered in [Test data, validation environments and quality gates](test-data-and-quality-gates.md). The portfolio above says what each layer proves; that chapter says how to run it without the layers contaminating each other.

> [!TIP]
> **Map every gate to one risk.** If a check passes and no plausible failure becomes harder
> to ship, it is costing time without buying control. If a failure mode has no cheap
> automated check, add monitoring or a manual control instead of pretending the gate
> covers it.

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

ALM proves a specific artefact can be built, moved and applied under defined conditions. It doesn't prove the business process is satisfied, partners behave correctly or production traffic will be healthy; that needs testing, monitoring and human judgement.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse builds validation into the pipeline where it is cheapest. Enable the Solution Checker threshold — `Critical` by default, recorded in `alm-config.psd1` — and optionally name a build validation environment per branch during guided setup; at BUILD the pipeline checks the packed artefact and can prove it imports, hooks included.

Optional preview comparison shows drift and impact read-only and gates nothing; opt-in deployment assurance adds read-only preflight before any mutation and verification after, publishing receipts even on failure.

To configure this, enable each check you rely on in guided setup's build and validation choices (or in `alm-config.psd1`). Browser tests you author run at the points you choose; unit, load and acceptance testing remain yours. For more information see [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deployment assurance](https://alm4dataverse.github.io/stable/usage/deployment-assurance/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Your pipeline owns the gates the shared route builds for you: a checker threshold, deployment validation into a disposable target, and test execution with published reports.

```yaml
# GitHub Actions — pull-request gate: check, test, keep the evidence
- run: pac solution check --path ./out/ContosoCore_managed.zip --outputDirectory ./reports
- run: ./tests/run-tests.ps1
- uses: actions/upload-artifact@<full-commit-sha>
  if: always()
  with: { name: checker-report, path: ./reports }
```

The Azure DevOps equivalent is `PowerPlatformChecker@2` with `FilesToAnalyze`, `RuleSet`, `ErrorThreshold` and `FailOnPowerAppsCheckerAnalysisError`, followed by a script step for your tests. Branch policies and environment checks decide whether a failure blocks the merge or the promotion.

Deployment validation means importing the same artefact into a disposable environment and running its hooks. Budget a target per stream or serialise shared use, because validation mutates in place. Drift comparison equivalent to Environment Analysis is reporting you assemble from environment snapshots, so schedule it rather than improvising it during an incident.

## References and implementation resources

These official references map to the validation, testing and platform layers described above.

### Solution quality and static analysis

- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) and [Solution checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker) — rule coverage, severities, report columns, warn and block modes, exclusions and the caveat that a pass does not guarantee import success.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Microsoft.PowerApps.Checker.PowerShell overview](https://learn.microsoft.com/en-us/powershell/powerapps/get-started-powerapps-checker?view=pa-ps-latest) — `pac solution check`, import, upgrade and automated checker calls.

### Automated testing, load, and security checks

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server), [Testing tools for client-side development](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/testing-tools-client) and [Test Studio](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/test-studio) — unit testing, FakeXrmEasy and canvas test limits.
- [Power Platform Playwright samples overview](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview), [Playwright samples repository](https://github.com/microsoft/power-platform-playwright-samples), [Playwright documentation](https://playwright.dev) and [Important changes and deprecations in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) — end-to-end automation and the Test Engine deprecation.
- [What is Azure Test Plans?](https://learn.microsoft.com/en-us/azure/devops/test/overview) — manual, exploratory and automated test plans and UAT.
- [Recommendations for performance testing](https://learn.microsoft.com/en-us/power-platform/well-architected/performance-efficiency/performance-test), [Set up and run load tests for Dynamics 365 solutions](https://learn.microsoft.com/en-us/dynamics365/guidance/resources/test-scale-dynamics-365-solution), [What is Azure Load Testing?](https://learn.microsoft.com/en-us/azure/app-testing/load-testing/overview-what-is-azure-load-testing) and [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — scenarios, load testing and throttling.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — permission and connector test controls.

### Pipeline gates and platform tools

- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies) and [Approvals and approvables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — build validation and release approval controls.
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - required checks, environment protection and platform task/action tooling.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/), [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/), [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse build, validation, configuration and limits.
- [Configure deployment assurance](https://alm4dataverse.github.io/stable/setup/deployment-assurance/) and [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/) — opt-in preflight and verification, and the browser-test configuration.

### ALM guidance and background

- [Application lifecycle management with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm), [Environment strategy for ALM](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) and [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — the wider lifecycle, environment model and deprecated migration guidance.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Review and quality at agent speed](pro-code/review-and-quality.md)
- [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md)
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md)
- [Test data, validation environments and quality gates](test-data-and-quality-gates.md)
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
