---
description: "Compare Power Platform ALM testing and validation approaches, from Solution Checker and build validation to integration, UI, load and user acceptance checks."
---

# Power Platform ALM testing and validation

A successful deployment proves that a pipeline imported a package and completed its steps. It doesn't prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

This page separates validation, testing, and deployment success, compares how common approaches handle them, and shows where ALM4Dataverse fits. For the practical detail, see [A Power Platform testing strategy for ALM](testing-strategy.md): it covers the test portfolio, managing test data and shared environments, where checks run across pull request, scheduled and release gates, and what ALM can and cannot prove.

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

## Comparing testing and validation across approaches

The approaches differ in how much validation is built in, how easily tests run, and where approval sits.

| Approach | Built-in validation | Test execution and gating | Fit and limitations |
| --- | --- | --- | --- |
| Manual checks and maker portals | Solution Checker in the maker portal; manual import | People run tests; gates rely on discipline | Small teams and low-risk changes; weak repeatability and evidence |
| Git integration and Power Platform Pipelines | Target pre-deployment checks for dependencies, connections, and environment variables; managed environment checker enforcement | Approvals and delegated deployments; custom host extensions add pre-export, pre-approval, and pre-deployment logic via Power Automate | Maker-centric, solution-focused teams; arbitrary test suites need external integration or custom host work; targets require managed environments and licensing |
| Custom Azure DevOps or GitHub pipelines | Whatever you script: checker, unit, integration, UI, load, and security checks | Branch policies, required status checks, environment approvals, artefact retention | Maximum flexibility and maintenance burden; needs engineering capacity and secure runner and secret design |
| ALM4Dataverse | Optional Solution Checker and deployment validation in BUILD; preview read-only environment comparison | Validation fails the build; merge gating is configured in the source-control provider; COMPARE reviews drift and impact | Teams on GitHub Actions or Azure Pipelines wanting configurable validation and evidence without building pipelines from scratch; no functional test suite |
| Third-party and community tools | Varies; community frameworks add unit testing, mocking, and UI automation | Integration depends on pipeline support and licensing | Useful complements, especially for .NET unit tests and Playwright UI tests; evaluate maintenance and support |

### Manual checks and maker portals

Running Solution Checker in the maker portal and importing manually gives immediate feedback with no pipeline. Manual smoke tests and UAT remain essential for judgement and exploration. The limitation is consistency: a checker run someone chooses to perform isn't a gate, manual steps leave uneven evidence, and shared environments accumulate changes that make comparisons hard.

### Git integration and Power Platform Pipelines

Pipelines in Power Platform validate solution deployments against the target before deployment, catching missing dependencies and invalid connection or environment variable values. Approvals and delegated deployments separate the requester from the deploying identity. Automated tests beyond that rely on Power Automate gated extensions in a custom host or external CI/CD integration. This fits maker-led, solution-centric teams; teams with large custom codebases, UI suites, or load tests generally use a developer pipeline.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines can implement the whole portfolio: checker tasks, .NET and JavaScript runners, Playwright UI tests, API integration suites, load tests, policy scans, and report publishing. Azure Pipelines provides branch policies, approvals, and test reporting; GitHub offers rulesets, required status checks, and environment protection. These capabilities depend on pinned dependencies, least-privilege identities, isolated environments, deterministic data, and timeouts that don't orphan state. Azure Test Plans can organise manual UAT alongside automated results.

### Other test tooling and accelerators

Test Studio, Playwright samples, FakeXrmEasy, Azure Load Testing, and Azure Test Plans complement rather than complete an ALM strategy. ALM Accelerator for Power Platform is deprecated and shouldn't be chosen for new implementations. ALM4Dataverse and commercial products package validation and promotion mechanics, but you still decide what to test and what evidence is required.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse makes two validation steps optional parts of BUILD, alongside a preview comparison workflow. PAC Solution Checker can run against packed solution zips before deployment validation, with findings at or above a configurable threshold failing the build. Deployment validation authenticates against a named validation environment, packages the artefact, and runs the normal deployment script there, so an import, upgrade, or hook failure fails the build. Merge gating isn't created for you: you make validation a required check with an Azure DevOps build validation branch policy or a GitHub ruleset or branch protection required check. Optional COMPARE runs read-only Environment Analysis as a **PREVIEW** feature whose results may be incomplete or incorrect; it reports drift and deployment impact and doesn't gate DEPLOY. ALM4Dataverse supplies no unit, UI, or load tests, or UAT sign-off.

For the detailed behaviour, configuration keys, shared validation environment caveats and exact links, see [ALM4Dataverse footnote](testing-strategy.md#how-alm4dataverse-approaches-this) in the test strategy page.

</aside>

## Strengths, limitations, and fit boundaries

Every approach benefits from a deliberate test portfolio. The differences are in how much of the lifecycle is automated, how easy it is to add checks, and who owns the evidence.

| Approach | Strengths | Limitations | Better fit |
| --- | --- | --- | --- |
| Manual checks and maker portal tools | Minimal setup; quick feedback; people judge usability and business fit | Inconsistent gates; limited repeatability and reporting; easy to skip under pressure | Exploratory work, prototypes, small low-risk releases |
| Git integration and Power Platform Pipelines | Low-friction target validation; admin governance; approvals and delegated deployment | Tests beyond built-in checks rely on extensions or external pipelines; managed environment and licensing requirements; one solution per deployment | Maker-centric teams with modest custom code and solution-focused releases |
| Custom Azure DevOps or GitHub pipelines | Broadest automation; strong branch, approval, and reporting controls; any test tool | You own design, security, maintenance, runtime cost, and flaky test management | Teams with engineering capacity, multiple solution and asset types, or demanding compliance evidence |
| ALM4Dataverse | Configurable Solution Checker and deployment validation; artefacts and hooks tested as deployed; reports kept with builds; preview drift comparison | Optional checks are not automatic gates; shared validation state needs discipline; no built-in functional or load tests; preview limits | GitHub or Azure DevOps teams wanting repeatable build validation and evidence while running functional tests separately |
| Third-party and community tools | Specialised capabilities such as mocking, UI automation, and test management | Support, licensing, and integration effort vary; not a complete governance model alone | Complementing any approach where a specific test capability is missing |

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

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — pre-deployment validation, managed environment requirements, and run behaviour.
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
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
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
