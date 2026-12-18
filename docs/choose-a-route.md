---
description: "Choose your starting route through Enterprise ALM for Power Platform based on whether you are new to ALM, choosing a route or preparing for release."
---

# Choose your Power Platform ALM route

There isn't a single correct reading order for a book about application lifecycle
management (ALM). Most people arrive with a specific decision in front of them:
understanding ALM, choosing an approach, implementing enterprise delivery with
ALM4Dataverse or assessing a custom provider alternative, or preparing something for
production. Pick the route below that matches your situation, then follow the links as far
as you need. You can always come back for the detail when a real decision needs it.

## New to Power Platform ALM

Start with the ideas and vocabulary before diving into pipeline mechanics:

1. [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md) explains the lifecycle and maps every page.
2. [Quick answers](quick-answers.md) gives straight answers on what ALM is, which
   approach to start with and what the book doesn't cover.
3. [Principles and assessment](principles.md) introduces the control points behind
   trustworthy delivery and how to assess an existing process.
4. [Core principles and anti-patterns](core-principles.md) expands those principles and
   links to the common anti-patterns each on their own page.
5. [Environments, solutions and branching](environments-and-solutions.md) covers the
   environment topology and solution boundaries you'll need for everything else.
6. [Branching strategies and environments](branching-strategies.md) pairs branches with
   development environments and explains how changes merge.
7. Keep the [glossary](glossary.md) open when a term is ambiguous.

## Choosing an approach

ALM4Dataverse is the primary enterprise route this book uses and recommends because it
supplies a shared implementation of the delivery discipline; a custom Azure DevOps pipeline
or custom GitHub Actions workflow is a valid alternative when you need a control it doesn't
provide and can own the ALM layer. Fit still depends on your team, constraints and appetite
for running delivery infrastructure:

- [Approaches](approaches.md) is the hub, with a summary of the main options, ALM4Dataverse
  as the primary route and custom provider alternatives.
- [Approaches compared](approach-comparison.md) goes through the landscape, native
  capability and extension work for the custom routes, strengths and limitations by
  approach.
- [Choosing an approach](choosing-an-approach.md) covers platform requirements, hybrid or
  coexistence patterns, a decision checklist and exit or migration paths.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) explains
  why copied or bespoke pipelines become many codebases to maintain across repositories
  and how shared implementations keep application repositories thin.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
  compares the providers' free and paid runner, approval and storage limits for
  ALM4Dataverse setup.
- [Anti-patterns overview](anti-patterns.md) helps you spot the shortcuts that make any
  approach fail in practice.

## Implementing enterprise delivery with ALM4Dataverse

If you're implementing enterprise delivery with ALM4Dataverse, or assessing a custom
Azure DevOps pipeline or GitHub Actions workflow as an alternative, this route takes you
from design through to operations. Each chapter's **Implementation with ALM4Dataverse**
section gives the concrete configuration, operations and limits for ALM4Dataverse, followed
by a **Capability and extension comparison** for the custom provider routes:

1. [Builds, packages and release artefacts](build-and-artifacts.md) explains build-once,
   artefact identity, validation and retention, with ALM4Dataverse implementation guidance
   and the capability and extension comparison.
2. [Build process](build-process.md) gives the build sequence and how the routes implement it.
3. [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package
   dependencies, pinned versus unpinned versions and supply-chain risk.
4. [Deployment settings, connections and identities](deployment-settings.md) covers target
   settings and authentication design.
5. [Approvals, promotion and recovery](approvals-recovery.md) covers gates, asynchronous
   imports and recovery choices.
6. [Data, assets and hooks](data-assets-hooks.md) and the
   [artefact guidance](data-assets-hooks.md#manage-each-artefact-deliberately) cover
   everything a solution doesn't carry.
7. [Adjacent technologies](adjacent-technologies.md) covers Microsoft Fabric and Power BI
   workspaces, Azure infrastructure and SharePoint templates, and
   [tools and building blocks](tools-and-building-blocks.md) catalogues the Microsoft and
   community tools the implementation composes.
8. [Security, governance and operations](security-governance.md) covers permissions,
   supply-chain integrity and the operating model.
9. Each chapter ends with **References and implementation resources**, listing the
   official tasks, actions, CLI commands and provider controls.

## Adjacent technologies and building blocks

These guides cover release content beyond Dataverse solution components and the tools that
deploy it:

- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) is the hub for
  Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates
  managed alongside Dataverse solutions.
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) covers
  workspace-scoped semantic models, reports, notebooks, lakehouses and data pipelines, and
  ALM4Dataverse support for `fab deploy` and `fabric-cicd`.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) covers Bicep and
  Terraform modules, remote state, target parameters and ordering relative to solution
  imports.
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) covers
  PnP provisioning templates, site URLs, permissions and verification.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
  catalogues the Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and
  PnP PowerShell, that serve as building blocks across the book.

