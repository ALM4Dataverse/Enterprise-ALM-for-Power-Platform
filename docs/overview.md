---
description: "Enterprise ALM for Power Platform: Using ALM4Dataverse — a practical ALM reference for Power Platform, Dynamics 365 and Copilot apps on Dataverse."
---

# Enterprise ALM for Power Platform

*Using ALM4Dataverse*

> [!NOTE]
> **PREVIEW:** This book is an early public preview. Content, comparisons and examples are still being reviewed and may change.

**Enterprise ALM for Power Platform: Using ALM4Dataverse** is a practical enterprise ALM reference for Power Platform, Dynamics 365 and Copilot apps on Dataverse. Application lifecycle management (ALM) is the set of practices, decisions and controls that carry a business application from an idea to production and through every change after that. In Power Platform, that path is broader than solution files: it runs from environments and source control to build-once packages, deployment settings, connections and identities, data and assets, platform-specific runtime quirks, validation, approvals, recovery, security and operations.

Enterprise ALM has a clear direction here: Power Platform Pipelines and manual export and import do not fit it. Manual delivery is person-dependent, cannot be made reliably repeatable and leaves weak review, audit and evidence, with no enforced build identity, target-specific settings or approval gate. Power Platform Pipelines is an in-product, maker-led, single-solution tool for managed targets, limited to one development environment per solution, without multi-solution dependency builds, arbitrary data, assets or hooks, custom build logic, deep repository review or cross-tenant delivery. Both can still suit simple cases, such as a prototype or a managed single-solution release, but they are not enterprise routes. The primary enterprise route this book uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions: a complete shared implementation of reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep modules, PnP templates, guided setup and the `alm4d` CLI, **PREVIEW** comparison and release evidence. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but require you to build and own the ALM layer to match; they remain alternatives, covered for their capability and what you would have to extend. [Power Platform ALM approaches compared](approach-comparison.md) explains the boundaries and the capability and extension comparison in detail.

## Why "enterprise ALM"

Solution export and import is only the visible part of the lifecycle. Enterprise ALM covers the whole path a change takes and everything that makes the result trustworthy:

- **Environments and source control** — environment topology, separation of duties, branching models, repository layout and reviews that record intent.
- **Build-once artefacts** — one reviewed commit produces one immutable, numbered package that's promoted unchanged.
- **Deployment settings, connections and identities** — environment-specific values, connection references, environment variables, least-privilege deployment identities and secrets that stay with the target.
- **Data, assets and hooks** - configuration and reference data, custom connectors, Microsoft Fabric and Power BI workspaces, Azure infrastructure, SharePoint templates, scripts and custom automation that travel with a release.
- **Platform-specific runtime quirks** — the behaviours of canvas apps, cloud flows, Copilot Studio agents, Copilot Managed Runtime apps, desktop flows, code apps and Dataverse for Teams that change how a safe deployment works.
- **Validation, approvals and recovery** — automated checks, disposable validation environments, reviewer gates, honest separation of duties, tested backups and rollback or hotfix plans.
- **Security, supply chain and operations** — pinned tools and actions, least-privilege tokens, protected branches, supply-chain review, monitoring, environment comparison and incident learning that feeds the next change.

The title's "enterprise" is deliberate: these concerns form one connected lifecycle, not a set of separate manuals. That said, the central idea is simple. Reliable delivery comes from a small number of habits applied consistently. A change should be traceable to a reviewed source commit. A package should be built once and promoted unchanged. Environment-specific values should live with the environment, not inside the package. Every production change should be observable, approved by the right people, and recoverable by a plan you've tested. Tools support those habits; they don't replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Figure 1 shows the lifecycle this book uses throughout. Work moves from a planned change into a development environment, is captured in source control, packaged by a build, and promoted through validation and approval into production. Operation doesn't end the cycle. Monitoring, environment comparison, incident reviews and user feedback feed the next change and expose weaknesses in the controls around it.

## How the book is organised

Every topic starts with a general explanation and a comparison of the realistic routes, so you can make the decision before choosing a tool. The implementation detail then appears in **Implementation with ALM4Dataverse** sections, followed by **Capability and extension comparison** sections. ALM4Dataverse is the implementation this book uses and recommends; the custom routes are compared there only on native capability and what you would have to extend to match.

