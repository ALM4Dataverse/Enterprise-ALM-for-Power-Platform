---
description: "How enterprise Power Platform ALM manages adjacent technologies such as Fabric, Power BI, Azure infrastructure and SharePoint templates alongside solutions."
---

# Adjacent technologies in enterprise ALM

A real Power Platform system rarely consists of Dataverse solutions alone. It usually
depends on other Microsoft cloud services and community tools: a Microsoft Fabric
workspace or Power BI semantic model behind the reports, an Azure Key Vault or Function
App behind a plug-in, a SharePoint site or provisioning template behind a document
process, and provider automation that deploys them all. They aren't Dataverse solution
components, but they're common in real-world Power Platform systems. Leaving them outside
ALM doesn't make them safer; it just creates a second, undocumented release process. This
section covers them together so you can version, build, promote and verify them through
the same enterprise routes as your solutions.

Some of these technologies are Microsoft cloud services outside Power Platform proper;
Power BI belongs to the wider Microsoft Power Platform and Fabric family and has its own
workspace-based lifecycle. Either way, they sit outside the Dataverse solution-file
model. They're included here because the application depends on them, not because they
are alternative delivery approaches. Every page leads with ALM4Dataverse, the primary
enterprise implementation route this book uses and recommends, then compares custom Azure
DevOps pipelines and custom GitHub Actions workflows on native capability and what you
would extend to match it.

## What belongs in this section

These guides cover technologies that aren't Dataverse solution components but commonly
travel with a Power Platform application release:

- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) covers
  workspace-scoped semantic models, reports, notebooks, lakehouses and data pipelines,
  their Fabric Git format, per-environment workspace and parameter values, and the
  ALM4Dataverse Fabric support added for `fab deploy` and `fabric-cicd`.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) covers Bicep and
  Terraform modules, remote state, target parameters, least-privilege deployment
  identities and ordering relative to solution imports.
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md)
  covers PnP provisioning templates, site URLs, permissions, idempotent application and
  post-provisioning verification.

Other pages in the [delivery pipeline](delivery-pipeline.md) cover artefacts that are
Dataverse or Power Platform content, such as solutions, custom connectors, web resources,
Code Apps, Power Pages sites, configuration data and deployment hooks. The distinction
matters when you plan ordering and ownership, not when you decide whether a change needs
review, a build identity, target settings, approval and evidence.

## Why manage them together

**They share the same release.** A new report can depend on a lakehouse that a Fabric
pipeline creates, or a canvas app can call an Azure Function backed by Key Vault secrets.
If those pieces are deployed by four different people from four different machines, the
audit trail stops at the application boundary. One release identity and one ordered
promotion path make dependencies visible and retries predictable.

**They share the same controls.** The same identity and role boundaries, approvals,
secret handling, artifact retention and recovery decisions apply to infrastructure and
workspace definitions. A pipeline that deploys Bicep or Fabric content can use the
provider's environment checks, variable groups, OIDC or federated credentials and
evidence retention that you already use for solutions. Separate deployment routes mean
separate gaps to review.

**They don't share the same transaction.** Managing them together doesn't mean pretending
they deploy atomically. Azure deployment isn't transactional with Dataverse solution
import, Fabric deployment publishes definitions but not data, and SharePoint template
application can overwrite later site changes. Each guide keeps its own ordering,
idempotency and verification contract, then composes that contract into the shared
pipeline.

## Tools and building blocks

There's no shortage of Microsoft and community tools for these services. Pick a small
set that fits your route, pin it and give every tool one clear job. The catalogue in
[Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
lists the wider set; the main building blocks for adjacent technologies are:

| Technology | Microsoft building blocks | Community and third-party building blocks |
| --- | --- | --- |
| Fabric and Power BI | [Fabric CLI](https://microsoft.github.io/fabric-cli/) (`ms-fabric-cli`), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/), [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration), [Fabric deployment pipelines](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines), [PBIP projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) | [ALM Toolkit](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) for semantic model comparison, [Tabular Editor](https://tabulareditor.com/) for model authoring |
| Azure infrastructure | [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/), [Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/) and [GitHub Actions for Azure](https://learn.microsoft.com/en-us/azure/developer/github/github-actions) | [Terraform](https://developer.hashicorp.com/terraform) with a remote state backend |
| SharePoint sites and templates | [PnP provisioning templates](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning), [SharePoint Framework](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) | [PnP PowerShell](https://pnp.github.io/powershell/) |

Provider tasks and actions and community tools are building blocks, but assembling them
into a separate bespoke pipeline in every application repository creates many large,
drifting pipelines to maintain. ALM4Dataverse's shared implementation and pinned `ref`
model is what scales consistent lifecycle behaviour for adjacent technologies across many
repositories; [Scaling across repositories](scaling-across-repositories.md) covers that
challenge in depth.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse treats adjacent content as part of the release package. Configure
workspace-scoped Fabric items through `fabric.workspaces` and pin the CLI with
`fabricCliVersion`; declare Bicep or Terraform modules in `modules` and stage local
module files in `assets`; configure PnP template sets through `sharepointpnp`. BUILD
validates and packages them, DEPLOY orders them relative to solution import and hooks,
and environment values stay in provider variables or secrets. Guided setup
and the `alm4d` CLI edit these settings without storing target values in
`alm-config.psd1`. See [Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md),
[Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and
[SharePoint templates in ALM](adjacent/sharepoint-templates.md).

## Capability and extension comparison

ALM4Dataverse is the primary route this book implements for all three technologies. The
custom routes are compared here on the provider primitives they already provide and on
what you would have to build and maintain to match ALM4Dataverse's configuration,
packaging, ordering and evidence.

### Custom Azure DevOps pipeline

Azure Pipelines supplies numbered artefacts, environment checks and approvals, variable
groups, Key Vault-backed secret groups, service connections and exclusive locks. Matching
ALM4Dataverse means building and maintaining shared pipeline templates that package
adjacent content into the same numbered artefact as solutions, parse and validate
configuration, run pinned Azure CLI, Bicep or Terraform tasks for infrastructure, PnP
PowerShell for SharePoint templates and a pinned `ms-fabric-cli` or `fabric-cicd`
invocation for Fabric workspaces, map target parameters and workspace GUIDs from
`Environment-<name>` groups, enforce ordering relative to solution import and hooks, and
add explicit verification and evidence steps after each technology.

### Custom GitHub Actions workflow

GitHub Actions supplies reusable workflows, composite actions, environment-scoped
variables and secrets, OIDC federation, protected environments, rulesets and run
artefacts or Releases. Matching ALM4Dataverse means building and maintaining reusable
workflows and actions that download the immutable release artefact, validate adjacent
configuration during BUILD, run pinned steps for each technology such as Azure CLI with
OIDC federation, PnP PowerShell and pinned `ms-fabric-cli` or `fabric-cicd`, map target
values from environment variables and secrets, enforce ordering and protected
environments, verify each target's live state separately, and pin every action to a full
commit SHA while retaining output and reports as run artefacts.

## References and implementation resources

- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md),
  [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and
  [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) -
  the focused guides in this section.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) -
  the catalogue of Microsoft and community tools used as building blocks across the book.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) -
  shared configuration for modules, templates, workspaces and other assets.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools)
  and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) -
  provider automation around Dataverse and adjacent steps.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Delivery pipeline overview](delivery-pipeline.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md)
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md)
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md)
- [Implementation setup by approach](implementation-setup.md)
