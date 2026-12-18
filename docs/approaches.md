---
description: "An overview of Power Platform ALM approaches: ALM4Dataverse as the primary enterprise route, custom provider alternatives, and where to compare them."
---

# Power Platform ALM approaches

Enterprise ALM for Microsoft Power Platform has a clear line. The primary enterprise route this book uses and recommends is **ALM4Dataverse** on Azure DevOps or GitHub Actions: a complete shared implementation of reviewable source, build-once numbered packages, dependency-ordered deployment, target settings, connections and identities, data, assets and hooks, validation, Fabric and Power BI workspaces, Bicep and PnP content, setup and CLI, **PREVIEW** comparison and evidence. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but require you to build and own the ALM layer to match; they remain alternatives, covered for their capability and what you would have to extend. Power Platform Pipelines and manual export and import do not fit enterprise requirements: manual delivery is person-dependent, hard to make repeatable and leaves weak review, audit and evidence without an enforced build identity, target-specific settings or approval gate; Power Platform Pipelines is an in-product, maker-led, single-solution tool with managed targets, one development environment per solution and no multi-solution dependency builds, arbitrary data, assets, hooks, custom build logic, deep repository review or cross-tenant delivery. The [approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) page explains the boundaries in detail.

This book implements ALM4Dataverse in depth and compares custom Azure DevOps pipelines and custom GitHub Actions workflows on native capability and extension work. It compares other options only as context for choosing and scoping a route. Choosing a route depends on much more than a feature list: who owns releases, how many solutions and developers you have, what has to travel alongside a solution, which environments and licences you already pay for, and how much pipeline engineering your team can sustain. That last point grows with scale: one custom pipeline in one repository can be manageable, but dozens of repositories each with a copied or bespoke pipeline become many large codebases to maintain, with drifting controls, repeated tooling upgrades and duplicated expertise, while ALM4Dataverse keeps each application repository thin and pinned to one shared implementation. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that challenge in depth. Provider choice is a separate decision: both Azure DevOps and GitHub are mature foundations and ALM4Dataverse runs the same core automation on either, while [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares their free versus paid runner, approval and storage limits.

This page is the hub for that part of the book. It gives you a quick view of the approaches and then points you to the two companion pages:

- [Power Platform ALM approaches compared](approach-comparison.md) is the detailed comparison. It covers the landscape, delivery capabilities, operating characteristics, native capability and extension work for the custom routes, and the fit, strengths and limitations of each approach.
- [Choosing a Power Platform ALM approach](choosing-an-approach.md) covers the decisions every approach has to make, platform requirements and boundaries, hybrid and coexistence patterns, a decision path with a checklist and exit and migration paths.

Use the comparison when you're weighing options. Use the decision guide when you already know roughly what you want and need to check whether platform limits or your operating model agree. The rest of the book gives concrete implementation guidance with ALM4Dataverse and a capability and extension comparison for custom Azure DevOps pipelines and custom GitHub Actions workflows. Other options appear only as comparison context where they affect a decision.

## At a glance

The primary enterprise route implemented in depth in this book is ALM4Dataverse. Custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives compared on native capability and what you would have to extend to match; the other row is comparison context only. The [approaches compared](approach-comparison.md) page covers the full landscape and enterprise fit boundaries.

| Approach | What it is | Role in this book | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- | --- |
| ALM4Dataverse | A shared, MIT-licensed automation framework for Azure DevOps or GitHub Actions, configured from your application repository | Primary recommended enterprise route; implemented in depth | The team wants configuration-driven export, dependency-ordered deployment, target settings, data, assets, hooks, Fabric and Bicep and PnP content, validation and CLI without building the ALM layer in every repository | Operating repositories, identities, provider permissions, branch policies, tests, backups, retention, custom hooks and shared-version upgrades remain the team's responsibility |
| Custom Azure DevOps or GitHub pipelines | Azure DevOps pipelines or GitHub Actions workflows assembled from the Power Platform CLI (PAC CLI), Power Platform Build Tools or Microsoft's Power Platform Actions | Alternative; compared on native capability and extension work | The team needs a control or integration ALM4Dataverse doesn't provide and has platform engineering capacity to own the ALM layer | You build and maintain packaging, ordering, target settings, data and asset sequencing, drift comparison, evidence, security, error handling and docs |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | Comparison context | A maintained framework closely matches an existing provider, process and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

This table is deliberately shallow. It's a map, not a ranking, and it doesn't tell you whether an option will actually hold up once the details bite. Every approach mixes platform features, provider features and things your team builds. ALM4Dataverse supplies a complete shared implementation of the platform and provider layer; custom routes trade that for flexibility and ownership. The [detailed comparison](approach-comparison.md) weighs them on the same dimensions, and the [decision guide](choosing-an-approach.md) turns that into a choice you can defend.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. For this page, ALM4Dataverse is the implementation this book uses and recommends: a shared, MIT-licensed automation framework for Azure DevOps or GitHub Actions configured from your application repository. Guided setup (`setup-azdo.ps1` or `setup-github.ps1`) or manual setup writes `alm-config.psd1`, discovers connection references and environment variables in selected solutions, records non-sensitive target values in provider variables and sensitive values in provider secrets, and generates callers for EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup with the shared implementation pinned by `repository` and `ref`. Review the configuration, callers, pin and provider permissions before committing.

The generated operations cover numbered build-once packages, dependency-ordered deployment, target settings, connections and identities, configuration data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules, SharePoint PnP templates, Solution Checker and optional deployment validation. Environment Analysis (**PREVIEW**) adds a read-only comparison before deployment and may be incomplete or incorrect, and the `alm4d` CLI edits, validates and operates configuration, values, plans and approvals. Managed environments aren't required for target deployment. Each application repository stays thin and pins to the shared implementation, so platform owners can upgrade one shared repository deliberately while application teams own configuration, solutions, assets, data, hooks and values; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split, and [tools and building blocks](tools-and-building-blocks.md) catalogues the tasks, actions and CLIs ALM4Dataverse composes.

It isn't a managed service or the right fit for every team. Your team still owns identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades, and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) sets those out. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) covers route alternatives and where another option may suit a simpler case. For the full comparison view, see the [ALM4Dataverse approach in the comparison](approach-comparison.md#how-alm4dataverse-approaches-this).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The two custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling supply natively, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. What isn't built in is the Power Platform ALM layer: to match ALM4Dataverse you would build and maintain branch-to-environment mapping, generated caller pipelines and configuration validation; build-once numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety; drift comparison and evidence reporting; and a setup and upgrade process for shared templates, callers and pinned tools. Copied into many repositories, those templates become another large codebase to maintain.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflow and action design, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates; and a setup and upgrade process for your workflows and pinned actions. A custom workflow is an engineering product your team owns.

## References and implementation resources

**Microsoft Learn: ALM strategy and comparison**

- [ALM basics with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, automation, and team development concepts.
- [Overview of tools and apps used for ALM](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) — Configuration Migration Tool, PowerShell, DevOps, SolutionPackager, and PAC CLI.
- [Use scenarios to implement healthy ALM](https://learn.microsoft.com/en-us/power-platform/alm/implement-healthy-alm) — staged adoption scenarios from new projects to team development.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies, updates, and upgrades.
- [Automate deployments with Dataverse Git integration and pipelines](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/enterprise-power-platform-alm) — Microsoft reference architecture for enterprise ALM and automated deployment.
- [ALM Accelerator for Power Platform (Deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — retirement notice and historical options comparison.

**Provider approvals, environments, and pricing**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing), and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider differences, free versus paid runner, approval and storage limits, and how they affect ALM4Dataverse setup.

The companion pages carry the full reference lists for source formats, environment governance, ALM4Dataverse implementation and the custom provider comparison.

## Related reading

- [Power Platform ALM approaches compared](approach-comparison.md) — detailed capabilities, operating characteristics, fit, strengths, and limitations.
- [Choosing a Power Platform ALM approach](choosing-an-approach.md) — responsibilities, platform boundaries, hybrid patterns, decision checklist, and exit paths.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Standard ALM4Dataverse implementation setup](implementation-setup.md) — shared ALM4Dataverse setup baseline and the capability and extension comparison for custom provider routes.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — provider comparison covering runner limits, approvals, storage and plan costs.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — provider tasks, actions, CLIs and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership and assessment behind any approach.
- [Power Platform ALM anti-patterns](anti-patterns.md) — the shortcuts that undermine those controls and how to spot and fix them.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md) — build-once, artefact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — provider choice, licensing, route alternatives and ALM Accelerator status.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse automates and what your team still owns.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) — ALM4Dataverse setup and provider cost details.