| Approach | What it is | Role in this book | Comparison baseline |
| --- | --- | --- | --- |
| **ALM4Dataverse** | A shared automation framework layered on Azure DevOps or GitHub Actions and driven by application repository configuration | Primary recommended enterprise route; implemented in every chapter | [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) |
| **Custom Azure DevOps pipeline** | Azure Pipelines YAML assembled from PAC CLI, Power Platform Build Tools or both | Alternative; compared on native capability and extension work | [Custom Azure DevOps comparison](implementation-setup.md#custom-azure-devops-pipeline-baseline) |
| **Custom GitHub Actions workflow** | GitHub Actions workflows assembled from PAC CLI, Microsoft's Power Platform Actions or both | Alternative; compared on native capability and extension work | [Custom GitHub Actions comparison](implementation-setup.md#custom-github-actions-workflow-baseline) |

Each **Implementation with ALM4Dataverse** section links to the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) and adds only what's specific to that topic: configuration keys, operations, commands, hooks, ordering rules and limits. The following **Capability and extension comparison** explains what Azure DevOps and GitHub Actions provide natively for that topic, which provider tasks, actions and CLI commands are useful, and what you would have to build or maintain to match. The baseline covers identity, environment, build, approval, pinning and evidence practices once, so chapters don't repeat them.

The book also has an [Adjacent technologies](adjacent-technologies.md) section for technologies that aren't Dataverse solution components but are commonly used in real-world Power Platform systems — Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates — and a [Tools and building blocks](tools-and-building-blocks.md) catalogue of the Microsoft and community tools that can serve as building blocks for ALM4Dataverse and the custom alternatives. Provider choice is a separate decision from approach choice: [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares each provider's free and paid runner, approval and storage limits.

## Other delivery options

This book doesn't try to be a full Power Platform Pipelines implementation manual, a manual-release runbook or a Dataverse Git integration tutorial. [Power Platform ALM approaches compared](approach-comparison.md) explains why Power Platform Pipelines and manual delivery do not fit enterprise requirements, where simple managed single-solution or prototype cases may still use them, and how Dataverse Git integration fits as source context.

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

This book assumes basic familiarity with Dataverse solutions, but it explains each term the first time it matters. If a term is unfamiliar, the [Enterprise ALM for Power Platform glossary](glossary.md) collects the definitions used here and points you to the relevant chapters. If you just want a short definition of ALM and a quick steer on where to start, [Quick answers](quick-answers.md) covers both in a couple of minutes.

This book doesn't cover application design, licensing negotiation, detailed tenant administration unrelated to ALM, or the Finance and Operations application lifecycle toolchain, which uses different tooling. It doesn't reproduce the step-by-step setup and configuration instructions for ALM4Dataverse either. Those live in the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/), the provider quickstarts and the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

## The approaches compared

Power Platform teams can choose from several ways to move solutions between environments. This book implements ALM4Dataverse as its primary enterprise route in depth on Azure DevOps or GitHub Actions, and compares custom Azure DevOps pipelines and custom GitHub Actions workflows for their capability and extension work. Those custom routes are assembled around the Power Platform CLI (PAC CLI), Power Platform Build Tools and Microsoft's Power Platform Actions; they provide strong provider primitives but leave you to build and own the ALM layer. The comparison in [approaches compared](approach-comparison.md) sets out the enterprise boundaries and why Power Platform Pipelines and manual export and import do not fit; the table below summarises the primary route, the custom alternatives and the other accelerators still worth evaluating.

The comparison baseline used throughout the book is:

| Approach | What it is | Role in this book | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- | --- |
| ALM4Dataverse | A shared automation framework layered on Azure DevOps or GitHub Actions | Primary recommended enterprise route | The team wants configuration-driven export, dependency-ordered deployment, settings, data, hooks and adjacent technologies without building the ALM layer in every repository | Operating repositories, identities, provider permissions, branch policies, tests, backups, retention, custom hooks and shared-version upgrades remain the team's responsibility |
| Custom Azure DevOps or GitHub pipelines | Azure DevOps pipelines or GitHub Actions workflows assembled from PAC CLI, Build Tools or Microsoft's Power Platform Actions | Alternative; compared on native capability and extension work | The team needs a control or integration ALM4Dataverse doesn't provide and has platform engineering capacity to own the ALM layer | The team builds and maintains packaging, ordering, target settings, data and asset sequencing, drift comparison, evidence, security and edge cases |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | Comparison context | A maintained framework closely matches an existing provider, process and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

