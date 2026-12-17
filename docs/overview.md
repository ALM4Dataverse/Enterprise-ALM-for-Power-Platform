---
description: "Power Platform Enterprise ALM Bible: principles, approaches, delivery, testing and recovery, with implementation tabs for three enterprise routes."
---

# Power Platform Enterprise ALM Bible

> [!NOTE]
> **PREVIEW:** This book is an early public preview. Content, comparisons and examples are still being reviewed and may change.

Application lifecycle management (ALM) is the set of practices, decisions and controls that carry a business application from an idea to production and through every change after that. In Microsoft Power Platform and Dynamics 365, ALM touches far more than code. It involves environments that hold data and configuration, Dataverse solutions that package components, source control that records intent, build processes that create deployable artefacts, and deployment processes that change live business systems.

Here's the central idea of this book: reliable delivery comes from a small number of habits applied consistently. A change should be traceable to a reviewed source commit. A package should be built once and promoted unchanged. Environment-specific values should live with the environment, not inside the package. Every production change should be observable, approved by the right people, and recoverable by a plan you've tested. Tools support those habits; they don't replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Figure 1 shows the lifecycle this guide uses throughout. Work moves from a planned change into a development environment, is captured in source control, packaged by a build, and promoted through validation and approval into production. Operation doesn't end the cycle. Monitoring, environment comparison, incident reviews and user feedback feed the next change and expose weaknesses in the controls around it.

## Scope and audience

This book covers ALM for applications built on Power Platform, including Power Apps, Power Automate, Power Pages, Microsoft Copilot Studio, Microsoft Copilot Managed Runtime apps and Dynamics 365 customer engagement apps that run on Dataverse. It focuses on the path from a maker's change to a running production application: source control, solution design, environments, builds, deployment settings, data and assets, validation, approvals, recovery and governance.

It's written for several readers who share responsibility for that path.

| Reader | Typical concerns | Useful starting point |
| --- | --- | --- |
| Makers and citizen developers | Moving work out of a personal environment without losing control of changes | [Principles](principles.md), then [Environments and solutions](environments-and-solutions.md) |
| Professional developers | Source layout, build automation, code components, tests and release pipelines | [Source control](source-control.md), [Build and artefacts](build-and-artifacts.md), [Testing and validation](testing-validation.md) |
| Environment and platform administrators | Tenant topology, security groups, capacity, managed environments, identities and audit | [Environments and solutions](environments-and-solutions.md), [Security and governance](security-governance.md) |
| Release managers and technical leads | Approval gates, release windows, hotfixes, evidence and recovery plans | [Approvals and recovery](approvals-recovery.md), [Testing and validation](testing-validation.md) |
| Architects and ALM leads | Choosing an approach, setting standards and assessing an existing process | [Approaches compared](approaches.md), [Principles](principles.md) |

The guide assumes basic familiarity with Dataverse solutions, but it explains each term the first time it matters. If a term is unfamiliar, the [Enterprise ALM Bible glossary](glossary.md) collects the definitions used here and points you to the relevant chapters. If you just want a short definition of ALM and a quick steer on where to start, [Quick answers](quick-answers.md) covers both in a couple of minutes.

This guide doesn't cover application design, licensing negotiation, detailed tenant administration unrelated to ALM, or the Finance and Operations application lifecycle toolchain, which uses different tooling. It also doesn't reproduce the step-by-step setup instructions for ALM4Dataverse. Those live in the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/) and the provider quickstarts.

## A crowded landscape of approaches

Power Platform teams can choose from several ways to move solutions between environments. Some teams export and import solution files by hand. Some use the source control integration built into Power Apps. Some use Power Platform Pipelines, the in-product deployment feature, or build their own Azure DevOps pipelines or GitHub workflows around the Power Platform CLI (PAC CLI), Power Platform Build Tools or GitHub Actions. ALM4Dataverse is an open-source implementation of the last pattern.

This book concentrates its implementation depth on three enterprise routes: **ALM4Dataverse**, a **custom Azure DevOps pipeline** and a **custom GitHub Actions workflow**. Every chapter's **Implementation by approach** tabs give the tasks, actions, commands and controls for each. Power Platform Pipelines and manual delivery remain in the comparisons where they affect a decision, so you can tell when a platform-native option fits, without pretending this book gives a full Pipelines implementation manual.

