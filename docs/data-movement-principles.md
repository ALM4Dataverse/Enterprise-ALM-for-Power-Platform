---
description: "Principles for moving Dataverse data and deployment assets safely: declarative versus imperative choices, ordering, retries, privacy and ownership."
---

# Moving data and assets safely in ALM

Once a release has to carry more than solution metadata, the hard questions start. Should this reference row be declarative or a script? What happens if the job times out halfway through? Who owns the exported JSON, the hook script, and the Terraform state that now sit in your repository?

This page sets out the rules that make data movement and asset deployment safe, whichever tool you use. If you're still deciding what belongs in your package, start with [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md). If you want the approach-by-approach comparison and the detailed ALM4Dataverse mapping, read [comparing ALM approaches for data, assets, and hooks](data-assets-approaches.md).

## Principles for moving data and assets safely

**Separate schema releases from data movement.** Schema changes belong in solutions. Reference data that the schema depends on belongs in the same artefact or a closely coordinated one, applied after customisations are published. Large or changing business data belongs in a migration or integration process with its own owner and cadence.

**Select records deliberately.** Exported configuration becomes repository content and outlives deployment logs. Choose tables and columns explicitly, filter to rows the application owns, and review generated files in pull requests. Don't treat an export as an environment backup. Never commit customer data, passwords, tokens, or unnecessary personal data; see [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/).

**Prefer declarative definitions when they fit.** Declarative configuration relies on repeatable upserts with explicit matching keys. Imperative scripts fit conditional logic, transformations, cross-system calls, or schema transitions. External extract, transform, and load (ETL) processes fit volume, history, scheduling, and integration outside Dataverse. Figure 1 shows the decision path.

**Make every step repeatable and ordered.** Deployments get retried after timeouts, replayed after partial failures, and run during build validation and promotion. Creating rows without matching existing ones duplicates data on a second run. Lookup targets must exist before dependents, and deletions generally run in reverse order because cascading deletes can remove data that other steps need.

**Keep environment-specific values outside the artefact.** Target URLs, connection IDs, tenant identifiers, and secrets are supplied at runtime by the CI platform. That keeps packages reproducible and stops development values reaching production.

## Declarative, imperative, or external ETL

![Routing content into Dataverse solutions, declarative configuration export, imperative scripts or release hooks, or external ETL, with coordinated deployment and target verification](assets/diagrams/data-asset-routing.svg)

*Figure 1. Classify content by shape and lifecycle before choosing declarative configuration, imperative scripting, or an external data process.*

| Aspect | Declarative configuration data | Imperative script or hook | External ETL or integration |
| --- | --- | --- | --- |
| Best for | Small structured configuration and reference rows with stable keys | Transformations, conditionals, schema transitions, custom APIs | Volume, recurring sync, master data, history |
| Review | Record-level diffs are visible | Logic is reviewable; data changes are not obvious | Process code is reviewable; runtime data stays outside the repository |
| Idempotency | Matching keys and upserts | Author must design and test it | Depends on integration keys |
| Failure handling | Job failure stops deployment; rerun after checking state | Author must fail loudly | Platform checkpoints and dead-letter handling |
| Ordering | Configured or inferred; deletions reversed | Explicit in the script | Managed by the integration workflow |
| Fit boundary | Small rows the app needs | Release-specific transitions and custom work | Continuous data, migrations, warehouse loads |

The boundary isn't absolute. A team might use declarative configuration for settings, a hook for a one-time migration, and external ETL for daily synchronisation. Declarative approaches still need identity design. Primary keys often differ between environments, especially for records such as teams tied to business units. Natural keys let a target record be matched and updated rather than recreated; where lookups form a cycle, omit one lookup on the first pass and set it after the related rows exist. The `data` setting supports these through `idProperties`, `matchOn`, `ignoreProperties`, and deletion markers; see [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/#use-natural-keys).

## Ordering, idempotency, and retry safety

Ordering mistakes commonly cause deployments that succeed halfway and then fail. A safe sequence is:

1. Confirm target identity, permissions, and environment settings.
2. Apply infrastructure and prerequisites that solutions or data depend on.
3. Import or upgrade solutions in dependency order.
4. Run schema-transition migrations after the solution upgrade applies and while old and new schema coexist: expand additively, backfill idempotently, verify, then remove old schema in a later release. Keep migration hooks target-aware and safe to rerun; see [changing schema during an upgrade](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).
5. Publish customisations and activate processes.
6. Apply configuration data in dependency order, process removals in reverse order, then run post-deployment logic and verification.

Retry safety asks what happens if a step runs twice or stops between steps. Upserts should match the same logical records without duplication; deletes should tolerate an absent row; scripts should check for completed work and fail on unexpected state. A timeout doesn't prove the server stopped: an asynchronous import or long data operation may still be running. Confirm target state before retrying; see [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [Approvals and recovery](approvals-recovery.md).

Removing a row from a source query is a data change that can erase user-maintained production values. Ignore removals, deactivate records, delete them, or run custom logic only after testing repeated runs and state transitions in a non-production environment.

> [!WARNING]
> **Removing rows is a production data change.** Ignore removals, deactivate records or delete
> only after testing repeated runs and state transitions in a non-production environment. A
> timeout does not prove the server stopped.

## Privacy, secrets, and ownership

Configuration data is still data. Before exporting a table, decide who owns it, why each column is needed, whether it contains personal information, and how long it stays in repository history. Prefer synthetic or reserved values in tests and examples.

