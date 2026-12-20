---
description: "Start here: how Using ALM4Dataverse organises enterprise ALM for Power Platform, with reading paths, scope and a complete map of every page."
---

# Enterprise ALM for Power Platform

*Using ALM4Dataverse*

**Enterprise ALM for Power Platform** is a practical enterprise ALM reference for Power Platform, Dynamics 365 and Copilot apps on Dataverse. Application lifecycle management (ALM) is the set of practices, decisions and controls that carry a business application from an idea to production and through every change after that. In Power Platform, that path is broader than solution files: it runs from environments and source control to build-once packages, deployment settings, connections and identities, data and assets, platform-specific runtime quirks, validation, approvals, recovery, security and operations.

Enterprise ALM has a clear direction here: Power Platform Pipelines and manual export and import do not fit it. Manual delivery is person-dependent, cannot be made reliably repeatable and leaves weak review, audit and evidence, with no enforced build identity, target-specific settings or approval gate. Power Platform Pipelines is an in-product, maker-led, single-solution tool for managed targets, limited to one development environment per solution, without multi-solution dependency builds, arbitrary data, assets or hooks, custom build logic, deep repository review or cross-tenant delivery. Both can still suit simple cases, such as a prototype or a managed single-solution release, but they are not enterprise routes. The primary enterprise route this guide uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions: a complete shared implementation of reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep modules, PnP templates, guided setup and the `alm4d` CLI, **PREVIEW** comparison and release evidence. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but require you to build and own the ALM layer to match; they remain alternatives, covered for their capability and what you would have to extend. [Power Platform ALM approaches compared](approach-comparison.md) explains the boundaries and the capability and extension comparison in detail.

## What is ALM?

Application lifecycle management is how an organisation plans, builds, tests, releases, operates and changes an application in a controlled way. In Power Platform terms, that means deciding how development, test and production environments are separated, how customisations are packaged into Dataverse solutions, how those solutions and their supporting files are kept in source control, how deployable packages are produced, and how promotion, approval, monitoring and recovery work. Microsoft's [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) describes the same scope.

ALM isn't the same as a deployment script. A script moves a file. ALM also answers who may approve the move, which version runs where, what changed, which environment-specific values were applied, and how the team will respond if the change causes an incident.

## Why "enterprise ALM"

Solution export and import is only the visible part of the lifecycle. Enterprise ALM covers the whole path a change takes and everything that makes the result trustworthy: environments and source control, build-once artefacts, target settings and identities, data, assets and hooks, platform-specific runtime quirks, validation and recovery, and security, supply chain and operations.

The title's "enterprise" is deliberate: these concerns form one connected lifecycle. Reliable delivery comes from a few habits applied consistently: a change traceable to a reviewed commit, a package built once and promoted unchanged, environment-specific values kept with the environment, and every production change observable, approved and recoverable by a tested plan. Tools support those habits; they don't replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Work moves from a planned change into a development environment, is captured in source control, packaged by a build, and promoted through validation and approval into production. Operation doesn't end the cycle. Monitoring, environment comparison, incident reviews and user feedback feed the next change and expose weaknesses in the controls around it.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Which approach should I start with?

Start with **ALM4Dataverse** on Azure DevOps or GitHub Actions unless you need a control it doesn't provide or already have a working custom pipeline your team understands. A custom Azure DevOps pipeline or custom GitHub Actions workflow is a valid alternative when you need a control ALM4Dataverse doesn't provide and can own and maintain the ALM layer yourself. Start with constraints: environment count, licensing, provider investment and the team that will operate the pipeline narrow the choices faster than a feature list. Use this table as a first screen, then confirm the details in [approaches compared](approach-comparison.md) and the [decision guide](choosing-an-approach.md):

| If this describes your team | Route | Why it may fit |
| --- | --- | --- |
| You already use Azure DevOps or GitHub and need reviewable source, build-once artefacts, multiple solutions, target settings, data or hooks in one shared, configuration-driven implementation | ALM4Dataverse | Primary recommended enterprise route; the shared framework supplies setup, callers, numbered builds, dependency ordering, settings, data, assets, hooks, validation, comparison and evidence, so you configure rather than build the ALM layer |
| You need a control or integration ALM4Dataverse doesn't provide and have platform engineering capacity to own the pipeline | Custom Azure DevOps pipeline or custom GitHub Actions workflow | Strong provider primitives and maximum flexibility, but you build and maintain the Power Platform ALM layer, security and edge cases yourself |
| You need strict separation of duties, long-lived release evidence or complex multi-team flows | ALM4Dataverse with provider controls, or a custom route where it fits | Provider controls are designed for these requirements; ALM4Dataverse uses Azure DevOps approvals and locks or GitHub reviewers per plan with gate tags, and setup covers common identity, approval and evidence practice |
| You have a working pipeline that your team understands | Keep it and improve one weak control point | Replacing a working process has a cost that should be justified by a concrete gap |