The approaches compared across the guide are:

| Approach | What it is | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- |
| Manual export and import | A maker exports a solution and someone imports it into the next environment | Releases are rare, the team is small, and documented manual checks are enough | Error-prone repetition, weak evidence and few controls on what reaches production |
| Dataverse Git integration | Built-in syncing of solutions and solution objects between a developer environment and Azure DevOps or GitHub | Makers want familiar source control without leaving Power Apps, and have simple branch flows | Deployment, validation and approvals still need pipelines or another process |
| Power Platform Pipelines | In-product deployment pipelines configured by admins and run by makers | Makers should deploy with a few clicks, targets are managed environments, and solution-only deployment fits | Single development environment per solution, one solution per deployment, managed target and licensing requirements |
| Custom provider pipelines | Azure DevOps pipelines or GitHub workflows assembled from PAC CLI, Build Tools or GitHub Actions | The team needs control over build steps, review, approvals, multiple solutions, data, identities or cross-tenant flows | The team owns and maintains the pipeline logic, security and edge cases |
| ALM4Dataverse | A shared automation framework layered on Azure DevOps or GitHub Actions | The team wants configuration-driven export, dependency-ordered deployment, settings, data and hooks without writing every step | Operating repositories, identities, provider permissions, retention and custom hooks remains the team's responsibility |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | A maintained framework closely matches an existing provider, process and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

The [approaches hub](approaches.md) examines these options in detail, with a full [comparison of the approaches](approach-comparison.md) and a [decision guide](choosing-an-approach.md). The short version is that the right choice depends on team size, release frequency, regulatory expectations, existing provider investment, licensing, the number of solutions that must move together, and the appetite for operating CI/CD infrastructure. If you'd rather skip the feature matrix and start from constraints, the [Quick answers](quick-answers.md) table is a sensible first screen.

## How the guide thinks about the lifecycle

The guide treats delivery as a feedback loop rather than a single successful deployment. A change is planned against business risk, built once from reviewed source, validated and approved, then observed in operation. What happens after release becomes evidence for the next round of controls and improvements.

![Lifecycle loop from planning change and risk through reviewed source, building once, release and deployment, operations, and learning from evidence](assets/diagrams/lifecycle-habits.svg)

*Figure 2. Delivery is a feedback loop: reviewed source, built-once packages, operations and evidence shape the next set of controls.*

This is why the book links deployment design to testing, approvals, recovery and governance instead of treating them as separate projects. Each later page describes one part of the loop and gives implementation tabs for the three enterprise routes.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Map of the guide

The guide is organised into the groups below. Every page can be read on its own, but the pages reference one another, so you can start with the decision in front of you and follow the detail when you need it. This map names every destination page.

