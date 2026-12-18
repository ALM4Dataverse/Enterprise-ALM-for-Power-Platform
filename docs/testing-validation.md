---
description: "Compare Power Platform ALM testing and validation approaches, from Solution Checker and build validation to integration, UI, load and user acceptance checks."
---

# Power Platform ALM testing and validation

A successful deployment proves that a pipeline imported a package and completed its steps. It doesn't prove that a flow still runs, that a security role sees the right records, or that a business process produces the correct outcome. Those claims need different evidence, collected at different lifecycle points.

This page separates validation, testing and deployment success, then sets out how ALM4Dataverse — the primary enterprise implementation route this book uses — adds checks and gates, and compares the native capability of custom Azure DevOps pipelines and custom GitHub Actions workflows with what you would have to extend to match. For the practical detail, see [A Power Platform testing strategy for ALM](testing-strategy.md): it covers the test portfolio, managing test data and shared environments, where checks run across pull request, scheduled and release gates, and what ALM can and cannot prove.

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

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse makes Solution Checker and deployment validation optional parts of BUILD, alongside a preview comparison workflow. PAC Solution Checker can run against packed solution zips before deployment validation, with findings at or above a configurable threshold failing the build. Deployment validation authenticates against a named validation environment, packages the artefact, and runs the normal deployment script there, so an import, upgrade or hook failure fails the build. Merge gating isn't created for you: you make validation a required check with an Azure DevOps build validation branch policy or a GitHub ruleset or branch protection required check. Optional COMPARE runs read-only Environment Analysis as a **PREVIEW** feature whose results may be incomplete or incorrect; it reports drift and deployment impact and doesn't gate DEPLOY. ALM4Dataverse supplies no unit, UI or load tests or UAT sign-off.

For the detailed behaviour, configuration keys, shared validation environment caveats and exact links, see the [ALM4Dataverse implementation guidance](testing-strategy.md#how-alm4dataverse-approaches-this) in the test strategy page.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for testing and validation, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift design, security review and maintenance onto your team.

### Custom Azure DevOps pipeline

Azure DevOps natively supplies the gating and orchestration primitives: branch policies and build validation, environments with approvals and checks, pipeline templates, test result publishing for frameworks such as Pester and Playwright, pipeline artefacts, retention and deployment history. Microsoft's Power Platform Build Tools adds tasks such as `PowerPlatformChecker@2`, `PowerPlatformImportSolution@2`, `PowerPlatformApplySolutionUpgrade@2` and `PowerPlatformPublishCustomizations@2`, and the Power Platform CLI covers solution check, import, upgrade and data operations, so the underlying actions are available.

What you would have to build and maintain to match ALM4Dataverse is the validation layer itself: configuration-driven checker thresholds, rule sets and report publication; a consistent deployment-validation sequence that renders target settings and packages the artefact before import into a disposable or serialised environment; hook and evidence handling tied to the build identity; shared templates that keep validation environments, test steps and result publication aligned across repositories; and a drift-comparison equivalent to Environment Analysis, including its scope limits and honest reporting. Test authoring, test data, result triage and UAT sign-off stay with your team in either case.

### Custom GitHub Actions workflow

GitHub Actions natively supplies workflows, reusable workflows, composite actions, rulesets and required status checks, environments with protection rules and reviewers where the plan allows, OIDC federation, artefacts, Releases and run history. Microsoft's Power Platform Actions, including `check-solution@v1`, `import-solution@v1`, `upgrade-solution@v1` and `publish-solution@v1`, and the Power Platform CLI provide the corresponding solution check, import, upgrade, publish and data operations, so the platform capabilities are reachable from workflows.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform validation layer: checker configuration, threshold enforcement and report retention; a packaged-artefact validation flow that renders deployment settings and validates against a disposable or serialised environment without rebuilding; reusable workflows that keep test steps, environment targeting and evidence consistent across repositories and respect plan limits on required reviewers; and a drift-comparison equivalent to Environment Analysis with comparable scope and caveats. Unit, UI, load, security and acceptance testing remain your responsibility in both routes.

## Strengths, limitations, and fit boundaries

Every approach benefits from a deliberate test portfolio. The differences are in how much of the validation lifecycle is already encoded, how easy it is to add checks, and who owns the evidence. ALM4Dataverse is the primary implementation route this book uses; custom Azure DevOps pipelines and custom GitHub Actions workflows are compared on their native provider capability and the validation layer you would extend to match it. Third-party and community tools are supporting context, and [approaches compared](approach-comparison.md) covers the wider landscape.

| Route | Native capability | Limits and what you extend or own |
| --- | --- | --- |
| ALM4Dataverse (primary) | Configurable Solution Checker and deployment validation in BUILD; artefacts and hooks tested as deployed; reports kept with builds; preview drift comparison through Environment Analysis | Optional checks are not automatic merge gates; shared validation state needs discipline; no built-in functional or load tests; preview limits. You own test suites, test data and UAT sign-off |
| Custom Azure DevOps pipeline (alternative) | Azure Pipelines branch policies, approvals, environment deployment history and broad test-tool support; Power Platform Build Tools and PAC CLI cover checker, import, upgrade and publish operations | You build and maintain checker thresholds and report publication, validation-environment handling, packaged-artefact validation flow, reusable templates, drift comparison and flaky test management |
| Custom GitHub Actions workflow (alternative) | Workflows, rulesets and required checks, environment protection (plan permitting), artefacts and Releases; Power Platform Actions and PAC CLI cover solution check, import, upgrade and publish | You build and maintain checker reporting, validation-environment orchestration, reusable validation workflows, plan-aware gating, evidence retention, drift comparison and test maintenance |
| Third-party and community tools | Specialised capabilities such as mocking, UI automation, and test management | Support, licensing, and integration effort vary; not a complete governance model alone. Complement the primary route where a specific test capability is missing |

A sensible progression starts with static checks and deployment validation, adds unit tests around frequently changing code, automates a few critical user journeys, and keeps UAT focused on risk and outcomes. Whether validation is a hard merge gate or a pre-release checkpoint depends on change risk and environment maturity. Validation environments must stay representative and safe to mutate, test data must be controlled, and reports must tie to an exact build and be retained for release decisions and incident reviews.

## References and implementation resources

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

- [Azure Pipelines branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies) and [Approvals and approvables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — build validation and release approval controls.
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — required status checks and environment protection.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for custom validation pipelines.

### ALM guidance and background

- [Application lifecycle management with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [Environment strategy for ALM](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — the wider lifecycle and environment model.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/)
- [Solutions and Solution Checker](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