Power Platform Pipelines and manual export and import do not fit enterprise ALM; [approaches compared](approach-comparison.md) sets out the boundaries and where simple managed single-solution or prototype cases may still use them. Other accelerators are comparison context only; the ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview). Whatever tool you pick, begin with separate development, test and production environments, a custom solution publisher, managed deployment downstream and a written recovery plan. Those choices matter more than the name of the pipeline.

At scale, copied or bespoke pipelines in many repositories become many large codebases to maintain, with drifting controls and repeated upgrades. [Scaling ALM across repositories](scaling-across-repositories.md) explains how ALM4Dataverse keeps each application repository thin and pinned to one shared implementation.

Both Azure DevOps and GitHub offer mature Git workflows, review controls, environments, runners and secrets stores, and ALM4Dataverse runs the same core automation on either. Decide on existing provider investment, licence position, tenant boundary and the practical limits of the plan you will pay for rather than a feature checklist. Azure DevOps includes environment approvals and checks without a separate premium approval plan, while its free private-project hosted tier limits each job to 60 minutes; GitHub allows 6-hour hosted jobs on every plan, but private deployment approvals and required reviewers generally need a plan that enforces them. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) sets out the differences and their impact on setup, and the [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) keep current details.

## How the guide is organised

The guide has six sections and this single start-here page: decisions before tooling, the ALM4Dataverse delivery lifecycle, component and platform playbooks, adjacent technologies, operations and security, and reference material. Every topic starts with a general explanation and comparison of realistic routes, then a short **Implementation with ALM4Dataverse** approach note linked to the shared [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) and to ALM4Dataverse's own reference documentation for detail, followed by **Capability and extension comparison** for custom Azure DevOps pipelines and custom GitHub Actions workflows. The baseline covers identity, environment, build, approval, pinning and evidence practices once, so chapters don't repeat them. Section landings explain intent and reading order; reference pages are lookup material.

The guide doesn't try to be a full Power Platform Pipelines implementation manual, a manual-release runbook or a Dataverse Git integration tutorial. [Approaches compared](approach-comparison.md) explains why Power Platform Pipelines and manual delivery do not fit enterprise requirements, where simple cases may still use them, and how Dataverse Git integration fits as source context.

## Reading paths

Most people arrive with a specific decision in front of them. Pick the route that matches your situation and follow the links as far as you need. Every page can be read on its own, and pages cross-reference each other.

- **New to Power Platform ALM:** start with [principles and assessment](principles.md), then [environment roles and topology](environment-topology.md) and [solutions and branching](solutions-and-branching.md). Those pages establish the vocabulary and design choices later pages build on. Keep the [glossary](glossary.md) open when a term is ambiguous.
- **Choosing an approach:** start with [approaches compared](approach-comparison.md) and the [decision guide](choosing-an-approach.md), then read [scaling ALM across repositories](scaling-across-repositories.md) before copying a pipeline into every repository. Read [choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) before setting up either provider.
- **Implementing with ALM4Dataverse:** review the [implementation setup baseline](implementation-setup.md), then work through the [delivery lifecycle](delivery-pipeline.md) from [build process](build-process.md) through [settings and secrets](settings-and-secrets.md), [data, assets and hooks](data-assets-hooks.md), [testing and validation](testing-validation.md) and [approvals and promotion](approvals-and-promotion.md). For compiled code, add [unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md). Use [components and platforms](components-and-platforms.md) when your solution includes a particular component or platform surface.
- **Preparing for production:** read [testing and validation](testing-validation.md), [approvals and promotion](approvals-and-promotion.md), [recovery](recovery.md), [release supply chain security](release-supply-chain.md) and [governance and operations](governance-and-operations.md).
- **Improving an existing process:** don't start by replacing the tool. Trace one recent change from request to production and look for the weakest control. The [principles assessment](assessing-an-existing-process.md#assessing-an-existing-process) gives you a maturity scale, [anti-patterns](anti-patterns.md) help diagnose common causes, and [choosing an approach](choosing-an-approach.md) helps decide whether to improve, replace or combine approaches.
- **Need a definition or a tool suggestion:** use the [glossary](glossary.md), the [tools and building blocks catalogue](tools-and-building-blocks.md) or [reference](reference.md).

