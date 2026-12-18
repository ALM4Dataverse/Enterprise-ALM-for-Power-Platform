---
description: "The enterprise Power Platform ALM delivery pipeline with ALM4Dataverse: reproducible builds, artefacts, settings, identities, data, assets, hooks and recovery."
---

# Power Platform ALM delivery pipeline

This is where source turns into a controlled release. In application lifecycle management
(ALM), the delivery pipeline covers the practical mechanics: building a package once,
keeping target values and identities out of it, handling the data and assets a solution
doesn't carry, checking the result and knowing how to recover if a release goes wrong. Each
topic has a hub page plus focused detail pages, so you can read the overview or jump
straight to the part you need. This book implements the pipeline with **ALM4Dataverse** as
its primary enterprise route on Azure DevOps or GitHub Actions, using the
[ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) in
[Standard ALM4Dataverse implementation setup](implementation-setup.md) as the shared
starting point; each chapter's **Implementation with ALM4Dataverse** section adds the
configuration, operations and limits for its topic, followed by a **Capability and extension
comparison** for custom Azure DevOps pipelines and custom GitHub Actions workflows.

## Builds and release artefacts

- [Builds, packages and release artefacts](build-and-artifacts.md) is the hub, covering build
  design, the implementation guidance and the pitfalls to watch.
- [Building releases reproducibly](build-process.md) covers build inputs and triggers,
  build identities, the build sequence, validation and dependency pinning.
- [Managing release artefacts](artifact-management.md) covers what a release artefact
  contains, build versus solution versions, package kinds, storage, retention and
  promotion.
- [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package
  dependencies, pinned versus unpinned versions, repeatability and supply-chain risk.

## Deployment settings and identities

A release artefact should be reusable across environments, which means target values and
credentials must stay outside it.

- [Deployment settings, connections and identities](deployment-settings.md) is the hub,
  covering implementation guidance, ALM4Dataverse details and common pitfalls.
- [Settings, values and secrets](settings-and-secrets.md) covers the layers of
  environment-specific configuration, deployment settings files, precedence and
  validation.
- [Deployment identities and authentication](deployment-identities.md) covers application
  users, service accounts, authentication methods, least privilege, rotation and manual
  prerequisites.
- [Connections and connection references](connections-and-connection-references.md) covers
  connector, connection and reference differences, and the required create, share, map and
  verify procedure before deployment.

## Data, assets and hooks

Solutions don't carry everything. This group covers the rest of the system without turning
the pipeline into a pile of ad-hoc scripts.

- [Data, assets and hooks](data-assets-hooks.md) is the hub, explaining what belongs in a
  release package and linking to every artefact guide.
- [Data movement principles](data-movement-principles.md) covers declarative, imperative
  and ETL choices, ordering, idempotency, retry safety, privacy and ownership.
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
  covers migration scope, mapping, rehearsal, cutover, reconciliation and evidence.
- [Data, assets and hooks by approach](data-assets-approaches.md) compares
  ALM4Dataverse's implementation with what custom Azure DevOps pipelines and custom GitHub
  Actions workflows would need to build for data, assets and hooks.

## Artefact guides

The artefact guides give each type of release content its own focused chapter, covering
the challenge, techniques that work across tools and implementation guidance with
ALM4Dataverse, followed by the capability and extension comparison for custom provider
routes:

- [Solutions and packages](artifacts/solutions-and-packages.md)
- [Custom connectors and API integrations](artifacts/custom-connectors.md)
- [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md)
- [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md)
- [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md)
- [Power Apps Code Apps](artifacts/code-apps.md)
- [Power Pages sites](artifacts/power-pages-sites.md)
- [Configuration and reference data](artifacts/configuration-reference-data.md)
- [Environment settings, connections and secrets](artifacts/environment-settings-secrets.md)
- [Security roles, teams and assignments](artifacts/security-roles-assignments.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md)

## Adjacent technologies and building blocks

These guides cover technologies and tools that aren't Dataverse solution components but
commonly travel with a Power Platform application release. They use the same implementation
guidance with ALM4Dataverse and capability and extension comparison as the chapters above:

- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) is the hub for
  Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates
  managed alongside Dataverse solutions.
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) covers
  workspace-scoped semantic models, reports, notebooks, lakehouses and data pipelines, and
  ALM4Dataverse support for `fab deploy` and `fabric-cicd`.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) covers Bicep and
  Terraform modules, remote state, target parameters, least-privilege identities and
  ordering relative to solution imports.
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) covers
  PnP provisioning templates, site URLs, permissions, idempotent application and
  post-provisioning verification.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
  catalogues the Microsoft and community tools that serve as building blocks across these
  guides, including provider tasks and actions, PAC CLI, Fabric CLI, fabric-cicd, Bicep and
  PnP PowerShell.

## Platform guides

Platform-specific guides cover the quirks that affect release design once a component type
has its own authoring, source or runtime model.

- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md) covers environments,
  solutions, source control, deployment, channels, evaluation and quality gates.
- [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md)
  captures the latest harness rename, upgrade copies, read-only managed agents, model
  windows, billing, export limitations and code-first preview caveats.
- [Power Apps canvas apps in ALM](power-apps-canvas.md) covers solution packaging, YAML
  source control, publication, connections, testing and format limits.
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md) covers solution-aware
  flows, connection references, environment variables, drafts, designer limits and
  deployment checks.
- [Dataverse for Teams environments in ALM](dataverse-for-teams.md) covers the deprecation
  timeline, limitations, upgrade to Dataverse and modernising legacy team environments.
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md) covers Microsoft's
  managed app runtime, Git-backed projects, deployment targets, approvals, shared
  connections and ALM4Dataverse CMR automation.

## Testing, approvals and recovery

