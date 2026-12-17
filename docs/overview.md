---
description: "A practical enterprise ALM reference for Power Platform, Dynamics 365 and Copilot apps on Dataverse, with three implementation routes and shared baselines."
---

# Power Platform Enterprise ALM Bible

> [!NOTE]
> **PREVIEW:** This book is an early public preview. Content, comparisons and examples are still being reviewed and may change.

This book is a practical enterprise ALM reference for Power Platform, Dynamics 365 and Copilot apps on Dataverse. Application lifecycle management (ALM) is the set of practices, decisions and controls that carry a business application from an idea to production and through every change after that. In Power Platform, that path is broader than solution files: it runs from environments and source control to build-once packages, deployment settings, connections and identities, data and assets, platform-specific runtime quirks, validation, approvals, recovery, security and operations.

## Why "enterprise ALM"

Solution export and import is only the visible part of the lifecycle. Enterprise ALM covers the whole path a change takes and everything that makes the result trustworthy:

- **Environments and source control** — environment topology, separation of duties, branching models, repository layout and reviews that record intent.
- **Build-once artefacts** — one reviewed commit produces one immutable, numbered package that's promoted unchanged.
- **Deployment settings, connections and identities** — environment-specific values, connection references, environment variables, least-privilege deployment identities and secrets that stay with the target.
- **Data, assets and hooks** — configuration and reference data, custom connectors, Azure infrastructure, SharePoint templates, scripts and custom automation that travel with a release.
- **Platform-specific runtime quirks** — the behaviours of canvas apps, cloud flows, Copilot Studio agents, Copilot Managed Runtime apps, desktop flows, code apps and Dataverse for Teams that change how a safe deployment works.
- **Validation, approvals and recovery** — automated checks, disposable validation environments, reviewer gates, honest separation of duties, tested backups and rollback or hotfix plans.
- **Security, supply chain and operations** — pinned tools and actions, least-privilege tokens, protected branches, supply-chain review, monitoring, environment comparison and incident learning that feeds the next change.

The title's "enterprise" is deliberate: these concerns form one connected lifecycle, not a set of separate manuals. That said, the central idea is simple. Reliable delivery comes from a small number of habits applied consistently. A change should be traceable to a reviewed source commit. A package should be built once and promoted unchanged. Environment-specific values should live with the environment, not inside the package. Every production change should be observable, approved by the right people, and recoverable by a plan you've tested. Tools support those habits; they don't replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Figure 1 shows the lifecycle this book uses throughout. Work moves from a planned change into a development environment, is captured in source control, packaged by a build, and promoted through validation and approval into production. Operation doesn't end the cycle. Monitoring, environment comparison, incident reviews and user feedback feed the next change and expose weaknesses in the controls around it.

## How the book is organised

Every topic starts with a general explanation and a neutral comparison of the realistic options, so you can make the decision before choosing a tool. The implementation detail then appears in **Implementation by approach** tabs for three enterprise routes:

| Tab | Route | Shared baseline |
| --- | --- | --- |
| **ALM4Dataverse** | A shared automation framework layered on Azure DevOps or GitHub Actions and driven by application repository configuration | [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) |
| **Custom Azure DevOps pipeline** | Azure Pipelines YAML assembled from PAC CLI, Power Platform Build Tools or both | [Custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline) |
| **Custom GitHub Actions workflow** | GitHub Actions workflows assembled from PAC CLI, Microsoft's Power Platform Actions or both | [Custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline) |

Each tab links to the matching baseline in [Standard implementation setup](implementation-setup.md) and adds only what's specific to that topic: commands, configuration, ordering rules and provider quirks. The shared baselines cover the common identity, environment, build, approval, pinning and evidence practices once, so chapters don't repeat them. That keeps the lifecycle guidance comparable across routes and the route tabs focused on what actually differs.

## Other delivery options

Power Platform Pipelines, manual delivery and Dataverse Git integration appear where they affect a decision: in comparisons, trade-off tables and the decision guide. They're context for choosing and scoping a route, not additional implementation routes. This book doesn't try to be a full Power Platform Pipelines implementation manual, a manual-release runbook or a Dataverse Git integration tutorial; it tells you when those options fit and what still needs to be designed around them.

## Scope and audience

This book covers ALM for applications built on Power Platform: Power Apps, Power Automate, Power Pages, Microsoft Copilot Studio, Copilot Managed Runtime apps and Dynamics 365 customer engagement apps that run on Dataverse. It focuses on the path from a maker's change to a running production application: source control, solution design, environments, builds, deployment settings, data and assets, validation, approvals, recovery, security and governance.

