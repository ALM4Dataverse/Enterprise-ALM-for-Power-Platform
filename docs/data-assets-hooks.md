---
description: "Learn how Dataverse configuration data, attachments, custom assets, hooks, Azure resources and SharePoint templates fit into enterprise ALM release packages."
---

# Dataverse configuration data, assets, and hooks in ALM

A Dataverse solution carries tables, columns, forms, apps, flows, web resources, and plug-ins, but it rarely carries everything an application needs to run. Queues, service-level agreements, reference rows, templates, attachments, portal configuration, Azure resources, SharePoint site content, and helper scripts often live outside solution packages. They still have to reach each environment in the right order, with the right values, and without exposing secrets or customer data.

That gap is where releases fail quietly. The solution imports cleanly, yet the app is unusable because a referenced row is missing or a post-deployment script ran twice and created duplicates. This hub page shows you what belongs in a release package, which artefact guide covers each item, and where to read about moving data safely and how ALM4Dataverse implements the primary enterprise route, with custom Azure DevOps pipelines and custom GitHub Actions workflows compared on capability and extension.

## Why solutions are not the whole release

Solutions are the main unit of Dataverse customisations: versioned, layered, and promoted as managed packages. That model deliberately focuses on customisation metadata. It doesn't version arbitrary table rows, binary attachments, classic Power Pages files, Azure infrastructure, or SharePoint artefacts. Those items differ from solution components in four ways:

- **They're data, not metadata.** Records have identities that may differ between environments, plus creation, update, deletion, and privacy lifecycles.
- **They can be large or mutable.** Business transactions and attachments grow continuously and are poor candidates for a release artefact.
- **They need external tools and credentials.** Azure deployment uses Azure Resource Manager, SharePoint provisioning uses PnP templates, and classic Power Pages uses Power Platform CLI (PAC CLI).
- **They can be imperative.** Moves often need transformations, identifier mapping, or a migration while old and new schema coexist, such as a bounded upgrade step that backfills new columns before old ones are removed. See [changing schema during an upgrade](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).

A release is therefore a **composite package**: solutions plus configuration data, assets, scripts, and adapters tied to one build identity. Figure 1 shows that anatomy. [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) documents the concrete layout used by ALM4Dataverse, and the [builds, packages, and release artefacts guide](build-and-artifacts.md) covers artefact design more generally.

![Release package anatomy showing solutions alongside configuration data, assets, hooks, scripts, and dependency locks](assets/diagrams/release-package-anatomy.svg)

*Figure 1. A release package combines solution binaries with the data definitions, assets, scripts, and hooks needed to make the solution operable in a target environment.*

## What belongs in a release package

Classifying content correctly is what keeps pipelines from turning brittle and stops manual steps hiding in the shadows. Use this table as a starting point.

| Item | Usually inside a solution? | Typical mechanism | Key concern |
| --- | --- | --- | --- |
| Tables, columns, forms, views, apps, flows, roles, environment variable and connection reference definitions | Yes | Solution export and managed import | Layering and dependencies |
| Configuration or reference rows needed for the app to function | No | Declarative data export and idempotent upsert, Configuration Migration Tool (CMT), or custom script | Selection, identity, deletion, privacy |
| Test and sample data | No | Separate seeding or test data tooling in test environments | Isolation, reset, approved data |
| Notes, attachments, and file or image columns | Schema only | Data tooling with file support, or a dedicated data process | Volume, scanning, storage, privacy |
| Plug-ins, custom controls, web resources | Yes | Solution components; source can be built and mapped into the package | Reproducibility and signing |
| Power Apps Code Apps and Power Pages SPA code sites | Yes, as solution components | Build from source or use `pac code push` / `pac pages upload-code-site`, then promote the solution | Build output hygiene and solution packaging |
| Classic Power Pages configuration | No, in the standard data model | `pac pages download` and `pac pages upload` with deployment profiles | Deletion manifests and environment values |
| Azure infrastructure | No | Bicep or Terraform deployed with a pipeline identity | State, scope, secrets, non-transactional changes |
| SharePoint templates and site artefacts | No | PnP provisioning templates or dedicated SharePoint tooling | Permissions, site URLs, idempotency |
| Hook scripts, templates, mappings, helper files | No | Copied verbatim into the artefact as assets | Must be packaged; executable content |
| Secrets and environment-specific connection values | Never | CI secret stores and environment settings | Exposure in logs and artefacts |

