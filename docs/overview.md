---
description: "A preview fieldbook for Power Platform and Dynamics 365 application lifecycle management: principles, approaches, delivery, testing and recovery."
---

# Power Platform ALM Fieldbook (Preview)

> [!NOTE]
> **PREVIEW:** This fieldbook is an early public preview. Content, comparisons and examples are still being reviewed and may change.

Application lifecycle management (ALM) is the set of practices, decisions and controls
that carry a business application from an idea to production and through every change
after that. In Microsoft Power Platform and Dynamics 365, ALM touches more than code. It
involves environments that hold data and configuration, Dataverse solutions that package
components, source control that records intent, build processes that create deployable
artifacts, and deployment processes that change live business systems.

The central idea of this fieldbook is that reliable delivery comes from a small number of
habits applied consistently. A change should be traceable to a reviewed source commit. A
package should be built once and promoted unchanged. Environment-specific values should
live with the environment, not inside the package. Every production change should be
observable, approved by the right people and recoverable by a plan that has been tested.
Tools support those habits; they do not replace them.

![ALM lifecycle loop showing plan, develop, build, deploy, operate and learn, with feedback feeding the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. The ALM lifecycle is a loop: each release produces evidence that shapes the next change.*

Figure 1 shows the lifecycle this guide uses throughout. Work moves from a planned change
into a development environment, is captured in source control, packaged by a build, and
promoted through validation and approval into production. Operation does not end the
cycle. Monitoring, environment comparison, incident reviews and user feedback feed the
next change and expose weaknesses in the controls around it.

## Scope and audience

This guide covers ALM for applications built on Power Platform, including Power Apps,
Power Automate, Power Pages, Microsoft Copilot Studio and Dynamics 365 customer
engagement apps that run on Dataverse. It focuses on the path from a maker's change to a
running production application: source control, solution design, environments, builds,
deployment settings, data and assets, validation, approvals, recovery and governance.

It is written for several readers who share responsibility for that path.

| Reader | Typical concerns | Useful starting point |
| --- | --- | --- |
| Makers and citizen developers | Moving work out of a personal environment without losing control of changes | [Principles](principles.md), then [Environments and solutions](environments-and-solutions.md) |
| Professional developers | Source layout, build automation, code components, tests and release pipelines | [Source control](source-control.md), [Build and artifacts](build-and-artifacts.md), [Testing and validation](testing-validation.md) |
| Environment and platform administrators | Tenant topology, security groups, capacity, managed environments, identities and audit | [Environments and solutions](environments-and-solutions.md), [Security and governance](security-governance.md) |
| Release managers and technical leads | Approval gates, release windows, hotfixes, evidence and recovery plans | [Approvals and recovery](approvals-recovery.md), [Testing and validation](testing-validation.md) |
| Architects and ALM leads | Choosing an approach, setting standards and assessing an existing process | [Approaches compared](approaches.md), [Principles](principles.md) |

The guide assumes basic familiarity with Dataverse solutions, but it explains each term
the first time it matters. If a term is unfamiliar, the
[glossary](https://alm4dataverse.github.io/stable/concepts/glossary/) collects the definitions used across the ALM4Dataverse
documentation.

This guide does not cover application design, licensing negotiation, detailed tenant
administration unrelated to ALM, or the Finance and Operations application lifecycle
toolchain, which uses different tooling. It also does not reproduce the step-by-step
setup instructions for ALM4Dataverse. Those live in the
[automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/) and the provider quickstarts.

## A crowded landscape of approaches

Power Platform teams can choose from several ways to move solutions between
environments. Some teams export and import solution files by hand. Some use the source
control integration built into Power Apps. Some use Power Platform Pipelines, the
in-product deployment feature. Others build their own Azure DevOps pipelines or GitHub
workflows around the Power Platform CLI (PAC CLI), Power Platform Build Tools or GitHub
Actions. ALM4Dataverse is an open-source implementation of the last pattern.

Each page explains these common approaches at comparable depth and covers their fit,
cost and limits. A section headed **How ALM4Dataverse approaches this** appears once on
each page to describe that implementation's particular choices separately from the
comparison.

The approaches compared across the guide are:

| Approach | What it is | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- |
| Manual export and import | A maker exports a solution and someone imports it into the next environment | Releases are rare, the team is small, and documented manual checks are enough | Error-prone repetition, weak evidence and few controls on what reaches production |
| Dataverse Git integration | Built-in syncing of solutions and solution objects between a developer environment and Azure DevOps or GitHub | Makers want familiar source control without leaving Power Apps, and have simple branch flows | Deployment, validation and approvals still need pipelines or another process |
| Power Platform Pipelines | In-product deployment pipelines configured by admins and run by makers | Makers should deploy with a few clicks, targets are managed environments, and solution-only deployment fits | Single development environment per solution, one solution per deployment, managed target and licensing requirements |
| Custom provider pipelines | Azure DevOps pipelines or GitHub workflows assembled from PAC CLI, Build Tools or GitHub Actions | The team needs control over build steps, review, approvals, multiple solutions, data, identities or cross-tenant flows | The team owns and maintains the pipeline logic, security and edge cases |
| ALM4Dataverse | A shared automation framework layered on Azure DevOps or GitHub Actions | The team wants configuration-driven export, dependency-ordered deployment, settings, data and hooks without writing every step | Operating repositories, identities, provider permissions, retention and custom hooks remains the team's responsibility |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | A maintained framework closely matches an existing provider, process and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

The [approaches comparison](approaches.md) examines these options in detail. The short
version is that the right choice depends on team size, release frequency, regulatory
expectations, existing provider investment, licensing, the number of solutions that
must move together, and the appetite for operating CI/CD infrastructure.

## How the guide thinks about the lifecycle

The guide treats delivery as a feedback loop rather than a single successful deployment.
A change is planned against business risk, built once from reviewed source, validated and
approved, then observed in operation. What happens after release becomes evidence for the
next round of controls and improvements.

![Lifecycle loop from planning change and risk through reviewed source, building once, release and deployment, operations, and learning from evidence](assets/diagrams/lifecycle-habits.svg)

This is why the guide links deployment design to testing, approvals, recovery and
governance instead of treating them as separate projects. Each later page describes one
part of the loop and shows how the common approaches behave there.

> [!TIP]
> **Use the lifecycle as a checklist.** For any change, ask where it was reviewed, which
> build was validated, who approved it, what settings were applied, and what evidence
> proves the result.

## Map of the guide

The guide is organized into seven sections. Each page can be read on its own, but the pages
reference one another so you can start with the decision in front of you and follow the
detail when you need it.

| Section | Page | What it answers |
| --- | --- | --- |
| Foundations | [Power Platform ALM Fieldbook (Preview)](overview.md) | Where to start, what the guide covers, and how its pages fit together |
| Foundations | [Power Platform ALM principles and best practices](principles.md) | Which control points, ownership and habits make a release trustworthy |
| Foundations | [Power Platform environments, solutions, and branching models](environments-and-solutions.md) | How to lay out environments, split or combine solutions, and map branches to promotion |
| Source control and approaches | [Power Platform source control and repository structure](source-control.md) | What belongs in Git, how repositories are organized, and how maker collaboration works |
| Source control and approaches | [Power Platform ALM approaches compared](approaches.md) | Which approach fits which constraints, and how to combine them |
| Build and deployment settings | [Power Platform builds, packages, and release artifacts](build-and-artifacts.md) | How to build once, version, store and promote immutable artifacts |
| Build and deployment settings | [Dataverse deployment settings, connections, and identities](deployment-settings.md) | How to keep environment-specific configuration and identities outside the package |
| Data, assets and testing | [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) | How to deliver configuration data, code assets and custom steps safely |
| Artifact guides | [Solutions and packages in ALM](artifacts/solutions-and-packages.md) | How to manage managed packages, dependencies, updates and upgrades |
| Artifact guides | [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md) | How to build, sign, map and deploy compiled components and identities |
| Artifact guides | [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md) | How to build and map front-end bundles and keep runtime values outside them |
| Artifact guides | [Power Apps Code Apps in ALM](artifacts/code-apps.md) | How to build, publish and package Code Apps consistently |
| Artifact guides | [Power Pages sites in ALM](artifacts/power-pages-sites.md) | How to release classic sites and code sites with profiles and verification |
| Artifact guides | [Azure infrastructure in ALM](artifacts/azure-infrastructure.md) | How to validate, deploy and recover Bicep or Terraform resources |
| Artifact guides | [SharePoint templates and site artifacts in ALM](artifacts/sharepoint-templates.md) | How to capture, apply and verify PnP templates with least privilege |
| Artifact guides | [Configuration and reference data in ALM](artifacts/configuration-reference-data.md) | How to select, match, order and safely remove configuration records |
| Artifact guides | [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md) | How to keep target values, connections and secrets outside artifacts |
| Artifact guides | [Security roles, teams and assignments in ALM](artifacts/security-roles-assignments.md) | How to ship definitions and apply environment-specific assignments |
| Artifact guides | [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md) | How to package, order and test hooks safely across lifecycle stages |
| Artifact guides | [Release artifacts, manifests and evidence in ALM](artifacts/release-artifacts-evidence.md) | How to retain immutable provenance, deployment evidence and recovery plans |
| Data, assets and testing | [Power Platform ALM testing and validation](testing-validation.md) | Which checks belong in pull requests, builds and release gates |
| Approvals, recovery and security | [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md) | How to gate promotion, handle failure and recover honestly |
| Approvals, recovery and security | [Power Platform ALM security, governance, and operations](security-governance.md) | How to protect the pipeline supply chain and operate ALM at scale |
| Custom pipeline reference | [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md) | Which official references and building blocks to use for each stage of a do-it-yourself pipeline |

The pages also link to the existing ALM4Dataverse guides for configuration, setup and
day-to-day operations rather than repeating their reference detail.

## Choose your starting point

Most readers arrive with a specific decision. The diagram below routes the most common
questions to the section that addresses them first. The linked table above names every
destination page.

![Reading map from the first decision to principles, environments and solutions, approaches, source control, builds, testing, approvals, security and the custom pipeline reference](assets/diagrams/reading-map.svg)

If you are new to the topic, start with [principles](principles.md) and then
[environments and solutions](environments-and-solutions.md). Those two pages establish
the vocabulary and design choices that every later page builds on. If you already have a
working process, start with [approaches](approaches.md) and use the assessment guidance
in [principles](principles.md) to find the weakest control point before changing tools.

## Quick answers

### What is ALM?

ALM is how an organization plans, builds, tests, releases, operates and changes an
application in a controlled way. In Power Platform terms, that means deciding how
development, test and production environments are separated, how customizations are
packaged into Dataverse solutions, how those solutions and their supporting files are
kept in source control, how deployable packages are produced, and how promotion,
approval, monitoring and recovery work. Microsoft's own
[ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm)
describes the same scope as governance, application development and maintenance across
the application lifecycle.

ALM is not the same as a deployment script. A script moves a file. ALM also answers who
may approve the move, which version is running where, what changed since the last
deployment, which environment-specific values were applied, and what the team will do if
the change causes an incident.

### Which approach should I start with?

There is no universal default. Use these rules as a starting screen, then confirm the
details in the [approaches comparison](approaches.md) and the official requirements for
each product.

> [!TIP]
> **Start with constraints.** Environment count, licensing, provider investment and the
> team that will operate the pipeline narrow the choices faster than a feature list.

| If this describes your team | A sensible first option | Why it may fit |
| --- | --- | --- |
| Makers should deploy simple single-solution apps without learning Git or YAML, and targets can be managed environments | Power Platform Pipelines | Deployment stays inside Power Apps with preconfigured settings, validation and optional delegated approvals |
| You need a maker-friendly source-control step first, with deployments handled by pipelines or the platform | Dataverse Git integration plus Power Platform Pipelines or provider pipelines | Makers sync solutions to a supported Git provider without building a custom export process |
| You already use Azure DevOps or GitHub and need reviewable source, build-once artifacts, multiple solutions, target settings and data or hooks | Custom provider pipelines or ALM4Dataverse | Both are built on the same provider tools; choose based on how much you want to own and maintain |
| You have a working pipeline that your team understands | Keep it and improve one weak control point | Replacing a working process has a cost that should be justified by a concrete gap |
| You need strict separation of duties, long-lived release evidence or complex multi-team flows | Custom pipelines with provider approvals, protected branches and environment controls | Provider controls are designed for these requirements, whether you assemble them yourself or use a framework |
| Releases are rare and a small team can agree on a manual checklist | Manual export and import may be an honest starting point, but plan to move to an automated path | Manual steps are easy to begin and hard to make repeatable or auditable |

Whatever the tool, begin with separate development, test and production environments, a
custom solution publisher, managed deployment to downstream environments, and a written
recovery plan.

### What does this guide not cover?

- **Step-by-step ALM4Dataverse setup.** Use the
  [quickstart for GitHub Actions](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/) or
  [Azure DevOps](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/), and
  [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/), which cover wizard prompts, file
  changes and provider permissions.
- **Detailed configuration reference.** The
  [alm-config.psd1 reference](https://alm4dataverse.github.io/stable/config/alm-config/) and
  [pipeline reference](https://alm4dataverse.github.io/stable/config/pipelines/) document inputs, defaults and output
  formats.
- **Commercial licensing negotiation.** The guide explains where licensing affects ALM
  choices, such as managed environments for Power Platform Pipelines or GitHub plan
  features for private deployment approvals. Check
  [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) and the
  official product pages for current terms.
- **Application architecture and user experience.** Canvas app patterns, model-driven
  app design, performance tuning and security role modelling are separate topics. This
  guide covers only what affects packaging, deployment and operability.
- **Finance and Operations and other non-Dataverse toolchains.** Those products have
  their own lifecycle tooling. This guide may be useful background for teams running both,
  but it does not document their pipelines.
- **Product roadmaps and preview commitments.** Platform behavior changes. Dates and
  requirements stated here reflect official documentation at the time of writing and
  should be checked against Microsoft Learn before a design decision depends on them.

## How ALM4Dataverse approaches this

ALM4Dataverse is an MIT-licensed implementation of a repository-based ALM flow for
Dataverse applications on Azure DevOps or GitHub Actions. It organizes delivery around
four operations that map to the lifecycle in Figure 1: EXPORT captures development
changes into a branch, BUILD creates a numbered immutable package, DEPLOY promotes that
package using target-specific settings, and IMPORT rebuilds or synchronizes a development
environment from source. Hooks, configuration data, assets, Solution Checker analysis
and optional deployment validation extend the package without changing the core flow.

It is one option, not a prerequisite for the practices in this guide. Teams can adopt it
for one application while other applications use Power Platform Pipelines, simple manual
releases or their own workflows. For the detailed view of what it automates and what
remains the team's job, see the
[repository overview](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-works),
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), and the
[FAQ](https://alm4dataverse.github.io/stable/faqs/). Configuration detail lives in the
[ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), and the comparison with Power
Platform Pipelines and hand-written pipelines is covered in the
[FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines).

## References and custom-pipeline building blocks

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

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Glossary](https://alm4dataverse.github.io/stable/concepts/glossary/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