Some platform surfaces have their own runtime behaviour and deployment rules. The platform guides cover [Copilot Studio agents](copilot-studio-agents.md), [Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md), [Copilot Managed Runtime apps](copilot-managed-runtime.md), [Power Apps canvas apps](power-apps-canvas.md), [Power Automate cloud flows](power-automate-cloud-flows.md) and [Dataverse for Teams environments](dataverse-for-teams.md). Read the relevant guide alongside the lifecycle chapters when your solution includes that surface.

It's written for several readers who share responsibility for that path.

| Reader | Typical concerns | Useful starting point |
| --- | --- | --- |
| Makers and citizen developers | Moving work out of a personal environment without losing control of changes | [Principles](principles.md), then [Environments and solutions](environments-and-solutions.md) |
| Professional developers | Source layout, build automation, code components, tests and release pipelines | [Source control](source-control.md), [Build and artefacts](build-and-artifacts.md), [Testing and validation](testing-validation.md) |
| Environment and platform administrators | Tenant topology, security groups, capacity, managed environments, identities and audit | [Environments and solutions](environments-and-solutions.md), [Security and governance](security-governance.md) |
| Release managers and technical leads | Approval gates, release windows, hotfixes, evidence and recovery plans | [Approvals and recovery](approvals-recovery.md), [Testing and validation](testing-validation.md) |
| Architects and ALM leads | Choosing an approach, setting standards and assessing an existing process | [Approaches compared](approaches.md), [Principles](principles.md) |

This book assumes basic familiarity with Dataverse solutions, but it explains each term the first time it matters. If a term is unfamiliar, the [Power Platform Enterprise ALM Bible glossary](glossary.md) collects the definitions used here and points you to the relevant chapters. If you just want a short definition of ALM and a quick steer on where to start, [Quick answers](quick-answers.md) covers both in a couple of minutes.

This book doesn't cover application design, licensing negotiation, detailed tenant administration unrelated to ALM, or the Finance and Operations application lifecycle toolchain, which uses different tooling. It doesn't reproduce the step-by-step setup and configuration instructions for ALM4Dataverse either. Those live in the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/), the provider quickstarts and the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

## The approaches compared

Power Platform teams can choose from several ways to move solutions between environments. This book implements three enterprise routes in depth: ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows, assembled around the Power Platform CLI (PAC CLI), Power Platform Build Tools and Microsoft's Power Platform Actions. The comparison also includes manual export and import through the maker portal, built-in Dataverse Git integration and in-product Power Platform Pipelines as context for choosing and scoping a route. ALM4Dataverse is an open-source implementation of the repository-based pattern.

The comparison baseline used throughout the book is:

| Approach | What it is | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- |
| ALM4Dataverse | A shared automation framework layered on Azure DevOps or GitHub Actions | The team wants configuration-driven export, dependency-ordered deployment, settings, data and hooks without writing every step | Operating repositories, identities, provider permissions, retention and custom hooks remains the team's responsibility |
| Custom Azure DevOps or GitHub pipelines | Azure DevOps pipelines or GitHub Actions workflows assembled from PAC CLI, Build Tools or Microsoft's Power Platform Actions | The team needs control over build steps, review, approvals, multiple solutions, data, identities or cross-tenant flows | The team owns and maintains the pipeline logic, security and edge cases |
| Manual export and import | A maker exports a solution and someone imports it into the next environment | Releases are rare, the team is small, and documented manual checks are enough | Error-prone repetition, weak evidence and few controls on what reaches production |
| Dataverse Git integration | Built-in syncing of solutions and solution objects between a developer environment and Azure DevOps or GitHub | Makers want familiar source control without leaving Power Apps, and have simple branch flows | Deployment, validation and approvals still need pipelines or another process |
| Power Platform Pipelines | In-product deployment pipelines configured by admins and run by makers | Makers should deploy with a few clicks, targets are managed environments, and solution-only deployment fits | Single development environment per solution, one solution per deployment, managed target and licensing requirements |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | A maintained framework closely matches an existing provider, process and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

The [approaches hub](approaches.md) examines these options in detail, with a full [comparison of the approaches](approach-comparison.md) and a [decision guide](choosing-an-approach.md). The short version is that the right choice depends on team size, release frequency, regulatory expectations, existing provider investment, licensing, the number of solutions that must move together, and the appetite for operating CI/CD infrastructure. If you'd rather skip the feature matrix and start from constraints, the [Quick answers](quick-answers.md) table is a sensible first screen.

