---
description: "Compare how manual imports, Git integration, Power Platform Pipelines, custom CI/CD pipelines and ALM4Dataverse handle Dataverse data, assets and hooks."
---

# Comparing ALM approaches for data, assets, and hooks

Approaches to data, assets, and hooks differ less in what's technically possible than in what they give you out of the box, how they extend, and who owns the result. You can move a configuration row with a portal click, a Power Automate flow, a script, or an export schema. What matters is whether the next release is repeatable, auditable, and safe.

This page compares the common options and adds an ALM4Dataverse footnote for one implementation's particular choices. For the rules behind the comparison, see [moving data and assets safely in ALM](data-movement-principles.md). For what belongs in a release at all, see [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md).

## How common ALM approaches handle data, assets, and hooks

Approaches differ less in what is technically possible than in what they provide out of the box, how they extend, and who owns the result.

### Manual export, import, and built-in tools

Manual processes use maker portals, solution export and import, the Configuration Migration Tool for configuration data, `pac pages` for classic portals, and scripts or hand steps for the rest. CMT captures a schema and data package, and PAC CLI exposes `pac data export` and `pac data import` for the same model; the PAC documentation notes these commands target configuration data, are not suitable for large volumes, and are available only in the .NET Full Framework CLI.

Manual handling is transparent and cheap to start, but it depends on operator memory, doesn't enforce ordering or idempotency, risks exposing secrets and data on desktops, and leaves no reliable evidence. It fits occasional releases and proofs of concept, not repeatable multi-environment delivery of composite packages.

### Git integration and Power Platform Pipelines

Built-in Git integration versions solutions from a development environment into Git, and Pipelines in Power Platform promotes solutions through stages with approvals, delegated deployments, and preconfigured connections and environment variables. The overview states that pipelines deploy solutions and target configuration such as connections, connection references, and environment variables, while solutions don't contain Dataverse table data. Before deployment, pipelines validate target-related problems such as missing dependencies and invalid connection or variable values.

For data, assets, and hooks, the built-in path is intentionally narrow. Non-solution data needs a separate process. Extensibility uses gated extensions backed by Dataverse business events and Power Automate flows: pre-export, pre-approval, approval, and pre-deployment steps can run validation, adjust deployment settings, or integrate with external CI/CD tools. Extensions require a custom pipelines host and can't be used for personal pipelines created in Power Apps.

This fits organisations wanting maker-friendly solution promotion with occasional custom validation. It isn't an artefact system for classic portal files, Bicep modules, PnP templates, or arbitrary assets unless you build that integration through your own flows and services.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines on Azure Pipelines or GitHub Actions using PAC CLI, Power Platform Build Tools, or GitHub Actions for Microsoft Power Platform provide full control. Teams can package solutions and assets, call CMT or `pac data`, use the Dataverse Web API or SDK from scripts, deploy Bicep or Terraform, apply PnP templates, and enforce branch policies, approvals, and retention.

The trade-off is ownership. You design the artefact layout, validation route, retry-safe data logic, identities, secret delivery, version pinning, and drift monitoring. Tasks and actions reduce toil but don't remove the need to design identity, privacy, and failure behaviour. A maintained script set is an asset; undocumented one-off scripts become a liability.

### Other tools and accelerators

CMT and its PowerShell module remain useful for configuration and test data, especially where schemas exist. Community tools and third-party ALM products add exporters, settings managers, and data movement features; evaluate them on maintenance, security, licensing, and exit path. The ALM Accelerator for Power Platform is deprecated, so existing use is a migration consideration rather than a target design. ALM4Dataverse is one configurable framework among these options.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse treats the release as a composite artefact and makes several non-solution concerns first-class configuration in `alm-config.psd1`. Detailed rules live in the linked guides; this summary maps the framework to the principles in [moving data and assets safely in ALM](data-movement-principles.md).

**Configuration data through the `data` setting.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders. DEPLOY, IMPORT, and build deployment validation apply records in configured order after customisations are published, process deletion markers in reverse order, then run `postDeploy`. Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and no-update columns, deletion options, and dependency-aware parallel jobs. The documentation warns that this isn't an environment backup or general migration service and that exported records become repository content. See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Configuration data](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data), and [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/), which can convert a CMT schema into `data` entries without importing packages or creating record files.