> [!IMPORTANT]
> Classification also determines deployment order. A solution can depend on another solution, and configuration data can reference rows created by an earlier data job.

Hooks are the escape hatch you reach for when a solution import can't express the work. They run at fixed moments in export, build, or deployment, which is why they need clear boundaries and deliberate review. [Where hooks fit in the lifecycle](artifacts/deployment-hooks-scripts.md#where-hooks-fit-in-the-lifecycle) explains where they sit and what that means for packaging and credentials.

## Manage each artefact deliberately

Classifying content for a release package is only the first step. Each artefact also has its own change cadence, owner, and failure modes. Each guide below covers one artefact type: the release challenge, techniques that work across tools, implementation guidance with ALM4Dataverse as the primary enterprise route, and a capability and extension comparison for custom Azure DevOps pipelines and custom GitHub Actions workflows.

| Artefact type | Guide | What it covers |
| --- | --- | --- |
| Solutions and packages | [Solutions and packages](artifacts/solutions-and-packages.md) | Managed and unmanaged packages, dependencies, install, update and upgrade decisions |
| Custom connectors and API integrations | [Custom connectors and API integrations](artifacts/custom-connectors.md) | Separate connector solution, deployment order, environment-specific host/auth and connection references |
| Power Automate desktop flows and RPA | [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md) | Solution packaging, desktop flow connections, machine groups and deployment verification |
| Plug-ins, custom controls and managed identities | [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md) | Compiled component builds, signing, mapping and environment-specific identities |
| Web resources and bundled front-end assets | [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md) | Pinned front-end builds, deterministic mapping and runtime configuration |
| Code Apps | [Power Apps Code Apps](artifacts/code-apps.md) | Project builds, publish methods, solution packaging and smoke tests |
| Power Pages sites | [Power Pages sites](artifacts/power-pages-sites.md) | Classic site downloads and profiles, code sites and post-upload verification |
| Microsoft Fabric and Power BI | [Microsoft Fabric and Power BI](adjacent/fabric-and-power-bi.md) | Fabric Git-format semantic models, reports, notebooks, lakehouses and data pipelines with per-target workspace and parameter values |
| Azure infrastructure | [Azure infrastructure](adjacent/azure-infrastructure.md) | Bicep and Terraform state, parameters, validation, ordering and recovery |
| SharePoint templates | [SharePoint templates and site artefacts](adjacent/sharepoint-templates.md) | PnP template capture, permissions, site URLs and idempotent application |
| Configuration and reference data | [Configuration and reference data](artifacts/configuration-reference-data.md) | Selection, natural keys, ordering, removal behaviour and privacy |
| Environment settings, connections and secrets | [Environment settings, connections and secrets](artifacts/environment-settings-secrets.md) | Definitions versus target values, validation, identities and secret handling |
| Security roles, teams and assignments | [Security roles, teams and assignments](artifacts/security-roles-assignments.md) | Shipped definitions, environment-specific principals and least-privilege review |
| Deployment hooks and scripts | [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) | Hook boundaries, packaging, ordering, retry safety and validation |
| Release artefacts, manifests and evidence | [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md) | Immutable builds, provenance, retention and acceptance evidence |

> [!TIP]
> **Choose the mechanism per artefact, not per pipeline.** Solutions, data, infrastructure, hooks and evidence have different lifecycles. Give each artefact one clear owner, one source of truth, one deployment order and one verification step, then compose those steps into the release path.

How you deliver each artefact matters as much as what you put in it. The [principles for moving data and assets safely](data-movement-principles.md) cover declarative, imperative and ETL choices, ordering, retries, privacy, secrets and ownership. For moving business records at cutover, with rehearsal and reconciliation evidence, see [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md). For detailed implementation guidance with ALM4Dataverse and the capability and extension comparison for custom routes, see [data, assets and hooks by approach](data-assets-approaches.md).

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse treats the release as a composite artefact and makes several non-solution concerns first-class configuration in `alm-config.psd1`. Configuration data is selected through the `data` setting. Paths in `assets` copy hook scripts, templates and other files verbatim into the build artefact. PowerShell `hooks` run at fixed lifecycle points, including `postExportSolution`, `preBuild`, `postBuild`, `preDeploy`, `dataMigrations` and `postDeploy`. Component mappings and configured modules cover adjacent assets such as plug-in packages, web resources, Code Apps, Bicep or Terraform modules, classic Power Pages sites and SharePoint PnP templates. Environment Analysis (PREVIEW) adds a read-only comparison before deployment, reporting drift and potential impact without running hooks or changing the target.

