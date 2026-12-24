---
description: "Know what each Power Platform check proves and what it can't, keep test data and shared environments under control, and put gates where they stop failures."
---

# Testing

A successful deployment proves that a pipeline imported a package and completed its steps. It doesn't prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

## Validation, testing and deployment success

**Validation** asks whether an artefact is fit to enter an environment: static analysis, package and dependency checks, settings checks, and an import or upgrade into a representative target. **Testing** asks whether behaviour matches expectations.

**Deployment success** is only the pipeline record that automation completed; as [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) notes, a success tag records completion of automation, not functional acceptance testing. The gates below run from pull request to production. Each reduces a specific risk, and none replaces the others.

![Quality gates from pull request checks through build validation, testing, business acceptance, and production](assets/diagrams/quality-gates.svg)

*Figure 1. Quality gates combine automated checks, deployment validation, testing, and human acceptance; each gate produces evidence and a clear pass or fail decision.*

| Question | Activity | Typical evidence | What it cannot show |
| --- | --- | --- | --- |
| Will the package build and pass static rules? | Build validation and static analysis | Packed solutions, checker report, unit results | Runtime behaviour, target state, user experience |
| Will it import or upgrade here? | Deployment validation in a compatible environment | Import status, solution history, hook and settings logs | Business outcomes or production traffic behaviour |
| Does a component work with Dataverse? | Integration and component tests | API assertions, record states, flow and plug-in results | Whether users complete end-to-end tasks |
| Can users complete journeys in the app? | UI end-to-end and exploratory tests | Browser results, screenshots, defect records | Scale, resilience, or all accessibility needs |
| Does it meet a real business need? | User acceptance testing (UAT) and feedback | Approval decisions, acceptance criteria, sign-off | Long-term operational health without monitoring |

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

- **Solution Checker is static analysis, not a test suite.** It checks unmanaged solutions against best-practice rules for web resources, plug-in registrations, flows, workflow activities and Power Fx; passing doesn't guarantee import because it can't know the target environment. Managed environments can warn or block imports with critical findings; review rule severity and exclusions.
- **Server-side code needs its own tests.** Dataverse ships no testing framework; official docs point to community frameworks such as FakeXrmEasy with a .NET test framework, which Microsoft doesn't support. Mocked unit tests catch logic mistakes quickly; fewer integration tests confirm behaviour against real Dataverse. [Tests and analysis for code](unit-testing-and-static-analysis.md) covers the fake-based tests, compile-time analysers and package-time checker rules in depth.
- **UI automation requires deliberate tool choice.** Test Studio is a low-code canvas option limited by components, PCF controls, nested galleries and media controls. Test Engine was deprecated in April 2026; Microsoft's replacement is the open-source Power Platform Playwright samples framework for canvas, model-driven, custom pages and Gen UX. Focus UI tests on high-value journeys; selectors and data are costly to maintain. Run them as representative personas rather than an administrator, and keep the journey list short enough that a failure is investigated the same day. Treat flakiness as a defect in the suite: a gate that cries wolf trains everyone to ignore real failures.
- **Performance testing is not a casual pipeline step.** Well-Architected guidance recommends defined scenarios, gradual load, multiple test identities where appropriate, and avoiding request bursts that trigger throttling. Test with realistic data volume, not an empty developer environment.
- **Security needs negative tests.** Testing only as a System Administrator hides missing privileges, business unit scope errors and field-level security problems. Include one persona per major role, and confirm DLP policies and connectors match the environment.

### Choose checks for the change in front of you

For [build 184](release-story.md), the biggest risks are giving a supplier the wrong payment terms and sending the wrong value to finance. Run a fast test that approval is refused without a term. Exercise the real plug-in registration on an upgraded target. Approve one supplier in test and check the term that arrives in the finance test system. Then list what test can't prove. It uses a different connection and account from production, so the first real supplier needs watching all the way into finance.

## Test data and shared environments

Tests are only as trustworthy as their data and their environment. A precise assertion against colliding, drifting fixtures teaches you nothing. A gate placed after the expensive deployment it was meant to protect is theatre.

Two principles help. **Isolation before realism:** a check nobody else can disturb beats a realistic one that fails because another branch deployed into it. Serialise, separate or rebuild the target until contention stops being the explanation.

**Failures return to source:** a failed gate means a new reviewed change and a new build, never a retry of the same package or an edit to the target until it passes. Retrying hides defects; editing the target destroys the evidence.

Test data should be deterministic enough to assert on, isolated enough that parallel runs do not collide, and approved for its environment. Script-generated synthetic data is easiest to control and reset. Production copies need privacy and residency review, masking where necessary, and a controlled process. Never put production personal data in source control or lower environments without justification.

For isolation, use unique keys or prefixes per run, create fixtures through APIs or scripts, and clean up or recreate environments on a schedule. Seeding can use Configuration Migration Tool schemas, PowerShell modules such as `Rnwood.Dataverse.Data.PowerShell`, `pac data`, Dataverse Web API scripts or hooks.

