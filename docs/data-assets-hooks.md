---
description: "Learn how to version and deploy Dataverse configuration data, attachments, custom assets, hooks, Azure resources, and SharePoint templates in ALM."
---

# Dataverse configuration data, assets, and hooks in ALM

A Dataverse solution carries tables, columns, forms, apps, flows, web resources, and plug-ins, but it rarely carries everything an application needs to run. Queues, service-level agreements, reference rows, templates, attachments, portal configuration, Azure resources, SharePoint site content, and helper scripts often live outside solution packages. They still must reach each environment in the right order, with the right values, and without exposing secrets or customer data.

That gap is where releases fail quietly: a solution imports cleanly, yet the app is unusable because a referenced row is missing or a post-deployment script ran twice and created duplicates. This page explains how configuration data, assets, and hooks fit into application lifecycle management (ALM), how to choose a mechanism, and how common approaches compare; exact keys live in the linked reference and task guides.

## Why solutions are not the whole release

Solutions are the main unit of Dataverse customizations: versioned, layered, and promoted as managed packages. That model deliberately focuses on customization metadata. It does not version arbitrary table rows, binary attachments, classic Power Pages files, Azure infrastructure, or SharePoint artifacts. Those items differ from solution components in four ways:

- **They are data, not metadata.** Records have identities that may differ between environments, plus creation, update, deletion, and privacy lifecycles.
- **They may be large or mutable.** Business transactions and attachments grow continuously and are poor candidates for a release artifact.
- **They need external tools and credentials.** Azure deployment uses Azure Resource Manager, SharePoint provisioning uses PnP templates, and classic Power Pages uses Power Platform CLI (PAC CLI).
- **They can be imperative.** Moves often need transformations, identifier mapping, or a migration while old and new schema coexist.

A release is therefore a **composite package**: solutions plus configuration data, assets, scripts, and adapters tied to one build identity. Figure 1 shows that anatomy. [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) documents the concrete layout used by ALM4Dataverse, and the [build-and-artifacts guide](build-and-artifacts.md) covers artifact design more generally.

![Release package anatomy showing solutions alongside configuration data, assets, hooks, scripts, and dependency locks](assets/diagrams/release-package-anatomy.svg)

*Figure 1. A release package combines solution binaries with the data definitions, assets, scripts, and hooks needed to make the solution operable in a target environment.*

## What belongs in a release package

Classifying content correctly prevents brittle pipelines and hidden manual steps.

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
| SharePoint templates and site artifacts | No | PnP provisioning templates or dedicated SharePoint tooling | Permissions, site URLs, idempotency |
| Hook scripts, templates, mappings, helper files | No | Copied verbatim into the artifact as assets | Must be packaged; executable content |
| Secrets and environment-specific connection values | Never | CI secret stores and environment settings | Exposure in logs and artifacts |

> [!IMPORTANT]
> Classification also determines deployment order. A solution can depend on another solution, and configuration data can reference rows created by an earlier data job.

## Manage each artifact deliberately

Classifying content for a release package is the first step. Each artifact also has its own change cadence, ownership and failure modes. The sections below describe the main artifacts a Power Platform team manages, common challenges and techniques that apply whether you use built-in capabilities, custom pipelines or a framework.

### Solutions and packages

**Challenge.** A solution mixes schema, UI, automation and code into one versioned unit. Its import action depends on what is already installed, layering can conflict with unmanaged customizations, and a version bump can hide changes that should have been a separate release or migration.