- [Testing and validation](testing-validation.md) is the hub for what validation and
  testing prove, with ALM4Dataverse implementation guidance and the capability and extension
  comparison for custom provider routes.
- [Testing and validation strategy](testing-strategy.md) covers the test portfolio, test
  data, shared environments, where checks run and what ALM can't prove.
- [Approvals, promotion and recovery](approvals-recovery.md) is the hub for promoting a
  build, gate design, deployment evidence and recovery.
- [Approvals and promotion](approvals-and-promotion.md) covers ordered environments,
  approval gates, change windows, hotfixes and deployment evidence.
- [Recovery](recovery.md) covers backups, restore, disaster recovery, rollback limits and
  what evidence you need to retain and communicate.
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
  covers choosing cadence, running release trains and using feature flags safely.

## How the stages connect

The order matters. A build should be produced once and retained before anything is
promoted. Target settings and identities are resolved for each environment before import,
not baked into the package. Assets, hooks and mappings are applied in the right order around solution imports and customisation
publishing. Checks happen before promotion where they can, and post-deployment smoke
tests prove the result works. Approval gates sit before deployment, and recovery plans are
tested before you need them.

Scale changes who owns that pipeline code. A bespoke custom pipeline in one repository can
be manageable, but dozens of repositories each with a copied or bespoke pipeline become many
large codebases to maintain: controls and evidence drift, every tooling upgrade and security
fix is repeated, and scarce platform expertise is duplicated. ALM4Dataverse keeps each
application repository thin — configuration, unpacked solutions, optional assets, data and
hooks, and small generated callers pinned to a shared repository and `ref` — so platform
owners can upgrade one shared implementation deliberately across applications while
application teams own their repositories, values and hooks. [Scaling ALM across repositories
and projects](scaling-across-repositories.md) covers that challenge and ownership split in
depth.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for setup,
identities and approvals. For this page, ALM4Dataverse implements the delivery pipeline as
shared Azure DevOps and GitHub automation driven by `alm-config.psd1` and launched by
generated callers. EXPORT captures configured solutions, optional data and sites from
development into the branch; BUILD validates configuration, creates one numbered immutable
artefact with managed and unmanaged solutions, assets, data, deployment scripts, dependency
lock and `build-version.json`, and can run Solution Checker and optional deployment
validation without ever rebuilding during deployment; DEPLOY selects that exact successful
build, resolves target settings, connections, environment values, process ownership and
identity, deploys configured Fabric and Power BI workspaces, Bicep or Terraform modules,
SharePoint PnP templates and other assets, then installs managed solutions in dependency
order, applies data, assets and hooks in sequence, and records what reached the environment.
IMPORT rebuilds and installs unmanaged packages into development from the current branch and
stays off production paths.

Configure data, assets, modules, Fabric workspaces, PnP templates and hooks in
`alm-config.psd1`, and keep target values in provider variable groups or environment
variables and secrets through guided setup and `alm4d` value commands. Use `alm4d` for
configuration validation, plans and operations, and Environment Analysis (**PREVIEW**) for a
read-only comparison before deployment that may be incomplete or incorrect and marks areas
it can't assess. Managed target environments aren't required. The work still depends on your
configuration, identities, tests, branch policies, backups, recovery plan and shared-version
upgrades; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/),
[building releases](https://alm4dataverse.github.io/stable/usage/building-releases/),
[deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and
[tools and building blocks](tools-and-building-blocks.md).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The
custom provider routes are compared here only on native capability: what Azure DevOps or
GitHub Actions and Microsoft's Power Platform tooling provide for the delivery pipeline, and
what you would have to extend or build to match ALM4Dataverse. They remain valid
alternatives when you need a control ALM4Dataverse doesn't provide, but they shift
implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md)
for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos and branch policies, YAML pipelines and templates,
environments with approvals, checks and exclusive locks, variable groups and Key Vault-backed
groups, service connections, pipeline artefacts, retention and deployment history. Power
Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker,
import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse
you would design and maintain the export, build and deployment identity split; configuration
validation and branch mapping; numbered build-once packaging, dependency ordering, manifests
and dependency locks; deployment-settings rendering and target connection, environment
value, process owner and identity handling; ordered data, Fabric, Azure infrastructure,
SharePoint and hook steps with retry safety; drift comparison and evidence reporting; and a
setup and upgrade process for shared templates, callers and pinned tools. Each repository
that copies the templates needs its own upgrade and security review unless you build and own
a centrally versioned template.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows and composite actions, rulesets and
CODEOWNERS, environments with reviewers where your plan supports them, environment-scoped
variables and secrets, OpenID Connect federation, artefacts, Releases and run history.
Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution,
data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and
maintain reusable workflow and action design, branch and environment mapping and
configuration validation; immutable build numbering, dependency ordering, manifests and
dependency locks; deployment-settings rendering and target connection, environment value,
process owner and identity handling; ordered data, Fabric, infrastructure, SharePoint and
hook steps; evidence retention, drift comparison and plan-aware approval gates; and a setup
and upgrade process for your workflows and pinned actions. Keeping identical controls and
evidence across many repositories becomes a continuous maintenance task for your team.

## References and implementation resources

- [Builds and release artefacts](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) - ALM4Dataverse build and deployment behaviour.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - settings, modules, assets, hooks and data.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for build, deployment and validation.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - scripted export, build and deployment commands for either provider.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md), [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md), [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) - adjacent content deployed through the same release package.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider runner, approval, storage and plan-cost differences.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - provider tasks, actions, CLIs and community tools used in the pipeline.

## Related reading

- [Foundations](foundations.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Builds, packages and release artefacts](build-and-artifacts.md)
- [Approvals, promotion and recovery](approvals-recovery.md)
