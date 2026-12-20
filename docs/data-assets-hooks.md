---
description: "Plan how configuration data, deployment assets and hooks join Dataverse solutions in an enterprise Power Platform release built with ALM4Dataverse."
---

# Data, configuration and hooks in a release

A Dataverse solution carries tables, columns, forms, apps, flows, web resources and plug-ins, but it rarely carries everything an application needs to run. Queues, service-level agreements, reference rows, templates, attachments, portal configuration, Azure resources and helper scripts often live outside solution packages. They still have to reach each environment in the right order, with the right values, without exposing secrets or customer data.

That gap is where releases fail quietly. The solution imports cleanly while the app is unusable because a referenced row is missing, or a post-deployment script runs twice and creates duplicates. This chapter covers what travels alongside solutions: configuration and reference data, assets such as scripts and templates, and deployment hooks. It links the component and adjacent-technology guides, explains how to manage each artefact deliberately, and sets out the ALM4Dataverse implementation, with custom Azure DevOps pipelines and custom GitHub Actions workflows compared on capability and extension.

## Why solutions are not the whole release

Solutions are the main unit of Dataverse customisations: versioned, layered and promoted as managed packages. That model deliberately focuses on customisation metadata. It does not version arbitrary table rows, binary attachments, classic Power Pages files, Azure infrastructure or SharePoint artefacts. Those items differ from solution components in four ways:

- **They're data, not metadata.** Records have identities that may differ between environments, plus creation, update, deletion and privacy lifecycles.
- **They can be large or mutable.** Business transactions and attachments grow continuously and are poor candidates for a release artefact.
- **They need external tools and credentials.** Azure deployment uses Azure Resource Manager, SharePoint provisioning uses PnP templates, and classic Power Pages uses Power Platform CLI (PAC CLI).
- **They can be imperative.** Moves often need transformations, identifier mapping or a migration while old and new schema coexist, such as a bounded upgrade step that backfills new columns before old ones are removed. See [changing schema during an upgrade](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).

A release is therefore a **composite package**: solutions plus configuration data, assets, scripts and adapters tied to one build identity. Figure 1 shows that anatomy. [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) documents the concrete layout used by ALM4Dataverse, and [managing release artefacts](artifact-management.md) covers artefact design, storage and retention more generally.

![Release package anatomy showing solutions alongside configuration data, assets, hooks, scripts, and dependency locks](assets/diagrams/release-package-anatomy.svg)

*Figure 1. A release package combines solution binaries with the data definitions, assets, scripts, and hooks needed to make the solution operable in a target environment.*

## What travels with a release

Most customisation metadata stays inside solutions; the rest falls into three groups:

