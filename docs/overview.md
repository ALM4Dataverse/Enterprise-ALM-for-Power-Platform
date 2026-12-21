---
description: "Start here: how Using ALM4Dataverse organises enterprise ALM for Power Platform, with reading paths, scope and a complete map of every page."
---

# Enterprise ALM for Power Platform

*Using ALM4Dataverse*

**Enterprise ALM for Power Platform** is a practical reference for delivering Power Platform, Dynamics 365 and Copilot apps on Dataverse. Application lifecycle management (ALM) is the set of practices and controls that carry an app from an idea to production, and through every change after that.

In Power Platform it covers more than solution files: environments, source control, build-once packages, deployment settings, connections, identities, data, assets, platform quirks, validation, approvals, recovery and operations.

## What is ALM?

ALM is how an organisation plans, builds, tests, releases, operates and changes an application in a controlled way. In Power Platform that means deciding how development, test and production environments are separated, how customisations are packaged as Dataverse solutions, how solutions and supporting files are kept in source control, how deployable packages are produced, and how promotion, approval, monitoring and recovery work. Microsoft's [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) describes the same scope.

ALM is not a deployment script. A script moves a file. ALM also answers who may approve the move, which version runs where, what changed, which environment-specific values were applied, and how the team will respond if the change causes an incident.

## Why "enterprise ALM"

Solution export and import is the visible part of the lifecycle. Enterprise ALM covers the whole path a change takes, and everything that makes the result trustworthy: environments and source control, build-once artefacts, target settings and identities, data, assets and hooks, platform-specific runtime behaviour, validation and recovery, security and operations.

"Enterprise" is deliberate: these concerns form one connected lifecycle. Reliable delivery comes from a few habits applied consistently — a change traceable to a reviewed commit, a package built once and promoted unchanged, environment-specific values kept with the environment, and every production change observable, approved and recoverable by a tested plan. Tools support those habits; they do not replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Work moves from a planned change into a development environment, is captured in source control, packaged by a build, and promoted through validation and approval into production. Operation does not end the cycle. Monitoring, environment comparison, incident reviews and user feedback feed the next change, and expose weaknesses in the controls around it.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Which approach should I start with?

Start with **ALM4Dataverse** on Azure DevOps or GitHub Actions unless you need a control it does not provide, or you already have a working custom pipeline your team understands. Constraints narrow the choice faster than a feature list: environment count, licensing, platform investment, and who will operate the pipeline. Use this table as a first screen, then confirm the details in [approaches compared](approach-comparison.md) and the [decision guide](choosing-an-approach.md):

| If this describes your team | Route | Why it may fit |
| --- | --- | --- |
| You already use Azure DevOps or GitHub and need reviewable source, build-once artefacts, multiple solutions, target settings, data or hooks in one shared, configuration-driven implementation | ALM4Dataverse | Primary recommended enterprise route; the shared framework supplies setup, generated workflow and pipeline files, numbered builds, dependency ordering, settings, data, assets, hooks, validation, comparison and evidence, so you configure rather than build the ALM layer |
| You need a control or integration ALM4Dataverse does not provide and have platform engineering capacity to own the pipeline | Custom Azure DevOps pipeline or custom GitHub Actions workflow | Strong platform primitives and maximum flexibility, but you build and maintain the Power Platform ALM layer, security and edge cases yourself |
| You need strict separation of duties, long-lived release evidence or complex multi-team flows | ALM4Dataverse with platform controls, or a custom route where it fits | Platform controls are designed for these requirements; ALM4Dataverse uses Azure DevOps approvals and locks or GitHub reviewers per plan with gate tags, and setup covers common identity, approval and evidence practice |
| You have a working pipeline that your team understands | Keep it and improve one weak control point | Replacing a working process has a cost that should be justified by a concrete gap |

Power Platform Pipelines and manual export and import do not fit enterprise ALM. Manual delivery depends on a person, cannot be made reliably repeatable, and leaves weak review, audit and evidence.

Power Platform Pipelines is an in-product, maker-led tool that deploys one solution at a time into managed targets: one development environment per solution, no multi-solution dependency builds, no arbitrary data, assets or hooks, no custom build logic, limited repository review, and no cross-tenant delivery.

Both can suit simple cases — a prototype, or a managed single-solution release — but they are not enterprise routes. [Approaches compared](approach-comparison.md) explains the boundaries.

Custom Azure DevOps pipelines and custom GitHub Actions workflows are a valid alternative when you need a control ALM4Dataverse lacks and can own the ALM layer yourself. They give you strong platform primitives. In exchange, packaging, ordering, target binding, evidence and the edge cases become your code to maintain. [Approaches compared](approach-comparison.md) sets out what that costs.

