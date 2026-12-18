---
description: "Power Platform ALM foundations for Enterprise ALM for Power Platform: principles, environments, solutions, source control, routes and adjacent technologies."
---

# Power Platform ALM foundations

If you're working out how application lifecycle management (ALM) for Power Platform and
Dynamics 365 should hang together, this is the place to start. The pages here give you the
ideas, vocabulary and trade-offs that the rest of the book builds on. You don't need to read
them all in order, but the more of them you understand, the easier the delivery decisions
get later.

## Start with the orientation pages

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md) - what the book
  covers, how it's organised and the map to every page.
- [Quick answers](quick-answers.md) - short answers to the questions readers usually ask
  first, including what ALM means and which approach to start with.
- [Glossary](glossary.md) - plain-English definitions for the terms used throughout the
  book, including the ones that mean different things to makers, admins and pipeline
  engineers.

## Principles and ownership

Good delivery doesn't come from a tool. It comes from a handful of controls applied
consistently, with someone accountable for each one.

- [Principles and assessment](principles.md) covers the control points behind trustworthy
  delivery, how ALM4Dataverse implements them, how custom provider routes compare on
  capability and extension, and how to assess an existing process.
- [Core principles and anti-patterns](core-principles.md) sets out the eleven principles,
  who should own each control and the common shortcuts that break them.
- [Anti-patterns overview](anti-patterns.md) gives each common anti-pattern its own page,
  explaining why it happens, what it costs and how to fix it.

## Environments, solutions and branching

Before you can automate anything, you need to know where work happens, how customisations
are split into solutions and how branches turn into releases.

- [Environments, solutions and branching](environments-and-solutions.md) is the hub for
  this topic, including the implementation guidance with ALM4Dataverse and the capability
  and extension comparison.
- [Environment roles and topology](environment-topology.md) covers development, test and
  production roles, tenant and region boundaries, managed environments and recovery.
- [Branching strategies and environments](branching-strategies.md) covers one branch per
  environment, the four common branch models and how changes merge with or without source
  control.
- [Designing solutions and branching](solutions-and-branching.md) covers managed and
  unmanaged solutions, publisher ownership, dependencies, update and upgrade decisions and
  how branching and promotion models fit together.

## Source control and repositories

Source control records what you intended to build. It doesn't, on its own, turn that into
a controlled release.

- [Source control and repositories](source-control.md) is the hub, explaining how to
  implement source control with ALM4Dataverse and comparing custom provider routes on
  capability and extension.
- [Repository structure](repository-structure.md) explains what belongs in Git, unpacked
  solutions versus packed artefacts, and repository layouts.
- [Branches, reviews and repository hygiene](branches-and-reviews.md) covers branching,
  pull-request review, secrets hygiene, provider choice and a repository decision checklist.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
  compares each provider's free and paid runner, approval and storage limits and how they
  affect ALM4Dataverse setup.

## Approaches and choosing one

Fit depends on your team, constraints, provider investment and appetite for operating
pipelines. ALM4Dataverse is the primary enterprise route this book uses and recommends,
because it supplies a shared implementation of the delivery discipline on Azure DevOps or
GitHub Actions. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide
strong provider primitives but require you to build and own the ALM layer to match; the book
covers them for their capability and what you'd have to extend. Power Platform Pipelines and
manual export and import do not fit enterprise delivery; the
[approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm)
page explains the boundaries.

- [Approaches](approaches.md) is the hub, with the summary comparison, ALM4Dataverse as the
  primary route and custom provider alternatives.
- [Approaches compared](approach-comparison.md) looks at ALM4Dataverse, native capability
  and extension work for the custom routes, and the other options in detail.
- [Choosing an approach](choosing-an-approach.md) covers platform boundaries, hybrid
  patterns, a decision path and exit or migration options.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) explains why
  copied or bespoke pipelines in many repositories become many large codebases to maintain
  and how ALM4Dataverse keeps each application repository thin and pinned to one shared
  implementation.

## Adjacent technologies and building blocks

Dataverse solutions rarely carry everything an application depends on. These guides cover
the technologies and tools that sit alongside solutions in an enterprise release:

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
  catalogues the Microsoft and community tools that serve as building blocks, including
  provider tasks, actions, CLIs, Fabric CLI, fabric-cicd, Bicep and PnP PowerShell.

## What to settle before moving on

You don't need every answer before reading the delivery chapters, but a few decisions make
them much easier to apply. Decide which environments exist and who can change production.
Agree where source lives, how solutions are split and whether a build can be promoted to
more than one target. Write down what happens after a failed deployment and how you'll
recover. If a current process feels painful, use the [anti-patterns overview](anti-patterns.md)
to find the weakest control before redesigning everything.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. For this page, ALM4Dataverse is the primary implementation this book uses for the practices in this section, based on repository-driven delivery with Azure DevOps or GitHub Actions. Its `alm-config.psd1` configuration and generated callers assume separate development, BUILD validation and ordered deployment environments, source-controlled solutions in `solutions/`, managed packages downstream by default, and one immutable numbered build promoted unchanged through targets. Guided setup discovers connection references and environment variables, writes non-sensitive target values to provider variables and sensitive values to provider secrets, generates EXPORT, BUILD, DEPLOY, IMPORT, COMPARE and cleanup callers and pins the shared implementation by `repository` and `ref`. Review that configuration, the callers and provider permissions before relying on them.

ALM4Dataverse doesn't choose your topology, design your solution boundaries, set branch policies, test the application, run recoveries or enforce ownership; those remain team decisions, and managed target environments and a second provider setup aren't required for target deployment. It records build identities, tags, deployment pointers and reports, can run Solution Checker and optional deployment validation, and offers read-only Environment Analysis comparison as a **PREVIEW** feature that may be incomplete or incorrect. Your team owns identities, secrets, tests, backups, hooks, retention and shared-version upgrades; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [tools and building blocks](tools-and-building-blocks.md) for the tasks, actions, CLIs and community tools it composes.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for the foundations in this section, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates, environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts, retention and deployment history. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse you would build and maintain branch-to-environment mapping, generated caller pipelines and configuration validation; numbered build-once packaging, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connections, environment values, process owners and identities; ordered configuration data, Fabric, Azure infrastructure, SharePoint and hook steps; drift comparison and evidence reporting; and a setup and upgrade process for shared templates, callers and pinned tools. You also own a named owner and maintenance plan for pipeline code, provider configuration, identities and retention.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped variables and secrets, OpenID Connect federation, artefacts, Releases and run history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain reusable workflow and action design, branch and environment mapping and configuration validation; immutable build numbering, dependency ordering, manifests and dependency locks; deployment-settings rendering and target connection, environment value, process owner and identity handling; ordered Fabric, infrastructure, SharePoint, data and hook steps; evidence retention, drift comparison and plan-aware approval gates; and a setup and upgrade process for your workflows and pinned actions. Confirm your GitHub plan supports environment reviewers before relying on them, and keep a named owner for workflows, secrets, application users, retention and evidence.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's definition and scope of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control and automation in one place.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged lifecycles.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - unpacked solution source in Git.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - `pac` command groups for scripted export, build and deployment.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider building blocks for the implementation guidance.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team owns.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider plan, runner, approval and storage differences.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) and [tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - non-solution technologies and the Microsoft and community tools that complete the foundations.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
- [Quick answers](quick-answers.md)
