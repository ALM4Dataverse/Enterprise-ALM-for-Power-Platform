---
description: "Short answers to common Power Platform ALM questions: what ALM is, why ALM4Dataverse is the primary enterprise route, and what this book covers."
---

# Power Platform ALM quick answers

Here are the short answers to the questions readers ask first. They're deliberately brief: each one points to the page with the detail, the comparison and the official requirements. For the full picture of the book, start at the [overview](overview.md). For choosing between options, the [approaches hub](approaches.md) leads to the detailed [comparison](approach-comparison.md) and the [decision guide](choosing-an-approach.md).

## What is ALM?

Application lifecycle management (ALM) is how an organisation plans, builds, tests, releases, operates and changes an application in a controlled way. In Power Platform terms, that means deciding how development, test and production environments are separated, how customisations are packaged into Dataverse solutions, how those solutions and their supporting files are kept in source control, how deployable packages are produced, and how promotion, approval, monitoring and recovery work. Microsoft's own [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) describes the same scope as governance, application development and maintenance across the application lifecycle.

ALM isn't the same as a deployment script. A script moves a file. ALM also answers who may approve the move, which version is running where, what changed since the last deployment, which environment-specific values were applied, and what the team will do if the change causes an incident. That's why tools alone don't give you ALM.

## Which approach should I start with?

The primary enterprise route this book uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions. It supplies a complete shared implementation of the enterprise delivery discipline: reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep and PnP content, guided setup and the `alm4d` CLI, **PREVIEW** comparison and retained evidence. It isn't right for every team: a custom Azure DevOps pipeline or custom GitHub Actions workflow is a valid alternative when you need a control ALM4Dataverse doesn't provide and can own and maintain the ALM layer yourself. Use these notes as a starting screen, then confirm the details in the [approaches comparison](approach-comparison.md) and the official requirements for each product. The [decision guide](choosing-an-approach.md) adds platform boundaries, hybrid patterns and a checklist.

> [!TIP]
> **Start with constraints.** Environment count, licensing, provider investment and the
> team that will operate the pipeline narrow the choices faster than a feature list.

Power Platform Pipelines and manual export and import do not fit enterprise ALM. Manual export and import is person-dependent, hard to make repeatable and leaves weak review, audit and evidence, without an enforced build identity, target-specific settings or approval gate. Power Platform Pipelines is an in-product, maker-led, single-solution tool aimed at managed target environments: it works with one development environment per solution, lacks multi-solution dependency builds, arbitrary data, assets, hooks and custom build logic, gives limited deep repository review and cannot deliver across tenants. Both can still suit simple cases, such as a prototype or a managed single-solution release, but not enterprise delivery. The [approaches compared](approach-comparison.md) page sets out the concrete boundaries.

The book implements ALM4Dataverse in depth as the primary enterprise route and compares custom Azure DevOps pipelines and custom GitHub Actions workflows on native capability and what you'd extend to match. Use the table below as a first screen:

| If this describes your team | Route | Why it may fit |
| --- | --- | --- |
| You already use Azure DevOps or GitHub and need reviewable source, build-once artefacts, multiple solutions, target settings, data or hooks in one shared, configuration-driven implementation | ALM4Dataverse | Primary recommended enterprise route; the shared framework supplies setup, callers, numbered builds, dependency ordering, settings, data, assets, hooks, validation, comparison and evidence so you configure rather than build the ALM layer |
| You need a control or integration ALM4Dataverse doesn't provide and have platform engineering capacity to own the pipeline | Custom Azure DevOps pipeline or custom GitHub Actions workflow | Strong provider primitives and maximum flexibility, but you build and maintain the Power Platform ALM layer, security and edge cases yourself |
| You need strict separation of duties, long-lived release evidence or complex multi-team flows | ALM4Dataverse with provider controls, or a custom route where it fits | Provider controls are designed for these requirements; ALM4Dataverse uses Azure DevOps approvals and locks or GitHub reviewers per plan with gate tags, and setup covers common identity, approval and evidence practice |
| You have a working pipeline that your team understands | Keep it and improve one weak control point | Replacing a working process has a cost that should be justified by a concrete gap |

In short, start with ALM4Dataverse unless you need a control it doesn't provide or already have a working custom pipeline your team understands. The custom routes trade the shared implementation for maximum flexibility and more ownership; if you already have a working pipeline, improving its weakest control point usually beats replacing it. At scale, copied or bespoke pipelines in many repositories become many large codebases to maintain, with drifting controls and repeated upgrades; [Scaling ALM across repositories and projects](scaling-across-repositories.md) explains how ALM4Dataverse keeps each application repository thin and pinned to one shared implementation.

Whatever tool you pick, begin with separate development, test and production environments, a custom solution publisher, managed deployment to downstream environments, and a written recovery plan. Those choices matter more than the name of the pipeline.

## Should I use Azure DevOps or GitHub?

Both providers offer mature Git workflows, review controls, environments, runners and secrets stores, and ALM4Dataverse runs the same core automation on either. Decide on existing provider investment, licence position, tenant boundary and the practical limits of the plan you will pay for rather than a feature checklist. Azure DevOps includes environment approvals and checks without a separate premium approval plan, while its free private-project hosted tier limits each job to 60 minutes; GitHub allows 6-hour hosted jobs on every plan, but private deployment approvals and required reviewers generally need a plan that enforces them. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) sets out the differences and their impact on setup, and the [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) keep current details.