It doesn't replace ETL, master data management or end-to-end tests. Hooks are trusted PowerShell that you own, and large or regulated data movements should stay with dedicated tooling unless `data` or a narrow hook genuinely fits. For the full breakdown, including the exact ordering and deletion rules, see [data, assets and hooks by approach](data-assets-approaches.md) and the [principles for moving data and assets safely](data-movement-principles.md).

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative configuration data for small, structured rows, a hook only for release-specific logic, and external integration for large or continuous movement.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route this book uses and recommends for configuration data, assets and hooks. Custom routes are compared here on the provider primitives they natively supply and the packaging, ordering, repeatability, identity and evidence you would build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Pipelines natively supplies numbered artefacts, ordered steps, environments with approvals and checks, exclusive locks, variable groups, service connections and task pinning, alongside Power Platform Build Tools and `pac` for solution, data and checker operations. To match ALM4Dataverse, you would build and maintain templates that package configuration data, hook scripts and other non-solution files in the release artefact so deployment uses the reviewed copy rather than the working tree, replicate ordered steps after solution import for data such as `PowerPlatformImportData@2` or `pac data import` with a Configuration Migration Tool schema plus infrastructure, portals and hooks, give each hook a timeout, logging and an idempotent completion check, and run `dataMigrations` or schema-compatibility hooks after the solution upgrade only when you control that ordering explicitly.

### Custom GitHub Actions workflow

GitHub Actions natively supplies workflows, composite actions, rulesets, protected environments, environment-scoped variables and secrets, OIDC federation and run artefacts or Releases, alongside `microsoft/powerplatform-actions` and `pac` for solution, data and portal operations. To match ALM4Dataverse, you would build and maintain workflows that carry data packages, hook scripts, infrastructure modules and portal files in the release artefact with the solution zips so deployment uses the reviewed copy rather than the working tree, order data, infrastructure, PnP, Power Pages and hook steps after `import-solution@v1` and `upgrade-solution@v1` where needed using actions such as `import-data@v1` with a Configuration Migration Tool schema, make hooks idempotent with clear failure messages, log counts or checksums rather than secrets or personal data in the run summary, and rehearse repeated runs against a non-production environment.

## References and implementation resources

Use these official references when implementing the pieces yourself. Each group maps to a stage or concern in the lifecycle.

### Configuration and reference data

- [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — schema, export, import, logging, and limitation model.
- [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) — schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export`, `pac data import`, bulk delete, and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — throttling behaviour for data loaders.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) — open-source PowerShell module used by ALM4Dataverse hooks for record export and upsert.

### Solutions, schema, and component packaging

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) — managed and unmanaged packaging and source layouts.
- [Environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Connection references](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — target-specific values supplied at deployment.
- [Create and edit web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources), [Write a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/write-plug-in), and [Create a plug-in package with PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) — components built from source.
- [ALM for Power Apps Code Apps](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/how-to/alm) and [Power Pages SPA code sites ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/power-pages-spa-alm) — code-first components inside solutions.
- [Managed identity overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) — identity for plug-ins and code instead of stored secrets.

### Portals, infrastructure, and SharePoint

- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm) and [Manage environment-specific values in Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/environment-specific-values) — standard, enhanced, and SPA code site models.
- [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages) — `pac pages download`, `pac pages upload`, and `pac pages upload-code-site` syntax.
- [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) — SPA build and upload workflow.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview), and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) — infrastructure as code and remote state.
- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html), [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html), and [PnP provisioning in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) — capturing and applying SharePoint templates.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments), [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment), and [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — recovery and disposable non-production targets.

### Hooks, extension points, and pipeline building blocks

- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions), and the [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — provider tasks and actions for custom pipelines.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — pack, import, upgrade, check, and related solution commands.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — environment settings and secrets delivery.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Moving data and assets safely in ALM](data-movement-principles.md)
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
- [Data, assets and hooks by approach](data-assets-approaches.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/)
- [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Advanced data import and export with hooks](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/)
- [Configure deployment assets and hooks in guided setup](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/)
- [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/)
- [Configure classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/)
- [SharePoint PnP templates](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/)
- [Bicep and Terraform modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