The [approaches hub](approaches.md) examines these options in detail, with a full [comparison of the approaches](approach-comparison.md) and a [decision guide](choosing-an-approach.md). ALM4Dataverse is the starting point for most enterprise teams; a custom route fits when you need a control it doesn't provide and can sustain the engineering ownership. The right choice still depends on team size, release frequency, regulatory expectations, existing provider investment, licensing, the number of solutions that must move together and the appetite for operating CI/CD infrastructure. [Scaling ALM across repositories and projects](scaling-across-repositories.md) explains why this matters beyond one application: a bespoke pipeline in each repository becomes many large codebases to maintain, with drifting controls, repeated tooling upgrades and duplicated scarce expertise, while ALM4Dataverse keeps each application repository thin and pins it to one shared implementation that can be upgraded deliberately. If you'd rather skip the feature matrix and start from constraints, the [Quick answers](quick-answers.md) table is a sensible first screen.

## How the book thinks about the lifecycle

The book treats delivery as a feedback loop rather than a single successful deployment. A change is planned against business risk, built once from reviewed source, validated and approved, then observed in operation. What happens after release becomes evidence for the next round of controls and improvements.

![Lifecycle loop from planning change and risk through reviewed source, building once, release and deployment, operations, and learning from evidence](assets/diagrams/lifecycle-habits.svg)

*Figure 2. Delivery is a feedback loop: reviewed source, built-once packages, operations and evidence shape the next set of controls.*

This is why the book links deployment design to testing, approvals, recovery and governance instead of treating them as separate projects. Each later page describes one part of the loop, gives implementation guidance with ALM4Dataverse and compares custom provider routes on capability and extension.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Map of the book

The book is organised into the groups below. Every page can be read on its own, but the pages reference one another, so you can start with the decision in front of you and follow the detail when you need it. This map names every destination page.

