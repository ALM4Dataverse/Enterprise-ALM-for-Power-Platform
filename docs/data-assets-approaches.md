---
description: "Data, assets and hooks by approach: how ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows implement Dataverse assets."
---

# Data, assets and hooks by approach

Approaches to data, assets, and hooks differ less in what's technically possible than in what they give you out of the box, how they extend, and who owns the result. You can move a configuration row with a portal click, a Power Automate flow, a script, or an export schema. What matters is whether the next release is repeatable, auditable, and safe.

This page opens implementation tabs for the three enterprise routes — ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows — then compares fit boundaries and limitations. For the rules behind the comparison, see [moving data and assets safely in ALM](data-movement-principles.md). For what belongs in a release at all, see [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse treats the release as a composite artefact and makes non-solution concerns first-class settings in `alm-config.psd1`. Detailed rules live in the linked guides; this summary maps the framework to the principles in [moving data and assets safely in ALM](data-movement-principles.md).

    **Configuration data through the `data` setting.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders; DEPLOY, IMPORT and build deployment validation apply records in configured order after customisations are published, process deletion markers in reverse order, then run `postDeploy`. Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and no-update columns, deletion options and dependency-aware parallel jobs. Treat exported JSON as repository content, not an environment backup or general migration service. See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Configuration data](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data) and [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/), which can convert a Configuration Migration Tool schema into `data` entries without importing packages or creating record files.

    **Assets and hooks.** Paths in `assets` copy hook scripts, templates and other deployment files verbatim into the build artefact at repository-relative locations. BUILD filters risky Terraform state, variable and credential filenames but doesn't detect arbitrary secrets, and it refuses staging trees with symbolic links or Terraform state. Package every deployment hook in `assets` or a `data` folder because listing a hook doesn't copy its script; see [Assets](https://alm4dataverse.github.io/stable/config/alm-config/#assets), [Configure deployment assets and hooks](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/) and [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout). PowerShell hooks run during EXPORT, BUILD, DEPLOY and IMPORT at points such as `postExportSolution`, `preBuild`, `postBuild`, `preDeploy`, `dataMigrations` and `postDeploy`. Export and build hooks run from the source checkout; deployment hooks run from the artefact with target connection, environment variables, PAC context and, where supported, Azure context. Because deployment hooks also run during BUILD validation and IMPORT, they must be repeatable and target-aware, and hook changes require a new BUILD. Reserve hooks for work declarative settings can't express; see [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Hooks](https://alm4dataverse.github.io/stable/config/alm-config/#hooks) and the [advanced data hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

    **Adjacent assets and read-only comparison.** Component mappings build plug-in packages or assemblies, bundle web resources and include Code Apps from source; see [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/). Bicep or Terraform modules are validated by BUILD and deployed before solution imports; see [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/) and [Bicep and Terraform modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/). Classic Power Pages sites use `classicPowerPagesSites` with PAC CLI download and upload, per-environment profiles and committed deletion manifests; see [Classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/). SharePoint PnP template sets use configured folders and site URL variables; see [SharePoint PnP templates](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/). Settings, security assignments, managed identities and app requirements follow the sequence in [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence). Optional COMPARE runs read-only Environment Analysis as a **PREVIEW** feature that compares a target with the last deployed and proposed builds; it reports identifiers and changed columns for configuration data, compares hook file content without running hooks, marks some SharePoint and portal values unassessed, and changes nothing. Treat the report as evidence, not a simulation; see [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

    **What remains outside.** ALM4Dataverse doesn't replace ETL, master data management or end-to-end tests. Hooks are trusted PowerShell that you own. Keep large or regulated data movements in dedicated tooling unless `data` or a narrow hook genuinely fits.

    > [!TIP]
    > **Use the simplest mechanism that fits.** Use declarative configuration data for small, structured rows, a hook only for release-specific logic, and external integration for large or continuous movement.

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Compose data and adjacent assets as explicit ordered steps beyond solution import. Use `PowerPlatformExportData@2` and `PowerPlatformImportData@2` (or `pac data export` and `pac data import`) with a Configuration Migration Tool schema packaged in source; run PowerShell or Bicep/Terraform/PnP/Power Pages tasks as separate steps; and ensure hook scripts are copied into the artefact so deployment uses the built copy rather than the working tree. Make each step idempotent and rerunnable: upsert on stable keys, check for prior completion, fail safely on partial failure, and verify records or resources after import.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Compose non-solution assets as explicit workflow steps after solution import: `export-data@v1` and `import-data@v1` with Configuration Migration Tool packages, `download-paportal@v1` and `upload-paportal@v1` for classic Power Pages, Azure CLI or Bicep/Terraform steps for infrastructure, PnP PowerShell for SharePoint, and shell or PowerShell steps for hooks stored in the repository. Give each step an idempotent contract, upload hook scripts and data packages with the build artefact so deployment runs the reviewed version, record counts, checksums or verification output in the run summary, and don't rely on a solution import to carry configuration rows or external assets.

## Strengths, limitations, and fit boundaries

Manual portal operations, Git integration, Power Platform Pipelines and declarative data tools are included as context where they affect a decision; the book's implementation depth is ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows.

| Approach | Strengths | Limitations | Better fit |
| --- | --- | --- | --- |
| Manual portal and CMT operations | Low setup cost; visible steps; good for exploration | Operator-dependent ordering; weak audit and retry; hard to reproduce | Small teams, infrequent releases, one-off moves |
| Git integration and Power Platform Pipelines | Low-friction in-product experience; setting validation; approvals; delegated deployment; gated extensions | No table data or arbitrary assets; extension logic is Power Automate flows; personal pipelines cannot be extended; no cross-tenant deployment | Teams with simple solution-only flows that handle non-solution content separately |
| Custom Azure DevOps or GitHub pipelines | Full control over packaging, data, infrastructure, portals, SharePoint, ordering, gates, and evidence | You design, secure, test, and maintain everything; inconsistent patterns across teams | Platform engineering capacity, complex compositions, existing CI/CD standards |
| ALM4Dataverse | Config-driven composition of solutions, data, assets, hooks, infrastructure, PnP, classic portals, settings, and security; repeatable packages | Requires GitHub Actions or Azure Pipelines; custom logic is PowerShell; hooks need review; no built-in ETL or functional tests | Teams on either provider wanting a maintained, configurable pipeline for Dataverse and adjacent assets |
| Declarative data tools such as CMT schemas | Interactive schema design; source-controllable; suitable for configuration and test data | Not for large volumes; automated capture needs scripting; conversion may omit options | Configuration or test data with an existing schema or preferred GUI workflow |

Fit boundaries matter. Heavy transactional data or near-real-time integration belongs in an integration platform, not a deployment hook. Teams without appetite for pipeline code or PowerShell may choose a narrow platform feature such as Power Platform Pipelines, accepting that it does not run arbitrary data or custom hook logic. Portals or Azure infrastructure with independent lifecycles may deserve separate pipelines and gates.

Hybrid patterns are common: ALM4Dataverse, a custom Azure DevOps pipeline or a custom GitHub Actions workflow can own the composite release while a separate pipeline manages Azure resources with an independent lifecycle, or `data` handles release configuration while ETL handles business data. Manual or platform-native delivery remains a contextual option only for the narrow solution-only scopes that fit it, not the default enterprise path. Every item needs one owner, one source of truth, and a defined order relative to its dependencies.

## References and implementation resources

- [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — schema-based configuration data and where it fits in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export`, `pac data import`, bulk delete, and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — context on the platform-native alternative, its deployment scope, managed environment requirements, built-in validation and gated extension boundaries.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions), and the [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — provider tasks and actions for custom pipelines.
- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm), [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages), and [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) — classic and code site models and commands.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview), and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) — infrastructure as code and remote state.
- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html), [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html), and [PnP provisioning in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) — capturing and applying SharePoint templates.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — artefact layout, deployment sequence, and target verification.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — configuration keys and what remains yours.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Moving data and assets safely in ALM](data-movement-principles.md)
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
- [Configuration and reference data in ALM](artifacts/configuration-reference-data.md)
- [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/)
- [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