| Group | Pages |
| --- | --- |
| Start here | [Enterprise ALM Bible overview](overview.md) · [Quick answers](quick-answers.md) · [Glossary](glossary.md) |
| Foundations | [Power Platform ALM principles and best practices](principles.md) · [Core principles](core-principles.md) |
| Anti-patterns | [Anti-patterns overview](anti-patterns.md) · [Editing production directly](anti-patterns/editing-production-directly.md) · [Desktop zip releases](anti-patterns/desktop-zip-releases.md) · [Rebuilding for every environment](anti-patterns/rebuilding-for-every-environment.md) · [Target values and secrets in Git](anti-patterns/target-values-and-secrets-in-git.md) · [Giant or uncontrolled solutions](anti-patterns/giant-or-uncontrolled-solutions.md) · [Unmanaged customisations downstream](anti-patterns/unmanaged-customizations-downstream.md) · [Broad, long-lived credentials](anti-patterns/broad-long-lived-credentials.md) · [Approval after deployment](anti-patterns/approval-after-deployment.md) · [Successful import as a working release](anti-patterns/successful-import-as-working-release.md) · [Solutions-only thinking](anti-patterns/solutions-only-thinking.md) |
| Section landings | [Foundations](foundations.md) · [Delivery pipeline](delivery-pipeline.md) · [Operations and reference](operations-and-reference.md) · [Choose a route](choose-a-route.md) |
| Environments and solutions | [Power Platform environments, solutions and branching models](environments-and-solutions.md) · [Environment topology](environment-topology.md) · [Branching strategies and environments](branching-strategies.md) · [Solutions and branching](solutions-and-branching.md) |
| Source control | [Power Platform source control and repository structure](source-control.md) · [Repository structure](repository-structure.md) · [Branches and reviews](branches-and-reviews.md) |
| Approaches | [Power Platform ALM approaches](approaches.md) · [Approaches compared](approach-comparison.md) · [Choosing an approach](choosing-an-approach.md) |
| Builds and deployment settings | [Power Platform builds, packages and release artefacts](build-and-artifacts.md) · [Build process](build-process.md) · [Artefact management](artifact-management.md) · [Dependencies and pinning](dependencies-and-pinning.md) · [Dataverse deployment settings, connections and identities](deployment-settings.md) · [Connections and connection references](connections-and-connection-references.md) · [Settings and secrets](settings-and-secrets.md) · [Deployment identities](deployment-identities.md) |
| Data, assets and hooks | [Dataverse configuration data, assets and hooks in ALM](data-assets-hooks.md) · [Data movement principles](data-movement-principles.md) · [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md) · [Data and asset approaches](data-assets-approaches.md) |
| Artefact guides | [Solutions and packages in ALM](artifacts/solutions-and-packages.md) · [Custom connectors and API integrations](artifacts/custom-connectors.md) · [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md) · [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md) · [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md) · [Power Apps Code Apps in ALM](artifacts/code-apps.md) · [Power Pages sites in ALM](artifacts/power-pages-sites.md) · [Azure infrastructure in ALM](artifacts/azure-infrastructure.md) · [SharePoint templates and site artefacts in ALM](artifacts/sharepoint-templates.md) · [Configuration and reference data in ALM](artifacts/configuration-reference-data.md) · [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md) · [Security roles, teams and assignments in ALM](artifacts/security-roles-assignments.md) · [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md) · [Release artefacts, manifests and evidence in ALM](artifacts/release-artifacts-evidence.md) |
| Platform guides | [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md) · [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md) · [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md) · [Power Apps canvas apps in ALM](power-apps-canvas.md) · [Power Automate cloud flows in ALM](power-automate-cloud-flows.md) · [Dataverse for Teams environments in ALM](dataverse-for-teams.md) |
| Testing and validation | [Power Platform ALM testing and validation](testing-validation.md) · [Testing strategy](testing-strategy.md) |
| Approvals and recovery | [Power Platform deployment approvals, promotion and recovery](approvals-recovery.md) · [Approvals and promotion](approvals-and-promotion.md) · [Recovery](recovery.md) · [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md) |
| Security, governance and operations | [Power Platform ALM security, governance and operations](security-governance.md) · [Release supply chain](release-supply-chain.md) · [Governance and operations](governance-and-operations.md) |

The pages also link to the existing ALM4Dataverse guides for configuration, setup and day-to-day operations rather than repeating their reference detail.

## Choose your starting point

Most readers arrive with a specific decision. The diagram below routes the most common questions to the section that addresses them first. The linked map above names every destination page.

![Reading map from the first decision to principles, environments and solutions, approaches, source control, builds, testing, approvals, security and the implementation tabs](assets/diagrams/reading-map.svg)

*Figure 3. The reading map routes your first decision to the section that answers it, then points to the detail when you need it.*