| Group | Pages |
| --- | --- |
| Start here | [Enterprise ALM for Power Platform overview](overview.md) · [Quick answers](quick-answers.md) · [Glossary](glossary.md) |
| Foundations | [Power Platform ALM principles and best practices](principles.md) · [Core principles](core-principles.md) |
| Anti-patterns | [Anti-patterns overview](anti-patterns.md) · [Editing production directly](anti-patterns/editing-production-directly.md) · [Desktop zip releases](anti-patterns/desktop-zip-releases.md) · [Rebuilding for every environment](anti-patterns/rebuilding-for-every-environment.md) · [Target values and secrets in Git](anti-patterns/target-values-and-secrets-in-git.md) · [Giant or uncontrolled solutions](anti-patterns/giant-or-uncontrolled-solutions.md) · [Unmanaged customisations downstream](anti-patterns/unmanaged-customizations-downstream.md) · [Broad, long-lived credentials](anti-patterns/broad-long-lived-credentials.md) · [Approval after deployment](anti-patterns/approval-after-deployment.md) · [Successful import as a working release](anti-patterns/successful-import-as-working-release.md) · [Solutions-only thinking](anti-patterns/solutions-only-thinking.md) |
| Section landings | [Foundations](foundations.md) · [Delivery pipeline](delivery-pipeline.md) · [Adjacent technologies](adjacent-technologies.md) · [Operations and reference](operations-and-reference.md) · [Choose a route](choose-a-route.md) |
| Tools and building blocks | [Tools and building blocks catalogue](tools-and-building-blocks.md) |
| Implementation setup | [Standard ALM4Dataverse implementation setup](implementation-setup.md) |
| Environments and solutions | [Power Platform environments, solutions and branching models](environments-and-solutions.md) · [Environment topology](environment-topology.md) · [Branching strategies and environments](branching-strategies.md) · [Solutions and branching](solutions-and-branching.md) |
| Source control | [Power Platform source control and repository structure](source-control.md) · [Repository structure](repository-structure.md) · [Branches and reviews](branches-and-reviews.md) · [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) |
| Approaches | [Power Platform ALM approaches](approaches.md) · [Approaches compared](approach-comparison.md) · [Choosing an approach](choosing-an-approach.md) · [Scaling ALM across repositories and projects](scaling-across-repositories.md) |
| Builds and deployment settings | [Power Platform builds, packages and release artefacts](build-and-artifacts.md) · [Build process](build-process.md) · [Artefact management](artifact-management.md) · [Dependencies and pinning](dependencies-and-pinning.md) · [Dataverse deployment settings, connections and identities](deployment-settings.md) · [Connections and connection references](connections-and-connection-references.md) · [Settings and secrets](settings-and-secrets.md) · [Deployment identities](deployment-identities.md) |
| Data, assets and hooks | [Dataverse configuration data, assets and hooks in ALM](data-assets-hooks.md) · [Data movement principles](data-movement-principles.md) · [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md) · [Data and asset approaches](data-assets-approaches.md) |
| Artefact guides | [Solutions and packages in ALM](artifacts/solutions-and-packages.md) · [Custom connectors and API integrations](artifacts/custom-connectors.md) · [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md) · [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md) · [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md) · [Power Apps Code Apps in ALM](artifacts/code-apps.md) · [Power Pages sites in ALM](artifacts/power-pages-sites.md) · [Configuration and reference data in ALM](artifacts/configuration-reference-data.md) · [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md) · [Security roles, teams and assignments in ALM](artifacts/security-roles-assignments.md) · [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md) · [Release artefacts, manifests and evidence in ALM](artifacts/release-artifacts-evidence.md) |
| Adjacent technologies | [Adjacent technologies in enterprise ALM](adjacent-technologies.md) · [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) · [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) · [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) |
| Platform guides | [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md) · [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md) · [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md) · [Power Apps canvas apps in ALM](power-apps-canvas.md) · [Power Automate cloud flows in ALM](power-automate-cloud-flows.md) · [Dataverse for Teams environments in ALM](dataverse-for-teams.md) |
| Testing and validation | [Power Platform ALM testing and validation](testing-validation.md) · [Testing strategy](testing-strategy.md) |
| Approvals and recovery | [Power Platform deployment approvals, promotion and recovery](approvals-recovery.md) · [Approvals and promotion](approvals-and-promotion.md) · [Recovery](recovery.md) · [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md) |
| Security, governance and operations | [Power Platform ALM security, governance and operations](security-governance.md) · [Release supply chain](release-supply-chain.md) · [Governance and operations](governance-and-operations.md) |

The pages also link to the existing ALM4Dataverse guides for configuration, setup and day-to-day operations rather than repeating their reference detail.

## Choose your starting point

Most readers arrive with a specific decision. The diagram below routes the most common questions to the section that addresses them first. The linked map above names every destination page.

![Reading map from the first decision to principles, environments and solutions, approaches, source control, builds, testing, approvals, security and the implementation guidance](assets/diagrams/reading-map.svg)

*Figure 3. The reading map routes your first decision to the section that answers it, then points to the detail when you need it.*

- **New to ALM:** start with [principles](principles.md), then [environments and solutions](environments-and-solutions.md). Those pages establish the vocabulary and design choices every later page builds on.
- **Choosing or reviewing a route:** start with [approaches](approaches.md), use the [approaches compared](approach-comparison.md) matrix or the [decision guide](choosing-an-approach.md), then read the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) in [Standard ALM4Dataverse implementation setup](implementation-setup.md).
- **Scaling to many applications:** read [Scaling ALM across repositories and projects](scaling-across-repositories.md) before copying a pipeline into every repository.
- **Choosing a Git provider:** read [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) to compare runner, approval and storage limits before setting up either provider.
- **Already have a working process:** use the assessment guidance in [principles](principles.md) to find the weakest control point before changing tools, then check the anti-patterns and the lifecycle chapter that owns that gap.
- **Need a definition or a quick steer:** [Quick answers](quick-answers.md) covers the short definitions and first screen in a couple of minutes.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. ALM4Dataverse is an MIT-licensed, open-source, shared automation framework for Azure DevOps and GitHub Actions, configured from your application repository. Guided or manual setup writes `alm-config.psd1`, generates the provider callers and pins the shared automation repository by `repository` and `ref`.