**Assets copied into the artefact.** Paths in `assets` are copied verbatim into the build artefact at repository-relative locations, carrying hook scripts, templates, and other files deployment needs. Risky Terraform state, variable, and credential filenames are filtered, but filtering doesn't detect arbitrary secrets; BUILD also refuses staging trees with symbolic links or Terraform state. Deployment hooks must be packaged in `assets` or a `data` folder because listing a hook doesn't copy its script. See [Assets](https://alm4dataverse.github.io/stable/config/alm-config/#assets), [Configure deployment assets and hooks](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/), and [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout).

**Hooks at fixed lifecycle points.** PowerShell hooks run during EXPORT, BUILD, DEPLOY, and IMPORT at points such as `postExportSolution`, `preBuild`, `postBuild`, `preDeploy`, `dataMigrations`, and `postDeploy`. Export and build hooks run from the source checkout; deployment hooks run from the artefact with target connection, environment variables, PAC context, and, where the operation and provider support it, Azure context available. Because deployment hooks also run during BUILD validation and IMPORT, they must be repeatable and target-aware. An artefact embeds its scripts, so hook changes require a new BUILD. Reserve hooks for work declarative settings can't express. See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Hooks](https://alm4dataverse.github.io/stable/config/alm-config/#hooks), and the [advanced data hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

**Built-in support for adjacent assets.** Component mappings build plug-in packages or assemblies, bundle web resources, and include Code Apps from source; see [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/). Bicep or Terraform modules are validated by BUILD and deployed before solution imports; see [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/) and [Bicep and Terraform modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/). Classic Power Pages sites use `classicPowerPagesSites` with PAC CLI download and upload, per-environment profiles, and committed deletion manifests; see [Classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/). SharePoint PnP template sets use configured folders and site URL variables; see [SharePoint PnP templates](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/). Settings, security assignments, managed identities, and app requirements follow the sequence in [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence).

**Read-only comparison before deployment.** PREVIEW: Environment Analysis compares a target with the last deployed build and the proposed build. For configuration data it reports identifiers and changed columns, not other values; for hook files it compares content but never runs hooks and marks effects unassessed. SharePoint contents and some portal values are also not assessed. Treat the report as evidence, not a simulation; see [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

**What remains outside.** ALM4Dataverse doesn't replace ETL, master data management, or end-to-end tests. Hooks are trusted PowerShell that you own. Large or regulated data movements should stay with dedicated tooling unless `data` or a narrow hook genuinely fits.

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative configuration data for small, structured rows, a hook only for release-specific logic, and external integration for large or continuous movement.

</aside>

## Strengths, limitations, and fit boundaries

| Approach | Strengths | Limitations | Better fit |
| --- | --- | --- | --- |
| Manual portal and CMT operations | Low setup cost; visible steps; good for exploration | Operator-dependent ordering; weak audit and retry; hard to reproduce | Small teams, infrequent releases, one-off moves |
| Git integration and Power Platform Pipelines | Built-in maker experience; setting validation; approvals; delegated deployment; gated extensions | No table data or arbitrary assets; extension logic is Power Automate flows; personal pipelines cannot be extended; no cross-tenant deployment | Solution-centric teams handling non-solution content separately |
| Custom Azure DevOps or GitHub pipelines | Full control over packaging, data, infrastructure, portals, SharePoint, ordering, gates, and evidence | You design, secure, test, and maintain everything; inconsistent patterns across teams | Platform engineering capacity, complex compositions, existing CI/CD standards |
| ALM4Dataverse | Config-driven composition of solutions, data, assets, hooks, infrastructure, PnP, classic portals, settings, and security; repeatable packages | Requires GitHub Actions or Azure Pipelines; custom logic is PowerShell; hooks need review; no built-in ETL or functional tests | Teams on either provider wanting a maintained, configurable pipeline for Dataverse and adjacent assets |
| Declarative data tools such as CMT schemas | Interactive schema design; source-controllable; suitable for configuration and test data | Not for large volumes; automated capture needs scripting; conversion may omit options | Configuration or test data with an existing schema or preferred GUI workflow |

Fit boundaries matter. Heavy transactional data or near-real-time integration belongs in an integration platform, not a deployment hook. Teams without appetite for pipeline code or PowerShell may prefer a narrower platform feature. Portals or Azure infrastructure with independent lifecycles may deserve separate pipelines and gates.

Hybrid patterns are common: Pipelines in Power Platform for solution promotion with a custom pipeline for Azure resources, or `data` for release configuration with separate ETL for business data. Every item needs one owner, one source of truth, and a defined order relative to its dependencies.

## References and custom-pipeline building blocks

- [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — schema-based configuration data and where it fits in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export`, `pac data import`, bulk delete, and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extension points, Dataverse business events, and Power Automate flow boundaries.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Create a pipeline using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — deployment scope, managed environment requirements, and host governance.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions), and the [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — provider tasks and actions for custom pipelines.
- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm), [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages), and [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) — classic and code site models and commands.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview), and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) — infrastructure as code and remote state.
- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html), [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html), and [PnP provisioning in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) — capturing and applying SharePoint templates.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — artefact layout, deployment sequence, and target verification.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — configuration keys and what remains yours.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Moving data and assets safely in ALM](data-movement-principles.md)
- [Configuration and reference data in ALM](artifacts/configuration-reference-data.md)
- [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/)
- [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