- **Configuration and reference data.** Small, application-owned rows the app needs to behave correctly: categories, settings, templates, queues or service-level agreement items. They are selected explicitly, exported as JSON and applied with repeatable upserts; see [configuration and reference data](#configuration-and-reference-data).
- **Assets.** Files copied verbatim into the release artefact: hook scripts and helper files, deployment templates, mapping files, infrastructure modules, portal files and SharePoint PnP templates. They are executable deployment content, so they need review, ownership and secret hygiene.
- **Deployment hooks.** PowerShell scripts that run at fixed moments in export, build or deployment when declarative settings, mapping or data entries cannot express the work. They are an escape hatch, not the default.

Test and sample data, notes and attachments, and large business records do not belong in the release artefact. Test data is seeded separately; business data belongs in a migration or integration process; see [data movement, migration and reconciliation](data-migration-and-reconciliation.md). Secrets and environment-specific values belong in the CI secret store and target settings, never in the artefact; see [settings, values and secrets](settings-and-secrets.md).

For solutions, connectors, plug-ins, web resources, Code Apps, Power Pages, desktop flows and platform guides, start from [components and platforms](components-and-platforms.md). For Fabric and Power BI, Azure infrastructure and SharePoint templates, start from [adjacent technologies](adjacent-technologies.md). Each guide covers its own release challenge, implementation and comparison; this chapter focuses on data, assets and hooks.

## Manage each artefact deliberately

Classifying content is only the first step. Each artefact has its own change cadence, owner and failure modes, so give each one a single source of truth, one deployment order, one verification step and one clear owner, then compose them into the release path:

- **Solution components** follow [components and platforms](components-and-platforms.md) and are built and imported in dependency order.
- **Configuration and reference data** follows a declarative contract with selection, matching, ordering and removal rules reviewed in pull requests.
- **Assets and hook scripts** are reviewed like production code, packaged in the immutable artefact, resolved from the artefact root and exercised in disposable environments.
- **Adjacent technologies** such as Fabric workspaces, Azure infrastructure and SharePoint templates keep their own state, parameters and verification steps, as covered in [adjacent technologies](adjacent-technologies.md).
- **Settings, connections, identities and security assignments** supply target values and access around deployment, as covered in the delivery guides.

> [!TIP]
> **Choose the mechanism per artefact, not per pipeline.** Solutions, data, infrastructure, hooks and evidence have different lifecycles. Compose their steps deliberately instead of feeding everything through one script.

## Configuration and reference data

Business records are not solution metadata. Your app may need categories, settings or other reference rows to work, but their identities often differ between environments, a rerun can duplicate records, and removing a row from source can erase values users maintain in production. Configuration data combines the risks of moving data with the risks of a schema release.

**Version only application-owned configuration.** Choose tables, columns and filters explicitly. Keep small, structured reference data with the application; leave large, continuous, transactional or customer-owned data in an integration process with its own owner and monitoring. An export is not an environment backup and will not restore one.

**Use natural keys and explicit matching.** Match records with stable business keys rather than primary keys, which can be different GUIDs in each environment. Declare fallback matching and columns to ignore or leave unchanged, order dependencies before dependents, and omit a cyclic lookup on the first pass so it can be set after related rows exist.

**Declare removal behaviour.** Decide per data set whether removing a record from source does nothing, deactivates it or deletes it. Test repeated runs and state transitions in a non-production environment; lookup relationships can cascade, and a delete you did not intend can travel further than you think.

**Keep secrets and environment values out of data.** Supply URLs, connection IDs and credentials from deployment settings, not exported records. Review generated diffs in pull requests and limit access to repository history where exported configuration lives; exported JSON is repository content, and it must not contain customer data, personal information, passwords or tokens.

**Choose the mechanism by shape.** Declarative data fits small repeatable reference sets. An imperative hook fits one-time transformations or schema transitions. External extract, transform and load (ETL) fits volume, history, scheduling and integrations. [Data movement, migration and reconciliation](data-migration-and-reconciliation.md) compares them in detail.

## Assets and deployment hooks

Assets carry the files a deployment needs beyond solution packages. They include hook scripts, templates, mapping files, infrastructure modules, portal configuration and SharePoint PnP templates. Paths are copied verbatim into the build artefact at repository-relative locations. Risky Terraform state, variable and credential filenames are filtered when Terraform modules are configured, but filtering is not secret detection. Review assets like code, keep credentials out of them, restrict write access and assign each asset an owner, test approach and recovery responsibility.

Hooks are custom extension points that run at fixed moments in export, build or deployment. They handle work a solution import cannot express: transformations, migrations, computed values, external calls or verification. Their arbitrary logic is both their value and why they need review, packaging and failure handling. Listing a hook script does not copy it into the artefact; every script and supporting file must be packaged through assets or a data folder. Because hooks run with pipeline and deployment credentials, a hook change alters deployment behaviour and needs review. Deployment hooks also run during build deployment validation, validation deployments, import and retried deployments; a failed hook can leave partial changes, with no general automatic rollback.

[Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) covers lifecycle points, packaging, target awareness, retry and failure safety, testing and recovery. Start there for detailed hook design.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse treats the release as a composite artefact and makes several non-solution concerns first-class configuration in `alm-config.psd1`:

- **Configuration data through `data`.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders. DEPLOY, IMPORT and build deployment validation apply records in configured order after customisations are published, process deletion markers in reverse order, then run `postDeploy`. Entries support column selection, filters, FetchXML, `idProperties` natural keys, `matchOn` fallbacks, ignore and no-update columns, deletion options (`delete`, `deactivate`, `none` or a scriptblock), dependency-aware parallel jobs and `dataJobs.maxParallel`. The setting is for application-owned configuration, not an environment backup or general migration service. Guided setup can configure data entries or convert a CMT schema without creating record files.
- **Assets through `assets`.** Paths are relative to the repository root and retain that layout inside the artefact; every listed path must exist or the build fails. Folders configured in `data` are packaged automatically. Keep hook scripts and supporting files in `assets` or a `data` folder, and exclude credentials, Terraform variable files and saved plans.
- **Hooks through `hooks`.** PowerShell hooks run at fixed stages including `postExportSolution`, `preBuild`, `postBuild`, `preDeploy`, `dataMigrations` and `postDeploy`. Export hooks run from the source checkout; deployment hooks run from the immutable artefact with target connection, environment variables, PAC context and, where supported, Azure context. Because deployment hooks also run during BUILD validation, IMPORT and retries, each hook must be repeatable, target-aware and fail loudly. An artefact embeds its scripts, so a hook change needs a new BUILD. See [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and the [`hooks` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#hooks).
- **Script dependencies through `scriptDependencies`.** Extra PowerShell modules that scripts and hooks need are declared with version specifications and installed with the build. BUILD records the exact loaded module versions and installed PAC version in `scriptDependencies.lock.json`, and deployment reads that lock instead of resolving floating versions again. Omit a key to inherit the shared default and review dependency changes like code; see [configure runtime and dependency versions in guided setup](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) and [dependencies and pinning](dependencies-and-pinning.md). Pinning earns its keep here: hook code executes with deployment credentials, so a floating module version is unreviewed code entering the release path.

Component mappings and configured modules cover adjacent assets such as plug-in packages, web resources, Code Apps, Bicep or Terraform modules, classic Power Pages sites and SharePoint PnP templates. Environment Analysis (**PREVIEW**) adds a read-only comparison before deployment, reporting drift without running hooks or changing the target. For configuration data it reports identifiers and changed columns rather than values; for hook files it compares content but marks effects unassessed. Treat it as a pointer, not a full data diff, and verify important findings in the target.

It does not replace ETL, master data management or end-to-end tests. Hooks are trusted PowerShell that you own, and large or regulated movements should stay with dedicated tooling. For configuration keys and operations, see [version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/), [configuration data](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data), [assets](https://alm4dataverse.github.io/stable/config/alm-config/#assets), [configure deployment assets and hooks](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/), [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative configuration data for small, structured rows, a hook only for release-specific logic, and external integration for large or continuous movement.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route this guide uses and recommends for configuration data, assets and hooks. Custom routes are compared here on provider primitives and the packaging, ordering, repeatability, identity and evidence you would build to match. See [tools and building blocks](tools-and-building-blocks.md).

### Custom Azure DevOps pipeline

Azure Pipelines natively supplies numbered artefacts, ordered steps, environments with approvals and checks, exclusive locks, variable groups, service connections and task pinning, alongside Power Platform Build Tools and `pac` for solution, data and checker operations. It does not provide a per-solution declarative data contract tied to build identity and solution order, a packaged hook lifecycle or version-locked script dependencies. To match ALM4Dataverse you would build and maintain templates that package configuration data, hook scripts and other non-solution files in the release artefact so deployment uses the reviewed copy rather than the working tree; replicate configured data entries with column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and no-update columns and deletion options; order steps after solution import for data such as `PowerPlatformImportData@2` or `pac data import` with a Configuration Migration Tool schema plus infrastructure, portals and hooks; make reruns idempotent and process removals in reverse order before post-deployment work; give hooks timeouts, logging and completion checks; run `dataMigrations` or schema-compatibility hooks only when you control that ordering; and pin and lock script modules. You would also own setup tooling, schema diff review, concurrency protection, keeping production data out of Git, and evidence of row counts, schema version and environment.

### Custom GitHub Actions workflow

GitHub Actions natively supplies workflows, composite actions, rulesets, protected environments, environment-scoped variables and secrets, OIDC federation, run artefacts or Releases, and run history, alongside `microsoft/powerplatform-actions` and `pac` for solution, data and portal operations. It also lacks a per-solution declarative data contract linked to build identity and solution order, a native hook model and locked script dependencies. To match ALM4Dataverse you would build and maintain workflows that carry data packages, hook scripts, infrastructure modules and portal files in the release artefact with the solution zips so deployment uses the reviewed copy rather than the working tree; support natural keys, matching, deletion options and reverse-order removals; order data, infrastructure, PnP, Power Pages and hook steps after `import-solution@v1` and `upgrade-solution@v1` where needed using actions such as `import-data@v1` with a Configuration Migration Tool schema or reviewed scripts; make hooks idempotent, target-aware and retry-safe with clear failure messages, timeouts and completion checks; log counts or checksums rather than secrets or personal data in the run summary; and rehearse repeated runs against a non-production environment. You would also own setup tooling, schema diff review, plan-aware approvals and maintenance of workflows and scripts.

## References and implementation resources

### Configuration and reference data

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [create a schema](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) — schema, export, import, logging and limitations.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) and [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — where configuration and test data fit in ALM and the `pac data` commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) and [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/) — throttling behaviour for data loaders and the PowerShell module used by ALM4Dataverse for record export and upsert; pin its version in `scriptDependencies` (4.0.0 and later supports PowerShell 7.4–7.7).

### Assets, hooks and script dependencies

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), the [solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and the [admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — operations scripts, assets and hooks may invoke.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and the [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — provider tasks and actions around custom script steps.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [advanced data import and export with hooks](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/) — ALM4Dataverse hook stages, script contracts, artefact layout and worked examples.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) — `data`, `assets`, `hooks`, `scriptDependencies` and related keys.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse leaves to your team.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Principles and assessment](principles.md)
- [Environment topology](environment-topology.md)
- [Repository structure](repository-structure.md)
- [Builds and release artefacts](build-process.md)
- [Managing release artefacts](artifact-management.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Data movement, migration and reconciliation](data-migration-and-reconciliation.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Components and platforms](components-and-platforms.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Recovery](recovery.md)
