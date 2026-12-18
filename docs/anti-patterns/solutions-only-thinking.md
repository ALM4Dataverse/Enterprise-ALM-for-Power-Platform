---
description: "Why treating Dataverse solutions as the whole release breaks deployments, and how to include the data, settings, assets and Azure resources the system needs."
---

# Solutions-only thinking

The solution imports cleanly. The pipeline goes green. Then someone opens the app in the
target environment and it doesn't work. A lookup points at a table with no reference rows,
an environment variable has the development URL, a connection reference is unbound, the
Azure Function behind a custom connector was never deployed, or the security role
definition arrived without the team assignment that makes it useful.

That's solutions-only thinking: treating the Dataverse solution as the whole system
because that's the thing the maker portal exports and the deployment command imports. The
solution is the centre of a Power Platform application, but it's rarely the whole release.

## Why teams fall into it

Power Platform tooling encourages the idea. Solutions are the unit of packaging and the
thing exported and imported, and Microsoft's guidance talks about solution-aware
components, so it's easy to assume that anything important must be inside one. The demo
works because the development environment already has the rows, connections, settings,
Azure resources and people that the app quietly relies on.

Responsibility tends to be split too. Makers own the solution. Someone else manages Azure
infrastructure, SharePoint sites, Power Pages, environment settings or reference data.
Nobody owns the whole system as one release, so the gaps only show up when a fresh
environment is built, a deployment moves to production or a new team tries to reproduce
it.

## What it costs

The immediate cost is a successful import that delivers a broken application. The
pipeline reports technical success, people assume the release is done, and users find the
missing pieces. That burns trust in automation and often leads to rushed manual fixes in
production, which then put the environment further out of step with source control.

Further out, the costs get worse:

- **Environments become hand-built snowflakes.** Each target needs its own undocumented
  setup: reference rows, connection owners, environment variable values, security
  assignments, Azure resources, SharePoint templates or portal files.
- **The release isn't repeatable.** A new test or production environment can't be
  recreated from source because crucial parts have no owner, version or deployment step.
- **Drift and upgrade pain grow.** Configuration rows and settings changed by hand
  conflict with later releases, and unmanaged fixes obscure where the real source lives.
- **Audit and recovery become guesswork.** If you can't say what reference data, settings
  or infrastructure went with a build, you can't explain or recreate what reached
  production.
- **The go-live discovers the gaps.** Missing connection consent, an unlicensed process
  owner or an Azure resource in the wrong subscription turns up at the worst possible
  moment.

## How to spot it

- The release checklist lists only solutions, even though the architecture diagram shows
  Azure resources, reference data, Power Pages, SharePoint or custom scripts.
- Deployment instructions include manual steps that live in someone's head, a wiki page
  or a chat message.
- A fresh environment takes days to prepare and someone always knows the magic sequence.
- Environment variables, connection references or security roles are fixed by hand after
  every import.
- The pipeline is green but nobody runs a smoke test against the deployed application.

## How to fix it