## How should branches map to environments?

Give each active branch or stream its own development environment. A branch only isolates work when its environment does too: two branches sharing one Dev environment share one unmanaged layer, so unfinished edits mix before any export. If you can't afford an environment per branch, reserve a shared environment for one stream at a time and serialise exports and imports. The [branching strategies and environments](branching-strategies.md) page compares the single-branch, develop and main, hotfix and feature-branch models and explains how changes merge with source control or degrade into manual reconciliation without it.

## What does this book not cover?

- **Implementation manuals for options that do not fit enterprise delivery.** Power Platform Pipelines, manual export and import and Dataverse Git integration are outside the book's implementation scope; [approaches compared](approach-comparison.md) explains why they fall short of enterprise requirements and where simpler cases may still use them. The implementation guidance implements ALM4Dataverse and compares custom Azure DevOps pipelines and custom GitHub Actions workflows on native capability and extension work.
- **Custom pipeline implementation recipes.** Custom Azure DevOps and GitHub Actions routes are covered for their capability and what you'd have to extend or build to match ALM4Dataverse, not as step-by-step custom pipeline tutorials.
- **Step-by-step ALM4Dataverse setup.** Use the
  [quickstart for GitHub Actions](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/) or
  [Azure DevOps](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/), and
  [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/), which cover wizard prompts, file
  changes and provider permissions.
- **Detailed configuration reference.** The
  [alm-config.psd1 reference](https://alm4dataverse.github.io/stable/config/alm-config/) and
  [pipeline reference](https://alm4dataverse.github.io/stable/config/pipelines/) document inputs, defaults and output
  formats.
- **Commercial licensing negotiation.** This book explains where licensing affects ALM
  choices, such as managed environments or GitHub plan features for private deployment
  approvals. Check
  [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) and the
  official product pages for current terms.
- **Application architecture and user experience.** Canvas app patterns, model-driven
  app design, performance tuning and security role modelling are separate topics. This
  book covers only what affects packaging, deployment and operability.
- **Finance and Operations and other non-Dataverse toolchains.** Those products have
  their own lifecycle tooling. This book may be useful background for teams running both,
  but it doesn't document their pipelines.
- **Product roadmaps and preview commitments.** Platform behaviour changes. Dates and
  requirements stated here reflect official documentation at the time of writing and
  should be checked against Microsoft Learn before a design decision depends on them.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. For this page, ALM4Dataverse is an MIT-licensed, open-source shared implementation for Azure DevOps or GitHub Actions, and it's the primary enterprise route this book uses and recommends. Guided or manual setup writes `alm-config.psd1`, discovers connection references and environment variables, places non-sensitive target values in provider variables and sensitive values in provider secrets, generates EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup callers, and pins the shared implementation by `repository` and `ref`.

Numbered build-once packages, dependency-ordered deployment, target settings, connections and identities, configuration data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules, SharePoint PnP templates, Solution Checker, optional deployment validation, **PREVIEW** Environment Analysis comparison, release evidence and the `alm4d` CLI are part of the shared implementation rather than something you build per repository. Managed target environments aren't required. Each application repository stays thin and pins to the shared repository, so platform owners can upgrade it deliberately across applications while application teams own configuration, solutions, values, assets and hooks; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.

It isn't a managed service or a prerequisite for the practices in this book: your team still owns repositories, identities, secrets, branch policies, tests, backups, hooks, retention, recovery and shared-version upgrades. The [repository overview](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-works), [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [FAQ](https://alm4dataverse.github.io/stable/faqs/) explain what it automates, what your team still owns and where other approaches may fit better, and [tools and building blocks](tools-and-building-blocks.md) catalogues the tools it composes.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The two custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide natively, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse you would build and maintain branch-to-environment mapping, generated caller pipelines and configuration validation; numbered build-once packaging, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connections, environment values, process owners and identities; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps; drift comparison and evidence reporting; and a setup and upgrade process for shared templates, callers and pinned tools. Copied across many repositories, those templates become another large codebase to maintain.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflow and action design, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates; and a setup and upgrade process for your workflows and pinned actions. A custom workflow is an engineering product your team owns.

## References and implementation resources

**Microsoft Learn: ALM scope and starting points**

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) — Microsoft's working definition of ALM and its scope across Power Platform.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, automation and licensing in one place.
- [Overview of tools and apps used for ALM](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) — Configuration Migration Tool, PowerShell, DevOps, SolutionPackager and PAC CLI.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies, updates and upgrades.
- [Use scenarios to implement healthy ALM](https://learn.microsoft.com/en-us/power-platform/alm/implement-healthy-alm) — staged adoption scenarios from new projects to team development.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.

**Provider automation and ALM4Dataverse**

- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — Azure DevOps tasks for export, pack, check and import.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's actions for build and deployment workflows.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — `pac` command groups for scripted pipelines.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what the framework automates and what your team owns.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) — guided setup for Azure DevOps and GitHub callers.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, used across the book.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) — Fabric and Power BI, Azure infrastructure and SharePoint templates managed alongside Dataverse solutions.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Choosing a Power Platform ALM approach](choosing-an-approach.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