**Technique.** Keep unpacked source reviewable, use one publisher and clear solution boundaries, and build managed packages for downstream targets. Record build identity separately from solution version, keep solutions in dependency order and test install, update and upgrade paths. See [Managing the solution artifact](environments-and-solutions.md#managing-the-solution-artifact) and [Dependencies, versioning and quality checks](environments-and-solutions.md#dependencies-versioning-and-quality-checks).

### Plug-ins, custom controls and managed identities

**Challenge.** Compiled components bring language toolchains, signing, package format choices and registration metadata. A plug-in that calls Azure resources may also need a Dataverse managed identity whose application and tenant IDs differ by environment.

**Technique.** Build assemblies and plug-in packages from pinned repository source, commit source and lockfiles rather than `bin/` or `obj/`, and map only the required build output into the solution. Sign where required and verify the signed package in a disposable environment. For managed identities, keep the solution record and component binding versioned while supplying environment-specific application IDs, certificates and Azure permissions at deployment. Rotate and revoke credentials deliberately; see [Managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/) for one implementation's setup pattern and [Security, governance and operations](security-governance.md) for identity boundaries.

### Web resources and bundled front-end assets

**Challenge.** Web resources are often generated from many source files, then bundled and minified. The repository can drift from what is packaged, bundles can depend on unpinned Node packages, and hard-coded URLs or keys can leak environment assumptions into code.

**Technique.** Keep the source project and lockfile in Git, build the bundle during the build stage from pinned dependencies, and map the deterministic output or grouped web-resource folders into the solution. Review source diffs rather than only generated files, exclude `node_modules` unless intentional, and pass environment-specific endpoints at runtime through configuration rather than baking them into the bundle.

### Code Apps

**Challenge.** A Code App combines a front-end project with Power Platform metadata and may be packaged inside a solution or pushed after import. Build output, environment APIs and publish order can differ from ordinary web resources.

**Technique.** Keep the app project in source control with a lockfile, build it in the pipeline and choose one publishing method per release: patch the built app into the solution package before import, or push it after solution import and publishing. Treat the strategy as part of the release contract, avoid hand-editing deployed build output, supply environment endpoints through runtime configuration, and include a post-deployment smoke test.

### Power Pages sites

**Challenge.** Classic Power Pages configuration lives largely outside the Dataverse solution and needs environment-specific site settings, deployment profiles and careful handling of deleted components. Code sites add a Node build and a separate upload step. Both can hold secrets, site URLs and customer-visible content.

**Technique.** Keep downloaded site source and configuration in Git, use per-environment profiles for values that vary by target, and review deletion manifests before enabling destructive changes. Keep secrets out of site configuration and source; prefer runtime values for code sites. Build with pinned tooling, upload only after the target is ready, and verify pages, permissions and web roles after deployment. Record which profile applied to which environment as release evidence.

### Azure infrastructure and SharePoint templates

**Challenge.** Infrastructure and SharePoint artifacts are not installed by solution import. Terraform state, environment-specific parameters, Azure permissions and site URLs need separate ownership, and an infrastructure change can outlive a failed release because it is not rolled back with the solution.

**Technique.** Keep Bicep or Terraform source and SharePoint PnP templates in version control, exclude Terraform state and plans from source and artifacts, pin CLI and provider versions, and deploy with a least-privilege federated or managed identity. Validate plans and templates in a non-production target first, make them idempotent, and order them relative to solution import: prerequisites before, dependent post-deployment work after. Keep remote state and recovery ownership explicit.

### Configuration and reference data

**Challenge.** Business records are not metadata. Their identities often differ between environments, exports can leak personal or sensitive data, a rerun can duplicate rows and removing a row can erase values users maintain in production.

**Technique.** Version only small, application-owned configuration rows with deliberate column selection and filtering. Match records with natural keys, declare explicit delete or deactivate behavior, order dependencies before dependents and test repeated runs. Keep large, continuous or transactional data in an integration process with its own owner and monitoring; see [Declarative, imperative, or external ETL](#declarative-imperative-or-external-etl).

### Environment settings, connections and secrets

**Challenge.** Environment URLs, connection IDs, environment variable values, client secrets and process-owner accounts differ per target. Deployment settings files are plaintext, connections are usually created interactively, and a missing key can fail midway through a deployment.

**Technique.** Keep definitions, schemas and defaults in source, and supply values from provider environment settings and secret stores at deployment time. Validate every required value and identity before importing, prefer workload identity federation or managed identities, and document which connections and app users remain manual prerequisites. Record ownership and expiry for anything that still needs rotation; see [Deployment settings, connections and identities](deployment-settings.md).

### Security roles, teams and assignments

**Challenge.** Role and column-profile definitions can ship in a solution, but the principals who receive them do not. User and team IDs differ across environments, role assignments are additive, and default teams are tied to business units.

**Technique.** Ship security definitions as managed components and apply environment-specific assignments as an explicit, idempotent step after deployment. Prefer Entra security groups for stable membership, avoid broad roles such as System Administrator for deployment identities, and avoid creating or modifying system-managed default teams. Review effective permissions and verify that service accounts and process owners have only what their work requires; see [Security, governance and operations](security-governance.md).

### Deployment hooks and scripts

**Challenge.** Hooks run arbitrary code with deployment credentials. They can be non-idempotent, depend on local files, mutate a validation environment, run in an unexpected order or log sensitive values. A timeout can leave work running after the job reports failure.

**Technique.** Reserve hooks for logic that declarative settings and data cannot express. Package hook scripts in the immutable artifact rather than referencing external paths, make them target-aware and safe to repeat, fail loudly on unexpected state and log identifiers without secrets. Test hooks in disposable validation environments and remember that deployment validation runs them too. Keep migration hooks aligned with staged upgrade ordering and record what they changed; see [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) and [Ordering, idempotency, and retry safety](#ordering-idempotency-and-retry-safety).

### Release artifacts, manifests and evidence

**Challenge.** Build outputs expire, tags and pointers can be moved or outlive the package they reference, and logs or artifacts can contain secrets or personal data. A successful deployment record can be mistaken for proof that the application works.

**Technique.** Publish one immutable artifact per build with a manifest of source commit, run identity, pinned tool versions and checksums. Promote by exact build identity rather than branch or latest pointer, keep release tags append-only, and align retention with approval, audit and recovery windows. Retain evidence needed to explain what reached which environment, protect it like production content and pair it with smoke tests and acceptance evidence; see [Builds and artifacts](build-and-artifacts.md) and [Testing and validation](testing-validation.md).

> [!TIP]
> **Choose the mechanism per artifact, not per pipeline.** Solutions, data, infrastructure, hooks and evidence have different lifecycles. Give each artifact one clear owner, one source of truth, one deployment order and one verification step, then compose those steps into the release path.

## Principles for moving data and assets safely

**Separate schema releases from data movement.** Schema changes belong in solutions. Reference data the schema depends on belongs in the same artifact or a closely coordinated one, applied after customizations are published. Large or changing business data belongs in a migration or integration process with its own owner and cadence.

**Select records deliberately.** Exported configuration becomes repository content and outlives deployment logs. Choose tables and columns explicitly, filter to rows the application owns, and review generated files in pull requests. Do not treat export as an environment backup. Never commit customer data, passwords, tokens, or unnecessary personal data; see [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/).

**Prefer declarative definitions when they fit.** Declarative configuration relies on repeatable upserts with explicit matching keys. Imperative scripts fit conditional logic, transformations, cross-system calls, or schema transitions. External extract, transform, and load (ETL) processes fit volume, history, scheduling, and integration outside Dataverse. Figure 2 shows the decision path.

**Make every step repeatable and ordered.** Deployments are retried after timeouts, replayed after partial failures, and run during build validation and promotion. Creating without matching existing rows duplicates data on a second run. Lookup targets must exist before dependents, and deletions generally run in reverse order because cascading deletes can remove data that other steps need.

**Keep environment-specific values outside the artifact.** Target URLs, connection IDs, tenant identifiers, and secrets are supplied at runtime by the CI platform, keeping packages reproducible and preventing development values reaching production.

### Declarative, imperative, or external ETL

![Routing content into Dataverse solutions, declarative configuration export, imperative scripts or release hooks, or external ETL, with coordinated deployment and target verification](assets/diagrams/data-asset-routing.svg)

*Figure 2. Classify content by shape and lifecycle before choosing declarative configuration, imperative scripting, or an external data process.*

| Aspect | Declarative configuration data | Imperative script or hook | External ETL or integration |
| --- | --- | --- | --- |
| Best for | Small structured configuration and reference rows with stable keys | Transformations, conditionals, schema transitions, custom APIs | Volume, recurring sync, master data, history |
| Review | Record-level diffs are visible | Logic is reviewable; data changes are not obvious | Process code is reviewable; runtime data stays outside the repository |
| Idempotency | Matching keys and upserts | Author must design and test it | Depends on integration keys |
| Failure handling | Job failure stops deployment; rerun after checking state | Author must fail loudly | Platform checkpoints and dead-letter handling |
| Ordering | Configured or inferred; deletions reversed | Explicit in the script | Managed by the integration workflow |
| Fit boundary | Small rows the app needs | Release-specific transitions and custom work | Continuous data, migrations, warehouse loads |

The boundary is not absolute: a team may use declarative configuration for settings, a hook for a one-time migration, and external ETL for daily synchronization. Declarative approaches still need identity design. Primary keys often differ between environments, especially for records such as teams tied to business units. Natural keys let a target record be matched and updated rather than recreated; where lookups form a cycle, omit one lookup on the first pass and set it after the related rows exist. The `data` setting supports these through `idProperties`, `matchOn`, `ignoreProperties`, and deletion markers; see [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/#use-natural-keys).

### Ordering, idempotency, and retry safety

Ordering mistakes commonly cause deployments that succeed halfway and then fail. A safe sequence is:

1. Confirm target identity, permissions, and environment settings.
2. Apply infrastructure and prerequisites that solutions or data depend on.
3. Import or upgrade solutions in dependency order.
4. Run migrations that need both old and new schema while both are available.
5. Publish customizations and activate processes.
6. Apply configuration data in dependency order, process removals in reverse order, then run post-deployment logic and verification.

Retry safety asks what happens if a step runs twice or stops between steps. Upserts should match the same logical records without duplication; deletes should tolerate an absent row; scripts should check for completed work and fail on unexpected state. A timeout does not prove the server stopped: an asynchronous import or long data operation may still be running. Confirm target state before retrying; see [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [Approvals and recovery](approvals-recovery.md).

Removing a row from a source query is a data change that can erase user-maintained production values. Ignore removals, deactivate records, delete them, or run custom logic only after testing repeated runs and state transitions in a non-production environment.

> [!WARNING]
> **Removing rows is a production data change.** Ignore removals, deactivate records or delete
> only after testing repeated runs and state transitions in a non-production environment. A
> timeout does not prove the server stopped.

### Privacy, secrets, and ownership

Configuration data is still data. Before exporting a table, decide who owns it, why each column is needed, whether it contains personal information, and how long it stays in repository history. Prefer synthetic or reserved values in tests and examples.

Assets are executable deployment content. Hook scripts, templates, and portal files can change environments using pipeline credentials. Restrict write access, review changes like code, pin dependencies, and keep credentials out of assets. Exported JSON, Terraform state, variable files, and build output can contain sensitive values; filename filters are not a substitute for keeping secrets out of the repository. Assign each data set, module, template, and hook an owner, test approach, and recovery responsibility.

> [!IMPORTANT]
> **Assets and exported data carry risk.** Review hooks, templates and portal files like code,
> keep credentials out of them, and assign an owner, test approach and recovery
> responsibility to each data set and asset.

## Where hooks fit in the lifecycle

A **hook** is a custom extension point that runs at a set moment in export, build, or deployment. Hooks handle work a solution import cannot express, such as generating files, transforming values, migrating data between schema versions, or running verification. Their arbitrary logic is both their value and why they are hard to validate statically.

Figure 3 shows typical hook points. Names and timing differ by tool, but the shape is consistent: extensions around export, around build, and before, during, and after deployment.

![Release path showing export, build, pre-deploy, migration, data, asset and post-deploy extension hooks alongside solution import and upgrade](assets/diagrams/hook-release-path.svg)

*Figure 3. Hook points span export, build, and deployment, with the most consequential extensions running against a target environment.*

Deployment hooks often run during real deployment, build deployment validation against a shared environment, and import back into development. A script may need to detect its target or read target-specific variables, and must assume imports can be skipped while hooks still run. Hooks should be repeatable, fail loudly on unexpected state, resolve files from the packaged artifact, and never log credentials.

Because hooks run with pipeline credentials, a hook change alters deployment behavior and needs review. A failed hook can leave partial changes, and there is no general automatic rollback.

## How common ALM approaches handle data, assets, and hooks

Approaches differ less in what is technically possible than in what they provide out of the box, how they extend, and who owns the result.

### Manual export, import, and built-in tools

Manual processes use maker portals, solution export and import, the Configuration Migration Tool for configuration data, `pac pages` for classic portals, and scripts or hand steps for the rest. CMT captures a schema and data package, and PAC CLI exposes `pac data export` and `pac data import` for the same model; the PAC documentation notes these commands target configuration data, are not suitable for large volumes, and are available only in the .NET Full Framework CLI. Manual handling is transparent and cheap to start, but depends on operator memory, does not enforce ordering or idempotency, risks exposing secrets and data on desktops, and leaves no reliable evidence. It fits occasional releases and proofs of concept, not repeatable multi-environment delivery of composite packages.

### Git integration and Power Platform Pipelines

Built-in Git integration versions solutions from a development environment into Git, and Pipelines in Power Platform promotes solutions through stages with approvals, delegated deployments, and preconfigured connections and environment variables. The overview states that pipelines deploy solutions and target configuration such as connections, connection references, and environment variables, while solutions do not contain Dataverse table data. Before deployment, pipelines validate target-related problems such as missing dependencies and invalid connection or variable values.

For data, assets, and hooks, the built-in path is intentionally narrow. Non-solution data needs a separate process. Extensibility uses gated extensions backed by Dataverse business events and Power Automate flows: pre-export, pre-approval, approval, and pre-deployment steps can run validation, adjust deployment settings, or integrate with external CI/CD tools. Extensions require a custom pipelines host and cannot be used for personal pipelines created in Power Apps. This fits organizations wanting maker-friendly solution promotion with occasional custom validation. It is not an artifact system for classic portal files, Bicep modules, PnP templates, or arbitrary assets unless you build that integration through your own flows and services.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines on Azure Pipelines or GitHub Actions using PAC CLI, Power Platform Build Tools, or GitHub Actions for Microsoft Power Platform provide full control. Teams can package solutions and assets, call CMT or `pac data`, use the Dataverse Web API or SDK from scripts, deploy Bicep or Terraform, apply PnP templates, and enforce branch policies, approvals, and retention. The trade-off is ownership: you design the artifact layout, validation route, retry-safe data logic, identities, secret delivery, version pinning, and drift monitoring. Tasks and actions reduce toil but do not remove the need to design identity, privacy, and failure behavior. A maintained script set is an asset; undocumented one-off scripts become a liability.

### Other tools and accelerators

CMT and its PowerShell module remain useful for configuration and test data, especially where schemas exist. Community tools and third-party ALM products add exporters, settings managers, and data movement features; evaluate them on maintenance, security, licensing, and exit path. The ALM Accelerator for Power Platform is deprecated, so existing use is a migration consideration rather than a target design. ALM4Dataverse is one configurable framework among these options.

## How ALM4Dataverse approaches this

ALM4Dataverse treats the release as a composite artifact and makes several non-solution concerns first-class configuration in `alm-config.psd1`. Detailed rules live in the linked guides; this summary maps the framework to the principles above.

**Configuration data through the `data` setting.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders. DEPLOY, IMPORT, and build deployment validation apply records in configured order after customizations are published, process deletion markers in reverse order, then run `postDeploy`. Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and no-update columns, deletion options, and dependency-aware parallel jobs. The documentation warns that this is not an environment backup or general migration service and that exported records become repository content. See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Configuration data](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data), and [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/), which can convert a CMT schema into `data` entries without importing packages or creating record files.

**Assets copied into the artifact.** Paths in `assets` are copied verbatim into the build artifact at repository-relative locations, carrying hook scripts, templates, and other files deployment needs. Risky Terraform state, variable, and credential filenames are filtered, but filtering does not detect arbitrary secrets; BUILD also refuses staging trees with symbolic links or Terraform state. Deployment hooks must be packaged in `assets` or a `data` folder because listing a hook does not copy its script. See [Assets](https://alm4dataverse.github.io/stable/config/alm-config/#assets), [Configure deployment assets and hooks](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/), and [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout).

**Hooks at fixed lifecycle points.** PowerShell hooks run during EXPORT, BUILD, DEPLOY, and IMPORT at points such as `postExportSolution`, `preBuild`, `postBuild`, `preDeploy`, `dataMigrations`, and `postDeploy`. Export and build hooks run from the source checkout; deployment hooks run from the artifact with target connection, environment variables, PAC context, and, where the operation and provider support it, Azure context available. Because deployment hooks also run during BUILD validation and IMPORT, they must be repeatable and target-aware. An artifact embeds its scripts, so hook changes require a new BUILD. Reserve hooks for work declarative settings cannot express. See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Hooks](https://alm4dataverse.github.io/stable/config/alm-config/#hooks), and the [advanced data hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

**Built-in support for adjacent assets.** Component mappings build plug-in packages or assemblies, bundle web resources, and include Code Apps from source; see [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/). Bicep or Terraform modules are validated by BUILD and deployed before solution imports; see [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/) and [Bicep and Terraform modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/). Classic Power Pages sites use `classicPowerPagesSites` with PAC CLI download and upload, per-environment profiles, and committed deletion manifests; see [Classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/). SharePoint PnP template sets use configured folders and site URL variables; see [SharePoint PnP templates](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/). Settings, security assignments, managed identities, and app requirements follow the sequence in [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence).

**Read-only comparison before deployment.** PREVIEW: Environment Analysis compares a target with the last deployed build and the proposed build. For configuration data it reports identifiers and changed columns, not other values; for hook files it compares content but never runs hooks and marks effects unassessed. SharePoint contents and some portal values are also not assessed. Treat the report as evidence, not a simulation; see [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

**What remains outside.** ALM4Dataverse does not replace ETL, master data management, or end-to-end tests. Hooks are trusted PowerShell that you own. Large or regulated data movements should stay with dedicated tooling unless `data` or a narrow hook genuinely fits.

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative configuration data for small,
> structured rows, a hook only for release-specific logic, and external integration for
> large or continuous movement.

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

Use these official references when implementing the pieces yourself. Each group maps to a stage or concern in the lifecycle.

### Configuration and reference data

- [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — schema, export, import, logging, and limitation model.
- [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) — schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export`, `pac data import`, bulk delete, and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — throttling behavior for data loaders.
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

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — deployment scope, managed environment requirements, and built-in validation.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — pre-export, pre-approval, approval, and pre-deployment gated extensions and business events.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) and [Create a pipeline using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — delegated identity and host governance.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions), and the [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — provider tasks and actions for custom pipelines.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [pipeline command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) — pack, import, upgrade, check, and pipeline commands.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — environment settings and secrets delivery.
- [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — deprecated guidance retained for teams migrating existing implementations.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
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