If you're new to the topic, start with [principles](principles.md) and then [environments and solutions](environments-and-solutions.md). Those two pages establish the vocabulary and design choices that every later page builds on. If you already have a working process, start with [approaches](approaches.md) and use the assessment guidance in [principles](principles.md) to find the weakest control point before changing tools. For one-line definitions and a quick starting screen, use [Quick answers](quick-answers.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse is an MIT-licensed implementation of a repository-based ALM flow for Dataverse applications on Azure DevOps or GitHub Actions. It organises delivery around four operations that map to the lifecycle in Figure 1: EXPORT captures development changes into a branch, BUILD creates a numbered immutable package, DEPLOY promotes that package using target-specific settings, and IMPORT rebuilds or synchronises a development environment from source. Hooks, configuration data, assets, Solution Checker analysis and optional deployment validation extend the package without changing the core flow.

    It's one option, not a prerequisite for the practices in this guide. Teams can adopt it for one application while other applications use Power Platform Pipelines, simple manual releases or their own workflows. For the detailed view of what it automates and what remains the team's job, see the [repository overview](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-works), [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), and the [FAQ](https://alm4dataverse.github.io/stable/faqs/). Configuration detail lives in the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), and the comparison with Power Platform Pipelines and hand-written pipelines is covered in the [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines).

=== "Custom Azure DevOps pipeline"

    Choose Azure DevOps when your organisation already uses Azure Repos, Azure Pipelines, service connections and Key Vault. Start with the [source-control route](source-control.md), then build the smallest loop: export or validate source, pack a numbered artefact and import it into one test environment with its own service connection and variable group. Add approval-protected production only once that loop is repeatable.

    Use the tabs on each chapter for implementation detail: **ALM4Dataverse** for the configuration-driven framework, **Custom Azure DevOps pipeline** for a hand-built pipeline using Power Platform Build Tools or PAC CLI, and **Custom GitHub Actions workflow** for the GitHub equivalent. Power Platform Pipelines remains a platform-native alternative for managed single-solution deployments, but this book's implementation depth concentrates on the three enterprise paths above.

=== "Custom GitHub Actions workflow"

    Choose GitHub when your organisation already uses GitHub for source control, reviews and Actions. Start with the [source-control route](source-control.md), then build the smallest loop: pack a numbered artefact from a reviewed commit, upload it as an artefact or Release, and import it into one test environment using an environment-scoped application identity. Add a production environment with reviewers only once that loop is repeatable.

    Use the tabs on each chapter for implementation detail: **ALM4Dataverse** for the configuration-driven framework, **Custom GitHub Actions workflow** for a hand-built workflow using Microsoft's Power Platform Actions or PAC CLI, and **Custom Azure DevOps pipeline** for the Azure DevOps equivalent. Power Platform Pipelines remains a platform-native alternative for managed single-solution deployments; this book concentrates on the three enterprise paths above.

## References and implementation resources

### Microsoft ALM and platform guidance

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) — Microsoft's working definition of ALM and its scope across Power Platform.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, automation and licensing in one place.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — development, test and production separation, and multi-geography service update considerations.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies and the solution lifecycle.
- [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) — adoption-level guidance for moving toward automated ALM.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — environment types, groups, routing and managed environments at tenant scale.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — the capabilities and licensing context behind platform-managed governance.
- [Power Platform Well-Architected: Operational excellence](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/) — design guidance that connects ALM with operational reliability.
- [Center of Excellence Starter Kit](https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit) — Microsoft's toolkit for tenant-wide governance and ALM visibility.

### Pipelines, source control and automation

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — in-product pipelines, supported scope, ordering and managed environment requirements.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — syncing solutions and objects with Azure DevOps or GitHub from Power Apps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — the Azure DevOps task set for export, build, deployment and checker analysis.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's GitHub Actions for solution export, build and deployment.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installation and command groups for `pac` automation.
- [PAC CLI solution command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, import, pack, unpack and checker commands.
- [PAC CLI pipeline command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) — listing and running in-product pipelines from automation.
- [Power Platform Build Tools repository](https://github.com/microsoft/powerplatform-build-tools) — source for the Azure DevOps tasks.
- [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — source for Microsoft's GitHub Actions.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status and context for teams evaluating older accelerators.

### Provider controls and supply-chain security

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — permissions, protected resources and pipeline security practices.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — reviewer requirements, build validation and merge controls in Azure Repos.
- [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — approval and check configuration for Azure Pipelines environments.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) — script injection, least-privilege tokens, pinning and runner security.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — environment protection rules, reviewers and wait timers.

## Related reading

- [Quick answers](quick-answers.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Choosing a Power Platform ALM approach](choosing-an-approach.md)
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Glossary](glossary.md)
- [Anti-patterns](anti-patterns.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