Start by mapping the whole application rather than just its solution. List every component
the system needs to work, classify whether it can travel in a solution, and decide what
mechanism will deliver the rest. The [data, assets and hooks starter](../data-assets-hooks.md)
and the [artefact guides](../data-assets-hooks.md#manage-each-artefact-deliberately) walk
through the main categories:

- **Solutions** for metadata, forms, apps, flows, plug-ins, web resources and security
  definitions.
- **Configuration and reference data** for application-owned rows that must exist after
  solution import, using natural keys and explicit removal behaviour.
- **Deployment settings and identities** for environment URLs, connection references,
  variable values, secrets, process owners and security assignments.
- **Assets, hooks and mappings** for compiled components, bundled front-end files, Code
  Apps, deployment scripts and templates.
- **Azure infrastructure, SharePoint templates and Power Pages** for resources and site
  content that live outside solution packages.
- **Verification** for smoke tests, acceptance checks and evidence that the deployed
  system actually works.

For each item, pick a clear owner, one source of truth, a deployment order and a
verification step. Keep the left side of the inventory small: a solution for everything it
can genuinely carry, a simple declarative data process for small reference sets, and
proper infrastructure or integration tooling for the rest. Not every gap needs a hook or
a bespoke pipeline. Microsoft's own guidance on
[ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm)
and the [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools)
covers the platform pieces for configuration data, while the [Power Pages ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm)
and [PnP PowerShell](https://pnp.github.io/powershell/) cover site content. The key is to
include them in the release plan rather than bolt them on after a failed deployment. The
[ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's
primary enterprise route and brings configured non-solution pieces into the same numbered
build and deployment sequence as solutions; the next section sets out what it packages and
what your team still owns.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. Extend `alm-config.psd1` beyond `solutions` with `data`, `assets`, `hooks`, `modules`, `classicPowerPagesSites`, `sharepointpnp` and `securityAssignments`, and configure component `mappings` and `managedIdentities` on solution entries where needed. BUILD packages those pieces into one numbered artefact and DEPLOY applies them in a defined sequence around solution import. Environment Analysis (preview) reports drift and deployment impact across configured data, modules, portals and SharePoint template files and marks what it can't assess, but ALM4Dataverse won't invent your inventory, create Azure resources or connections, choose owners or write smoke tests; see the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Azure Pipelines offers build artefacts and ordered deployment jobs, Azure tooling such as Bicep or Terraform handles infrastructure, and Microsoft Power Platform Build Tools supplies tasks for configuration data export and import alongside solution deployment. To match ALM4Dataverse, you would have to build and maintain the composite release contract yourself: a configuration schema that decides which data, assets, hooks and modules travel with a build, ordered steps around solution import, component mappings and managed identity handling, checksums or row counts for evidence, and a drift or deployment impact report that marks what it cannot assess. You would also have to give every artefact type an owner, a retry-safe contract and a verification check, because the provider tasks do not arrive with that inventory or sequence. ALM4Dataverse still expects you to create Azure resources and connections, choose owners and write smoke tests; a custom route does not remove that work.

### Custom GitHub Actions workflow

GitHub Actions offers reusable workflows, job matrices, artefacts and release assets, and GitHub Actions for Microsoft Power Platform supplies data and solution deployment actions; other workflows handle infrastructure, portals and verification. To match ALM4Dataverse, you would have to build and maintain a reusable release workflow and configuration schema that decide what travels with a build, ordered steps around solution import, component mappings and managed identity handling, checksum or row-count evidence, and a drift or deployment impact report with explicit unassessed areas. Ownership per artefact type, retry-safe step contracts, verification checks and evidence retention all remain extensions you build and keep working; the provider actions are building blocks, not a complete release model. As with ALM4Dataverse, creating Azure resources and connections, choosing owners and writing smoke tests stay with your team.

## References and implementation resources

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) and [solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — where solutions fit in the wider lifecycle.
- [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — moving rows outside solutions.
- [Environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [connection references](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — target-specific settings and connections.
- [Power Pages ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm) and [PnP PowerShell](https://pnp.github.io/powershell/) — portal and SharePoint site artefacts.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) and [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview) — Azure resources the application depends on.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for data, deployment and verification.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) — what ALM4Dataverse packages and what the team owns.

## Related reading

- [Data, assets and hooks in ALM](../data-assets-hooks.md)
- [Data movement principles](../data-movement-principles.md)
- [Data and asset approaches](../data-assets-approaches.md)
- [Solutions and packages in ALM](../artifacts/solutions-and-packages.md)
- [Configuration and reference data in ALM](../artifacts/configuration-reference-data.md)
- [Environment settings, connections and secrets in ALM](../artifacts/environment-settings-secrets.md)
- [Azure infrastructure in ALM](../adjacent/azure-infrastructure.md)
- [Power Pages sites in ALM](../artifacts/power-pages-sites.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Power Platform ALM anti-patterns overview](../anti-patterns.md)