Assets are executable deployment content. Hook scripts, templates, and portal files can change environments using pipeline credentials. Restrict write access, review changes like code, pin dependencies, and keep credentials out of assets. Exported JSON, Terraform state, variable files, and build output can contain sensitive values; filename filters aren't a substitute for keeping secrets out of the repository. Assign each data set, module, template, and hook an owner, test approach, and recovery responsibility.

> [!IMPORTANT]
> **Assets and exported data carry risk.** Review hooks, templates and portal files like code,
> keep credentials out of them, and assign an owner, test approach and recovery
> responsibility to each data set and asset.

## How common approaches handle safe movement

Approaches differ less in what's technically possible than in what they enforce for you, how they extend, and who owns the result. Here's how the main options line up on safe data and asset movement.

| Approach | What helps you move data and assets safely | Main boundary |
| --- | --- | --- |
| Manual portal operations and scripts | Low setup cost; visible steps; good for exploration | Operator memory decides ordering and idempotency; secrets and data can end up on desktops; no reliable evidence |
| Configuration Migration Tool (CMT) and `pac data` | Schema-based export and import for configuration and test data | Interactive or manually scripted; not designed for large volumes or continuous integration; `pac data` is available only in the .NET Full Framework CLI |
| Git integration and Power Platform Pipelines | Solution versioning, target setting validation, approvals, delegated deployment and gated extensions | Table data and arbitrary assets are outside solution packages and need a separate process; extensions use Power Automate flows, need a custom pipelines host, and can't be used for personal pipelines |
| Custom Azure DevOps or GitHub pipelines | Full control over packaging, data, infrastructure, ordering, gates and evidence; access to CMT, `pac data`, Dataverse APIs, Bicep or Terraform and PnP templates | You design, secure, test and maintain retry-safe logic, identities, secret delivery, version pinning and drift monitoring; a maintained script set is an asset, and undocumented one-off scripts become a liability |
| External ETL and integration platforms | Volume, history, scheduling, recurring sync, master data and integrations outside Dataverse with their own owner and monitoring | Not a deployment hook; release coordination with schema changes still has to be designed |

Fit boundaries matter. Heavy transactional data or near-real-time integration belongs in an integration platform, not a deployment hook. Teams without appetite for pipeline code or PowerShell may prefer a narrower platform feature. Portals or Azure infrastructure with independent lifecycles may deserve separate pipelines and gates.

Hybrid patterns are common: Pipelines in Power Platform for solution promotion with a custom pipeline for Azure resources, or `data` for release configuration with separate ETL for business data. Every item needs one owner, one source of truth, and a defined order relative to its dependencies. For the full comparison by approach, see [comparing ALM approaches for data, assets, and hooks](data-assets-approaches.md).

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse treats the release as a composite artefact and makes several non-solution concerns first-class configuration in `alm-config.psd1`. Detailed rules live in the linked guides; this section maps the framework to the principles above.

**Configuration data through the `data` setting.** EXPORT writes selected records to JSON folders after solutions are exported and versioned. BUILD validates entries and packages existing folders. DEPLOY, IMPORT, and build deployment validation apply records in configured order after customisations are published, process deletion markers in reverse order, then run `postDeploy`. Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and no-update columns, deletion options, and dependency-aware parallel jobs. The documentation warns that this isn't an environment backup or general migration service and that exported records become repository content. See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Configuration data](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data), and [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/), which can convert a CMT schema into `data` entries without importing packages or creating record files.

**Assets copied into the artefact.** Paths in `assets` are copied verbatim into the build artefact at repository-relative locations, carrying hook scripts, templates, and other files deployment needs. Risky Terraform state, variable, and credential filenames are filtered, but filtering doesn't detect arbitrary secrets; BUILD also refuses staging trees with symbolic links or Terraform state. Deployment hooks must be packaged in `assets` or a `data` folder because listing a hook doesn't copy its script. See [Assets](https://alm4dataverse.github.io/stable/config/alm-config/#assets), [Configure deployment assets and hooks](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/), and [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout).

**Read-only comparison before deployment.** PREVIEW: Environment Analysis compares a target with the last deployed build and the proposed build. For configuration data it reports identifiers and changed columns, not other values; for hook files it compares content but never runs hooks and marks effects unassessed. SharePoint contents and some portal values are also not assessed. Treat the report as evidence, not a simulation; see [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

**What remains outside.** ALM4Dataverse doesn't replace ETL, master data management, or end-to-end tests. Hooks are trusted PowerShell that you own. Large or regulated data movements should stay with dedicated tooling unless `data` or a narrow hook genuinely fits.

> [!TIP]
> **Use the simplest mechanism that fits.** Use declarative configuration data for small,
> structured rows, a hook only for release-specific logic, and external integration for
> large or continuous movement.

</aside>

## References and custom-pipeline building blocks

- [Move configuration data across environments with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — schema, export, import, logging, and limitation model.
- [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) — schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) — where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) — `pac data export`, `pac data import`, bulk delete, and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) — programmatic record access for custom scripts and hooks.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) — throttling behaviour for data loaders.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) — open-source PowerShell module used by ALM4Dataverse hooks for record export and upsert.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview), and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) — infrastructure as code and remote state.
- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html), and [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html) — capturing and applying SharePoint templates.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — built-in deployment and gated extension boundaries.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider tasks and actions for custom pipelines.
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) and [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse rules for `data`, hooks and artefact layout.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — configuration keys, deployment sequence, retry and recovery guidance.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Comparing ALM approaches for data, assets, and hooks](data-assets-approaches.md)
- [Configuration and reference data in ALM](artifacts/configuration-reference-data.md)
- [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/)
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