## Preparing for production

Before a release goes live, make sure the controls around it match the risk:

- [Testing and validation](testing-validation.md) and
  [testing and validation strategy](testing-strategy.md) cover test portfolios, test data,
  checks, gates and what ALM can and can't prove.
- [Approvals, promotion and recovery](approvals-recovery.md),
  [approvals and promotion](approvals-and-promotion.md) and [recovery](recovery.md) cover
  promoting one build, approval gates, deployment evidence and how to recover honestly.
- [Security, governance and operations](security-governance.md),
  [securing the release supply chain](release-supply-chain.md) and
  [governance and operations](governance-and-operations.md) cover permissions, supply-chain
  integrity, identity and operating model.
- [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md)
  covers the provenance and evidence you'll want to keep.

## Improving an existing process

If something already works but feels painful, don't start by replacing the tool. Trace one
recent change from request to production and look for the weakest control. The
[principles assessment](principles.md#assessing-an-existing-process) gives you a maturity
scale, the [anti-patterns overview](anti-patterns.md) helps diagnose common causes and
[choosing an approach](choosing-an-approach.md) helps decide whether to improve, replace
or combine approaches.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. For this page, whichever reading route brought you here, ALM4Dataverse is the primary enterprise implementation this book uses and recommends. Run `setup-azdo.ps1` or `setup-github.ps1` (or manual setup), select branches and ordered environments, discover connection references and environment variables, then review the generated `alm-config.psd1`, caller pipelines or workflows, shared `repository` and `ref` pin and provider permissions before committing. The shared implementation supplies numbered build-once packages, dependency-ordered deployment, target settings, connections and identities, configuration data, assets, hooks, Fabric and Power BI workspaces, Bicep and Terraform modules, SharePoint PnP templates, Solution Checker and optional deployment validation, **PREVIEW** Environment Analysis comparison and evidence; your team supplies configuration, solutions, optional assets and hooks, target values and reviews.

Use the `alm4d` CLI to edit and validate configuration, manage per-environment values and operate plans and approvals. Check that your provider plan supports the approvals model you need: setup can create an approvers team or use GitHub environment reviewers where the plan supports it, with manual gate tags recording stage order as a fallback where it doesn't. Managed environments aren't required for target deployment. Each application repository stays thin and pins its callers to the shared implementation, so platform owners can upgrade one shared repository deliberately while application teams own their configuration, solutions, values and hooks; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page explains what ALM4Dataverse automates and what your team still owns, including identities, secrets, branch policies, tests, backups, hooks, retention and shared-version upgrades; [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) covers the wizard prompts and [tools and building blocks](tools-and-building-blocks.md) lists the tools it composes.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for a starting route, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps supplies Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI cover export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse as a starting route you would build and maintain branch-to-environment mapping, generated callers and configuration validation; numbered build-once packaging, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connections, environment values, process owners and identities; ordered data, Fabric, Azure infrastructure, SharePoint and hook steps; drift comparison and evidence reporting; and a setup and upgrade process for shared templates, callers and pinned tools. You also own provider plan limits, tenant boundaries and the maintenance of every script, connection and credential.

### Custom GitHub Actions workflow

GitHub Actions supplies workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflow and action design, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates; and a setup and upgrade process for your workflows and pinned actions. Reviewers and protection rules depend on your GitHub plan, and the team owns each workflow, script, secret and credential.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) — the platform definition of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — a practical overview of environments, solutions and automation.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery.
- [Power Platform Well-Architected](https://learn.microsoft.com/en-us/power-platform/well-architected/) — wider design guidance that supports delivery choices.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) and [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) — non-solution technologies deployed alongside Dataverse solutions.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, used across the book.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Standard ALM4Dataverse implementation setup](implementation-setup.md)
- [Operations and reference](operations-and-reference.md)
- [Quick answers](quick-answers.md)
- [Power Platform ALM approaches](approaches.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