When hooks are shared with production deployments, make them target-aware so sample data is skipped in production, as [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/#identify-the-target) describes. Keep test data out of production release artefacts unless it is genuinely production configuration.

Shared validation and test environments create hazards. A validation environment shared by several branches can receive concurrent imports, hooks and data changes that interfere with each other. It is not reset automatically after validation, upgrades are not reversed by a later baseline deployment, and its state drifts from production in ways that change what validation proves.

Options include serialising runs, separate targets per active branch, deliberate refresh from a known baseline, and limited hook side effects. Managed Environments add governance such as checker enforcement, but they do not make a shared environment an isolated test fixture.

Validation can also be destructive. Solution upgrades can remove components and data. App package installation cannot be rolled back. Migrations and hooks change records. Flows can send real emails or call paid services. Prefer a disposable sandbox that is safe to rebuild, verify backups and restore procedures, and use test endpoints or disabled integrations for outbound actions.

A cancelled run can skip its cleanup step. Tag synthetic records with a run identifier and expiry, and have a scheduled job remove expired test records only after checking the run is no longer active. Keep the seed version, counts, outcome and cleanup result on success as well as failure. If you can't safely identify the rows, reset a disposable target instead.

## Where checks run

Gates are most useful when they match the risk. Pull request checks should be fast and deterministic enough for every change. Deployment validation should run against a realistic target before promotion. Scheduled checks catch drift and regressions that change-based gates miss. Release gates combine technical evidence with human approval and operational readiness.

![Validation and acceptance sequence from developer commit through pull request checks, Solution Checker, validation environment, test environment, business acceptance and production smoke checks](assets/diagrams/testing-sequence.svg)

*Figure 2. One release candidate moves from pull request checks through validation, testing, acceptance and production, carrying evidence rather than being rebuilt at each stage.*

| Stage | Typical trigger | What it should prove | If it fails |
| --- | --- | --- | --- |
| Local and pre-commit | Developer action or hook | Code compiles, lint and unit checks pass | Fix before sharing; do not rely on local checks alone |
| Pull request CI | Commit or pull request | Packages build, static threshold and unit tests pass, reviews are present | Block merge via policy or ruleset; return reports |
| Build deployment validation | Branch build | Artefact imports or upgrades in a compatible environment, hooks complete | Fail the build; inspect target state before retrying |
| Integration and UI tests | Test deployment, nightly, or pre-release | Critical APIs, flows and journeys work with seeded data and personas | Stop promotion, fix source, build again |
| Scheduled and continuous checks | Timer, drift comparison, alert | Environment still matches expectations, dependencies are supported, performance is stable | Investigate; correct the environment or release new code |
| Release and post-deployment | Approval and production deployment | Change is authorised, recovery is ready, smoke checks and monitoring confirm health | Pause promotion, recover or forward-fix, record the decision |

Keep observing separate from mutating. A read-only preflight earns its place because it can fail before anything changes. It answers "will this deployment work here, and can we prove it?" while the target is still untouched, and its failure leaves evidence instead of a half-applied release.

Verification afterwards is a different question, answered by independent observation — installed versions, activated processes, applied values — not by repeating the deployment log's claim that it succeeded. The moment a check "fixes" the target so it can pass, it stops being a check and becomes an unreviewed change.

That is why backup readiness belongs in preflight, before you need it. Tooling can automate any of this, but the ordering principle needs no product: observe first, mutate once the evidence says you may, then observe again.

> [!TIP]
> **Map every gate to one risk.** If a check passes and no plausible failure becomes harder
> to ship, it is costing time without buying control. If a failure mode has no cheap
> automated check, add monitoring or a manual control instead of pretending the gate
> covers it.

## What testing can't tell you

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

[Choose the checks and where they run](https://alm4dataverse.github.io/stable/usage/quality-and-validation/). A `preDeploy` UI test exercises the old app; use `postDeploy` for the new one. Check that a failed test really stops promotion before you rely on it.

[Rehearse a build in a validation environment](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation). Choose one BUILD can safely change, because it won't be reset. If you suppress a warning, give the reason and limit it to one solution.

## References and implementation resources

- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — rule coverage, severities, report columns, warn and block modes, exclusions and the caveat that a pass does not guarantee import success.
- [Power Platform Playwright samples overview](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview) — end-to-end automation and the Test Engine deprecation.
- [Recommendations for performance testing](https://learn.microsoft.com/en-us/power-platform/well-architected/performance-efficiency/performance-test) — scenarios, load testing and throttling.

## Related reading

- [Tests and analysis for code](unit-testing-and-static-analysis.md): the fast layer underneath.
- [Data migration](data-migration-and-reconciliation.md): test a change to live records.
- [Approvals and promotion](approvals-and-promotion.md): turn the results into a decision.