## How the book thinks about the lifecycle

The book treats delivery as a feedback loop rather than a single successful deployment. A change is planned against business risk, built once from reviewed source, validated and approved, then observed in operation. What happens after release becomes evidence for the next round of controls and improvements.

![Lifecycle loop from planning change and risk through reviewed source, building once, release and deployment, operations, and learning from evidence](assets/diagrams/lifecycle-habits.svg)

*Figure 2. Delivery is a feedback loop: reviewed source, built-once packages, operations and evidence shape the next set of controls.*

This is why the book links deployment design to testing, approvals, recovery and governance instead of treating them as separate projects. Each later page describes one part of the loop and gives implementation tabs for the three enterprise routes.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Map of the book

The book is organised into the groups below. Every page can be read on its own, but the pages reference one another, so you can start with the decision in front of you and follow the detail when you need it. This map names every destination page.

| Group | Pages |
| --- | --- |
| Start here | [Power Platform Enterprise ALM Bible overview](overview.md) · [Quick answers](quick-answers.md) · [Glossary](glossary.md) |
| Foundations | [Power Platform ALM principles and best practices](principles.md) · [Core principles](core-principles.md) |
| Anti-patterns | [Anti-patterns overview](anti-patterns.md) · [Editing production directly](anti-patterns/editing-production-directly.md) · [Desktop zip releases](anti-patterns/desktop-zip-releases.md) · [Rebuilding for every environment](anti-patterns/rebuilding-for-every-environment.md) · [Target values and secrets in Git](anti-patterns/target-values-and-secrets-in-git.md) · [Giant or uncontrolled solutions](anti-patterns/giant-or-uncontrolled-solutions.md) · [Unmanaged customisations downstream](anti-patterns/unmanaged-customizations-downstream.md) · [Broad, long-lived credentials](anti-patterns/broad-long-lived-credentials.md) · [Approval after deployment](anti-patterns/approval-after-deployment.md) · [Successful import as a working release](anti-patterns/successful-import-as-working-release.md) · [Solutions-only thinking](anti-patterns/solutions-only-thinking.md) |
| Section landings | [Foundations](foundations.md) · [Delivery pipeline](delivery-pipeline.md) · [Operations and reference](operations-and-reference.md) · [Choose a route](choose-a-route.md) |
| Implementation setup | [Standard implementation setup by approach](implementation-setup.md) |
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

- **New to ALM:** start with [principles](principles.md), then [environments and solutions](environments-and-solutions.md). Those pages establish the vocabulary and design choices every later page builds on.
- **Choosing or reviewing a route:** start with [approaches](approaches.md), use the [approaches compared](approach-comparison.md) matrix or the [decision guide](choosing-an-approach.md), then read the matching shared baseline in [Standard implementation setup](implementation-setup.md).
- **Already have a working process:** use the assessment guidance in [principles](principles.md) to find the weakest control point before changing tools, then check the anti-patterns and the lifecycle chapter that owns that gap.
- **Need a definition or a quick steer:** [Quick answers](quick-answers.md) covers the short definitions and first screen in a couple of minutes.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse is an MIT-licensed shared automation framework for Azure DevOps and GitHub Actions, configured from your application repository. Its EXPORT, BUILD, DEPLOY, IMPORT and COMPARE operations map to the lifecycle in Figure 1, with configuration data, assets, hooks, Solution Checker and optional deployment validation extending the package without changing the core flow.

    It's one option, not a prerequisite for the practices in this book. Teams can adopt it for one application while other applications use comparison-context options such as Power Platform Pipelines or manual releases, or their own workflows. For what it automates and what remains your team's job, see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [FAQ](https://alm4dataverse.github.io/stable/faqs/); configuration detail lives in the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline), which covers service connections, variable groups, environments, artefacts and approvals. Choose Azure DevOps when your organisation already uses Azure Repos, Azure Pipelines, service connections and Key Vault. The [source-control chapter](source-control.md) covers repository layout; build the smallest loop first, then add approval-protected production once that loop is repeatable.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline), which covers environments, secrets, OIDC, permissions, pinned actions, artefacts and deployment protection. Choose GitHub when your organisation already uses GitHub for source control, reviews and Actions. The [source-control chapter](source-control.md) covers repository layout; build the smallest loop first, then add a production environment with reviewers once that loop is repeatable.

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

### Source control, platform pipelines and automation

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