Whatever you choose, begin with separate development, test and production environments, a custom solution publisher, managed deployment downstream and a written recovery plan. Those choices matter more than the name of the pipeline.

At scale, copied pipelines in many repositories become many codebases to maintain, with drifting controls and repeated upgrades. [Scaling ALM across repositories](scaling-across-repositories.md) explains how ALM4Dataverse keeps each application repository thin.

Azure DevOps and GitHub both offer mature Git workflows, review controls, environments, runners and secret stores, and ALM4Dataverse runs the same core automation on either. Choose on existing investment, licence position, tenant boundary and the limits of the plan you will pay for.

Azure DevOps includes environment approvals without a separate premium plan, but free hosted jobs are capped at 60 minutes. GitHub allows six-hour hosted jobs on every plan, but enforced private-repository reviewers generally need a paid plan. [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) sets out the differences; current limits are in the [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

## How the guide is organised

The guide has seven sections plus this start-here page: the pro-code shift, foundations, the delivery lifecycle, component and platform playbooks, adjacent technologies, operations and security, and reference.

[The pro-code shift](pro-code-shift.md) is a plain-language group of briefing pages for teams and their leads moving from low-code to pro-code work with AI agents. It focuses on the decisions, risks and habits, links to the technical chapters where the standard software engineering concepts and ALM4Dataverse approaches are explained in detail, and concludes each page with short **Configuring in ALM4Dataverse** and **Implementing this in your own Azure DevOps or GitHub pipelines** sections. Those sections name relevant ALM4Dataverse capabilities and describe how to solve the same challenge in custom pipelines.

Technical chapters teach the concept first: why it matters, how to decide, and what fails. A short **Configuring in ALM4Dataverse** section then describes what ALM4Dataverse does during EXPORT, BUILD and DEPLOY, the guided-setup path and options to set in `alm-config.psd1`, naming relevant ALM4Dataverse capabilities where they apply, with links to ALM4Dataverse documentation for detail.

A second short section shows how to build the same control in your own Azure DevOps or GitHub pipelines, including where the platform makes full automation unrealistic.

Setup instructions live in ALM4Dataverse documentation, not here. Section landings explain intent and reading order; briefing pages explain the team challenge and link out for technical detail; reference pages are lookup material.

The guide does not reproduce Power Platform Pipelines as an implementation manual, a manual-release runbook or a Dataverse Git integration tutorial. [Approaches compared](approach-comparison.md) explains why those routes do not fit enterprise delivery, and where simple cases may still use them.

## Reading paths

Most people arrive with a specific decision in front of them. Pick the route that matches your situation and follow the links as far as you need. Every page can be read on its own, and pages cross-reference each other.

- **Planning a move to pro-code with AI agents:** start with [The pro-code shift](pro-code-shift.md), then follow the pages on [why it is different](pro-code/why-pro-code-with-ai-agents.md), [the source of truth](pro-code/source-of-truth.md), [teams without a pro-code background](pro-code/skills-and-support.md), [review and quality](pro-code/review-and-quality.md), [identity and trust](pro-code/identity-and-trust.md), [security with AI agents](pro-code/security-with-ai-agents.md) and the [team operating model](pro-code/release-and-team-model.md). Use [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md) for the technical detail.
- **New to Power Platform ALM:** start with [principles and assessment](principles.md), then [environment roles and topology](environment-topology.md) and [solutions and branching](solutions-and-branching.md). Those pages establish the vocabulary and design choices later pages build on. Keep the [glossary](glossary.md) open when a term is ambiguous.
- **Choosing an approach:** start with [approaches compared](approach-comparison.md) and the [decision guide](choosing-an-approach.md), then read [scaling ALM across repositories](scaling-across-repositories.md) before copying a pipeline into every repository. Read [choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) before setting up either platform.
- **Implementing with ALM4Dataverse:** work through the [delivery lifecycle](delivery-pipeline.md) from [build process](build-process.md) through [settings and secrets](settings-and-secrets.md), [data, assets and hooks](data-assets-hooks.md), [testing and validation](testing-validation.md) and [approvals and promotion](approvals-and-promotion.md). For compiled code, add [unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md). When composing loops, conditions and custom steps for Build or deployment hooks, use [Composing delivery actions: YAML, PAC CLI and PowerShell](composing-delivery-actions.md). Use [components and platforms](components-and-platforms.md) when your solution includes a particular component or platform surface.
- **Preparing for production:** read [testing and validation](testing-validation.md), [approvals and promotion](approvals-and-promotion.md), [recovery](recovery.md), [release supply chain security](release-supply-chain.md) and [governance and operations](governance-and-operations.md).
- **Improving an existing process:** do not start by replacing the tool. Trace one recent change from request to production and look for the weakest control. The [principles assessment](assessing-an-existing-process.md#assessing-an-existing-process) gives you a maturity scale, [anti-patterns](anti-patterns.md) help diagnose common causes, and [choosing an approach](choosing-an-approach.md) helps decide whether to improve, replace or combine approaches.
- **Need a definition or a tool suggestion:** use the [glossary](glossary.md), the [tools and building blocks catalogue](tools-and-building-blocks.md) or [reference](reference.md).

## Scope and audience

This guide covers ALM for applications built on Power Platform: Power Apps, Power Automate, Power Pages, Microsoft Copilot Studio, Copilot Managed Runtime apps and Dynamics 365 customer engagement apps on Dataverse. Legacy Dataverse for Teams environments are out of scope; treat them as migration candidates.

Some platform surfaces have their own runtime behaviour and deployment rules. The [components and platforms](components-and-platforms.md) section has a playbook for each surface, from solutions and custom connectors to apps, flows, agents and Copilot Managed Runtime; read the relevant playbook alongside the lifecycle chapters.

It is written for several readers who share responsibility for that path.

| Reader | Typical concerns | Useful starting point |
| --- | --- | --- |
| Makers and citizen developers | Moving work out of a personal environment without losing control of changes | [Principles](principles.md), then [Environment roles and topology](environment-topology.md) |
| Teams moving into pro-code with AI agents | Source of truth, limited pro-code experience, review capacity, tool access and team ownership | [The pro-code shift](pro-code-shift.md), then [Teams without a pro-code background](pro-code/skills-and-support.md) |
| Professional developers | Source layout, build automation, code components, tests and release pipelines | [Repository structure](repository-structure.md), [Build process](build-process.md), [Testing and validation](testing-validation.md) |
| Environment and platform administrators | Tenant topology, security groups, capacity, managed environments, identities and audit | [Environment roles and topology](environment-topology.md), [Governance and operations](governance-and-operations.md) |
| Release managers and technical leads | Approval gates, release windows, hotfixes, evidence and recovery plans | [Approvals and promotion](approvals-and-promotion.md), [Recovery](recovery.md) |
| Architects and ALM leads | Choosing an approach, setting standards and assessing an existing process | [Approaches compared](approach-comparison.md), [Principles](principles.md) |

The guide assumes basic familiarity with Dataverse solutions, but it explains each term the first time it matters. If a term is unfamiliar, the [glossary](glossary.md) collects the definitions used here and points you to the relevant chapters.

It does not cover application design, licensing negotiation, detailed tenant administration unrelated to ALM, or the Finance and Operations application lifecycle toolchain, which uses different tooling.

It also does not reproduce the step-by-step setup instructions for ALM4Dataverse; those live in the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/), the [GitHub Actions quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/), the [Azure DevOps quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/) and the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

Custom pipeline recipes are outside its scope; the custom route is covered as an alternative with real costs, not as a tutorial. Dates and requirements reflect official documentation at the time of writing and should be checked against Microsoft Learn before a design decision depends on them.

## The shared ALM4Dataverse implementation

ALM4Dataverse is an MIT-licensed, open-source automation framework for Azure DevOps and GitHub Actions, configured from your application repository. Guided or manual setup writes `alm-config.psd1`, generates the workflow and pipeline files, and pins the shared automation repository by `repository` and `ref`.

Its EXPORT, BUILD, DEPLOY, IMPORT and COMPARE operations map to the lifecycle in Figure 1. EXPORT captures reviewable source. BUILD creates one immutable numbered package with solutions, assets, data, scripts, dependency lock and `build-version.json`, with optional Solution Checker and deployment validation.

DEPLOY promotes that exact build in dependency order, applying target settings, connections, environment values, process ownership and identity. IMPORT seeds or synchronises a development environment from source and stays off production paths.

Data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules and SharePoint PnP templates travel through the same package. **PREVIEW** Environment Analysis adds a read-only comparison before deployment that can be incomplete or incorrect. Opt-in **PREVIEW** deployment assurance adds preflight and verification evidence around DEPLOY.

Each application repository stays thin: configuration, unpacked solutions, optional assets, data and hooks, and small generated workflow and pipeline files pinned to the shared repository. Platform owners upgrade one shared implementation deliberately; application teams own their repositories, values and hooks. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.

ALM4Dataverse is not a managed service, and it is not a prerequisite for the practices in this guide. Where a team needs a control it does not provide, or already has an investment worth keeping, a custom pipeline route remains valid.

[Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [FAQ](https://alm4dataverse.github.io/stable/faqs/) set out what it automates and what remains your team's job. Configuration detail is in the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), and [tools and building blocks](tools-and-building-blocks.md) lists the underlying tasks, actions and CLIs.

## Map of the guide

The map below names every destination page. Each section landing explains the intent and links every page in its section.

| Section | Pages |
| --- | --- |
| Start here | [Enterprise ALM for Power Platform overview](overview.md) |
| The pro-code shift | [The pro-code shift](pro-code-shift.md) · [Why pro-code with AI agents is different](pro-code/why-pro-code-with-ai-agents.md) · [Who is the source of truth?](pro-code/source-of-truth.md) · [Teams without a pro-code background](pro-code/skills-and-support.md) · [Review and quality at agent speed](pro-code/review-and-quality.md) · [Identity, access and trust boundaries for AI tooling](pro-code/identity-and-trust.md) · [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) · [Release discipline and the team operating model](pro-code/release-and-team-model.md) |
| Foundations | [Foundations](foundations.md) · [Principles and assessment](principles.md) · [Assessing an existing process](assessing-an-existing-process.md) · [Environment roles and topology](environment-topology.md) · [Solutions and branching](solutions-and-branching.md) · [Branching and promotion models](branching-and-promotion-models.md) · [Repository structure](repository-structure.md) · [Branches and reviews](branches-and-reviews.md) · [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) · [Approaches compared](approach-comparison.md) · [Choosing an approach](choosing-an-approach.md) · [Scaling across repositories](scaling-across-repositories.md) |
| Delivery lifecycle | [Delivery pipeline](delivery-pipeline.md) · [Composing delivery actions: YAML, PAC CLI and PowerShell](composing-delivery-actions.md) · [Build process](build-process.md) · [Artefact management](artifact-management.md) · [Dependencies and pinning](dependencies-and-pinning.md) · [Settings and secrets](settings-and-secrets.md) · [Connections and connection references](connections-and-connection-references.md) · [Deployment identities](deployment-identities.md) · [Security roles and assignments](artifacts/security-roles-assignments.md) · [Data, assets and hooks](data-assets-hooks.md) · [Data migration and reconciliation](data-migration-and-reconciliation.md) · [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md) · [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) · [Testing and validation](testing-validation.md) · [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) · [Test data, validation environments and quality gates](test-data-and-quality-gates.md) · [Approvals and promotion](approvals-and-promotion.md) · [Release cadence and feature flags](release-cadence-and-feature-flags.md) · [Feature flags in Power Platform ALM](feature-flags.md) · [Recovery](recovery.md) |
| Components and platforms | [Components and platforms](components-and-platforms.md) · [Solutions and packages](artifacts/solutions-and-packages.md) · [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md) · [Custom connectors](artifacts/custom-connectors.md) · [Plug-ins, controls and identities](artifacts/plugins-controls-identities.md) · [Web resources and front-end assets](artifacts/web-resources-frontend.md) · [Power Apps Code Apps](artifacts/code-apps.md) · [Power Pages sites](artifacts/power-pages-sites.md) · [Desktop flows and RPA](artifacts/desktop-flows-rpa.md) · [Power Apps canvas apps](power-apps-canvas.md) · [Power Automate cloud flows](power-automate-cloud-flows.md) · [Power Platform dataflows](power-platform-dataflows.md) · [Copilot Studio agents](copilot-studio-agents.md) · [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) · [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md) · [Copilot Managed Runtime apps](copilot-managed-runtime.md) |
| Adjacent technologies | [Adjacent technologies](adjacent-technologies.md) · [Fabric and Power BI](adjacent/fabric-and-power-bi.md) · [Azure infrastructure](adjacent/azure-infrastructure.md) · [SharePoint templates](adjacent/sharepoint-templates.md) |
| Operations and security | [Operations, security and governance](operations.md) · [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md) · [Release supply chain security](release-supply-chain.md) · [Governance and operations](governance-and-operations.md) |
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
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — platform tasks and actions for export, build, deployment and checker analysis.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [PAC CLI solution command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scripted export, import, pack, unpack and checker commands.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status and context for older accelerators.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — Azure DevOps controls for pipelines, branches and approvals.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — GitHub security, protection rules, reviewers and wait timers.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community building blocks for enterprise delivery.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md), [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md), [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates in ALM](adjacent/sharepoint-templates.md) — non-solution technologies managed together with Power Platform systems.

## Related reading

- [The pro-code shift](pro-code-shift.md)
- [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md)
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