## Scope and audience

This guide covers ALM for applications built on Power Platform: Power Apps, Power Automate, Power Pages, Microsoft Copilot Studio, Copilot Managed Runtime apps and Dynamics 365 customer engagement apps on Dataverse. Some platform surfaces have their own runtime behaviour and deployment rules. The [components and platforms](components-and-platforms.md) section has a playbook for each surface, from solutions and custom connectors to apps, flows, agents and Copilot Managed Runtime; read the relevant playbook alongside the lifecycle chapters. Legacy Dataverse for Teams environments are out of scope; treat them as migration candidates.

It's written for several readers who share responsibility for that path.

| Reader | Typical concerns | Useful starting point |
| --- | --- | --- |
| Makers and citizen developers | Moving work out of a personal environment without losing control of changes | [Principles](principles.md), then [Environment roles and topology](environment-topology.md) |
| Professional developers | Source layout, build automation, code components, tests and release pipelines | [Repository structure](repository-structure.md), [Build process](build-process.md), [Testing and validation](testing-validation.md) |
| Environment and platform administrators | Tenant topology, security groups, capacity, managed environments, identities and audit | [Environment roles and topology](environment-topology.md), [Governance and operations](governance-and-operations.md) |
| Release managers and technical leads | Approval gates, release windows, hotfixes, evidence and recovery plans | [Approvals and promotion](approvals-and-promotion.md), [Recovery](recovery.md) |
| Architects and ALM leads | Choosing an approach, setting standards and assessing an existing process | [Approaches compared](approach-comparison.md), [Principles](principles.md) |

This guide assumes basic familiarity with Dataverse solutions, but it explains each term the first time it matters. If a term is unfamiliar, the [glossary](glossary.md) collects the definitions used here and points you to the relevant chapters.

This guide doesn't cover application design, licensing negotiation, detailed tenant administration unrelated to ALM, or the Finance and Operations application lifecycle toolchain, which uses different tooling. It doesn't reproduce the step-by-step setup instructions for ALM4Dataverse; those live in the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/), the [GitHub Actions quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/), the [Azure DevOps quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/) and the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/). Custom pipeline implementation recipes are outside its scope; the custom routes are covered for capability and extension, not as tutorials. Dates and requirements reflect official documentation at the time of writing and should be checked against Microsoft Learn before a design decision depends on them.

## The shared ALM4Dataverse implementation

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. ALM4Dataverse is an MIT-licensed, open-source, shared automation framework for Azure DevOps and GitHub Actions, configured from your application repository. Guided or manual setup writes `alm-config.psd1`, generates the provider callers and pins the shared automation repository by `repository` and `ref`.

Its EXPORT, BUILD, DEPLOY, IMPORT and COMPARE operations map to the lifecycle in Figure 1. EXPORT captures reviewable source; BUILD creates one immutable numbered package with solutions, assets, data, scripts, dependency lock and `build-version.json`, with optional Solution Checker and deployment validation; DEPLOY promotes that exact build in dependency order with target settings, connections, environment values, process ownership and identity; IMPORT seeds or synchronises a development environment from source and stays off production paths. Data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules and SharePoint PnP templates travel through the same package, and **PREVIEW** Environment Analysis adds a read-only comparison before deployment that can be incomplete or incorrect; opt-in **PREVIEW** deployment assurance adds preflight and verification evidence around DEPLOY.

Each application repository stays thin: configuration, unpacked solutions, optional assets, data and hooks, and small generated callers pinned to the shared repository. Platform owners upgrade one shared implementation deliberately while application teams own their repositories, values and hooks; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that ownership split.

ALM4Dataverse isn't a managed service or a prerequisite for the practices in this guide. Where a team needs a control it doesn't provide or already has an investment worth keeping, a custom provider route remains valid. What it automates and what remains your team's job are set out in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [FAQ](https://alm4dataverse.github.io/stable/faqs/); configuration detail lives in the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), and [tools and building blocks](tools-and-building-blocks.md) lists the underlying tasks, actions and CLIs.

## Map of the guide

The guide has six sections plus this start-here page. The map below names every destination page. Each section landing explains the intent and links every page in its section.