Its EXPORT, BUILD, DEPLOY, IMPORT and COMPARE operations map to the lifecycle in Figure 1. EXPORT captures reviewable source in the branch; BUILD creates one immutable numbered package with managed and unmanaged solutions, assets, data, scripts, dependency lock and `build-version.json`, with optional Solution Checker and deployment validation; DEPLOY promotes that exact build in dependency order with target settings, connections, environment values, process ownership and identity; IMPORT seeds or synchronises a development environment from source and stays off production paths. Configuration data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules and SharePoint PnP templates travel through the same package and ordered path, and **PREVIEW** Environment Analysis adds a read-only comparison before deployment that can be incomplete or incorrect.

Each application repository stays thin: configuration, unpacked solutions, optional assets, data and hooks, and small generated callers pinned to the shared repository. One shared implementation can therefore be reviewed and upgraded deliberately across many applications, with platform and shared owners maintaining the framework and application teams owning their repositories, values and hooks; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that ownership split.

ALM4Dataverse isn't a managed service or a prerequisite for the practices in this book. Teams can adopt it for one application while other applications keep their own workflows; where a team needs a control ALM4Dataverse doesn't provide or already has an investment worth keeping, a custom provider route remains valid. What it automates and what remains your team's job are set out in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [FAQ](https://alm4dataverse.github.io/stable/faqs/); configuration detail lives in the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), and [tools and building blocks](tools-and-building-blocks.md) lists the underlying tasks, actions and CLIs.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The two custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for this topic, and what you would have to extend or build to match ALM4Dataverse. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps gives you Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations.

What you don't get is the Power Platform ALM layer. To match ALM4Dataverse in one repository you'd have to build and maintain branch-to-environment mapping, generated caller pipelines and configuration validation; numbered build-once packaging, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety; drift comparison and retained evidence; and a setup path that keeps shared templates, callers and pinned tools in step. Across many repositories, each copy becomes another codebase to upgrade and secure unless you invest in a centrally versioned template, which you also own and maintain.

### Custom GitHub Actions workflow

GitHub Actions gives you workflows, reusable workflows, composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations.

To match ALM4Dataverse you'd have to build and own the ALM layer yourself: reusable workflow and action design, branch and environment mapping, immutable build numbering and dependency ordering, deployment-settings rendering and connection and environment value handling, ordered Fabric, infrastructure, SharePoint, data and hook steps, evidence retention, a drift comparison equivalent to Environment Analysis, plan-aware approval gates and a setup and upgrade process for your own workflows and pinned actions. Copied into many repositories, those workflows become many large definitions that drift in controls and evidence and repeat every tooling upgrade and security fix.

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

### Source control and automation

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — syncing solutions and objects with Azure DevOps or GitHub from Power Apps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — the Azure DevOps task set for export, build, deployment and checker analysis.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's GitHub Actions for solution export, build and deployment.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installation and command groups for `pac` automation.
- [PAC CLI solution command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, import, pack, unpack and checker commands.
- [Power Platform Build Tools repository](https://github.com/microsoft/powerplatform-build-tools) — source for the Azure DevOps tasks.
- [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — source for Microsoft's GitHub Actions.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status and context for teams evaluating older accelerators.

### Provider controls and supply-chain security

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — permissions, protected resources and pipeline security practices.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — reviewer requirements, build validation and merge controls in Azure Repos.
- [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — approval and check configuration for Azure Pipelines environments.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) — script injection, least-privilege tokens, pinning and runner security.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - environment protection rules, reviewers and wait timers.

### Tools and adjacent technologies

- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools that can serve as building blocks for enterprise delivery.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) - why Fabric, Power BI, Azure infrastructure and SharePoint templates are managed together with Power Platform systems.
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) - workspace-scoped Fabric and Power BI deployment alongside Dataverse solutions.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates in ALM](adjacent/sharepoint-templates.md) - adjacent artefact guides.

## Related reading

- [Quick answers](quick-answers.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Choosing a Power Platform ALM approach](choosing-an-approach.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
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