| Section | Pages |
| --- | --- |
| Start here | [Enterprise ALM for Power Platform overview](overview.md) |
| Foundations | [Foundations](foundations.md) · [Principles and assessment](principles.md) · [Assessing an existing process](assessing-an-existing-process.md) · [Environment roles and topology](environment-topology.md) · [Solutions and branching](solutions-and-branching.md) · [Branching and promotion models](branching-and-promotion-models.md) · [Repository structure](repository-structure.md) · [Branches and reviews](branches-and-reviews.md) · [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) · [Approaches compared](approach-comparison.md) · [Choosing an approach](choosing-an-approach.md) · [Scaling across repositories](scaling-across-repositories.md) |
| Delivery lifecycle | [Delivery pipeline](delivery-pipeline.md) · [Implementation setup](implementation-setup.md) · [Build process](build-process.md) · [Artefact management](artifact-management.md) · [Dependencies and pinning](dependencies-and-pinning.md) · [Settings and secrets](settings-and-secrets.md) · [Connections and connection references](connections-and-connection-references.md) · [Deployment identities](deployment-identities.md) · [Security roles and assignments](artifacts/security-roles-assignments.md) · [Data, assets and hooks](data-assets-hooks.md) · [Data migration and reconciliation](data-migration-and-reconciliation.md) · [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md) · [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) · [Testing and validation](testing-validation.md) · [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) · [Test data, validation environments and quality gates](test-data-and-quality-gates.md) · [Approvals and promotion](approvals-and-promotion.md) · [Release cadence and feature flags](release-cadence-and-feature-flags.md) · [Feature flags in Power Platform ALM](feature-flags.md) · [Recovery](recovery.md) |
| Components and platforms | [Components and platforms](components-and-platforms.md) · [Solutions and packages](artifacts/solutions-and-packages.md) · [Custom connectors](artifacts/custom-connectors.md) · [Plug-ins, controls and identities](artifacts/plugins-controls-identities.md) · [Web resources and front-end assets](artifacts/web-resources-frontend.md) · [Power Apps Code Apps](artifacts/code-apps.md) · [Power Pages sites](artifacts/power-pages-sites.md) · [Desktop flows and RPA](artifacts/desktop-flows-rpa.md) · [Power Apps canvas apps](power-apps-canvas.md) · [Power Automate cloud flows](power-automate-cloud-flows.md) · [Copilot Studio agents](copilot-studio-agents.md) · [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) · [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md) · [Copilot Managed Runtime apps](copilot-managed-runtime.md) |
| Adjacent technologies | [Adjacent technologies](adjacent-technologies.md) · [Fabric and Power BI](adjacent/fabric-and-power-bi.md) · [Azure infrastructure](adjacent/azure-infrastructure.md) · [SharePoint templates](adjacent/sharepoint-templates.md) |
| Operations and security | [Operations, security and governance](operations.md) · [Release supply chain security](release-supply-chain.md) · [Governance and operations](governance-and-operations.md) |
| Reference | [Reference](reference.md) · [Anti-patterns](anti-patterns.md) · [Tools and building blocks](tools-and-building-blocks.md) · [Glossary](glossary.md) |

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — Microsoft's definition, scope and building blocks for ALM.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) and [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — environment separation and tenant-scale strategy.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies and the solution lifecycle.
- [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) — adoption-level guidance for moving toward automated ALM.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — platform-managed governance capabilities and licensing context.
- [Power Platform Well-Architected: Operational excellence](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/) — design guidance connecting ALM with operational reliability.
- [Center of Excellence Starter Kit](https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit) — tenant-wide governance and ALM visibility.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — syncing solutions and objects with Azure DevOps or GitHub from Power Apps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for export, build, deployment and checker analysis.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [PAC CLI solution command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scripted export, import, pack, unpack and checker commands.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status and context for older accelerators.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — Azure DevOps controls for pipelines, branches and approvals.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — GitHub security, protection rules, reviewers and wait timers.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community building blocks for enterprise delivery.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md), [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md), [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates in ALM](adjacent/sharepoint-templates.md) — non-solution technologies managed together with Power Platform systems.

## Related reading

- [Foundations](foundations.md)
- [Principles and assessment](principles.md)
- [Environment roles and topology](environment-topology.md)
- [Solutions and branching](solutions-and-branching.md)
- [Branches and reviews](branches-and-reviews.md)
- [Approaches compared](approach-comparison.md)
- [Choosing an approach](choosing-an-approach.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Components and platforms](components-and-platforms.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Operations, security and governance](operations.md)
- [Reference](reference.md)
- [Anti-patterns](anti-patterns.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
