---
description: "How to select, version, match, order and safely remove Dataverse configuration and reference data through a deliberate, portable ALM contract."
---

# Configuration and reference data in ALM

Business records aren't solution metadata. Your app may need categories, settings,
templates or other reference rows to work, but their identities often differ between
environments, a rerun can duplicate records and removing a row from source can erase
values users maintain in production. Configuration data needs a narrow, deliberate data
contract, because it combines the usual risks of moving data with the risks of a schema release.

ALM4Dataverse is the primary enterprise implementation route this book uses for configuration
and reference data. Custom Azure DevOps pipelines and custom GitHub Actions workflows are
compared later on native capability and what you would extend to match.

## Why configuration data is risky to move

Its release risks differ from schema deployment:

- **Identity differs by environment.** Primary keys and lookup targets can be different
  GUIDs, especially for records tied to business units or created independently in each
  environment.
- **Generated source is repository content.** Exported JSON persists in Git history and
  must not contain customer data, personal information, passwords or tokens.
- **Repeated runs change state.** A create-only job duplicates rows; a missing delete
  policy can leave removals applied unexpectedly; cascading deletes can remove related
  data.
- **Schema and data move together.** Reference rows may need to exist before flows or
  customisations activate, while a migration may need both old and new schema to coexist.

## Techniques that work across tools

**Version only application-owned configuration.** Choose tables, columns and filters
explicitly. Keep small, structured reference data with the application; leave large,
continuous, transactional or customer-owned data in an integration process with its own
owner and monitoring. Don't treat an export as an environment backup — it isn't one, and
it won't restore one.

**Use natural keys and explicit matching.** Match records with stable business keys rather
than primary keys. Declare fallback matching and columns to ignore or leave unchanged,
order dependencies before dependents, and omit a cyclic lookup on the first pass so it can
be set after related rows exist. If you've ever had two rows that represent the same
thing, you already know why this matters.

**Declare removal behaviour.** Decide per data set whether removing a record from source
does nothing, deactivates it or deletes it. Test repeated runs and state transitions in a
non-production environment, and remember that lookup relationships can cascade. A delete
you didn't intend can travel further than you think.

**Keep secrets and environment values out of data.** Supply URLs, connection IDs and
credentials from deployment settings, not from exported records. Review generated diffs in
pull requests and limit access to repository history where exported configuration lives.
Exported JSON is repository content, and it stays there.

**Choose the mechanism by shape.** Declarative data fits small repeatable reference sets.
An imperative hook fits one-time transformations or schema transitions. External extract,
transform and load (ETL) fits volume, history, scheduling and integrations. See the
[principles for moving data and assets safely](../data-movement-principles.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

Configured `data` entries are part of the release artefact. EXPORT writes selected records to
JSON folders after solutions are exported and versioned. BUILD validates entries and packages
existing folders. DEPLOY, IMPORT and build deployment validation apply records in configured
order after customisations are published, process removal markers in reverse order, then run
`postDeploy`. Data therefore lands after the schema is in place, and removals run in reverse
so cascading deletes don't remove rows later steps need.

Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks,
ignore and no-update columns, deletion options and dependency-aware parallel jobs. The setting
is for application-owned configuration, not an environment backup or general migration
service. Guided setup can configure data entries or convert a CMT schema without creating
record files. Environment Analysis compares a target with the deployed and proposed builds
and reports identifiers and changed columns, not all values — so treat it as a pointer to
what changed, not a full data diff.

See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/),
[Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/),
[Configuration data reference](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data) and
[Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides pipelines, environments with approvals and checks, variable groups,
service connections and pipeline artefacts. The Configuration Migration Tool supplies schema
and data packages, `PowerPlatformImportData@2` and the Power Platform CLI `pac data export` and
`pac data import` move configuration data, and the Dataverse Web API or Organization service
is available for custom script steps. Those tools move whole schemas or data sets; they don't
provide a per-solution declarative contract tied to the build artefact and solution order. To
match the ALM4Dataverse baseline you would have to build and maintain configured data entries
with column selection, filters, FetchXML, natural keys, `matchOn` fallbacks, ignore and
no-update columns and deletion options; ordering that applies records after schema publishing
and processes removals in reverse dependency order before post-deployment work; validation
during build and deployment, dependency-aware parallel import handling, idempotent reruns
with stable keys and upsert settings, and setup tooling that can configure entries or convert
a CMT schema without creating record files; a target comparison that reports identifiers and
changed columns while stating that it isn't a full data diff; and evidence of record counts,
schema version and environment. You would also own scripts or REST steps for small deletes or
transformations with completion and row-count checks, concurrency protection for data jobs,
schema diff review in pull requests, and keeping production data out of Git by using
synthetic or reserved example data.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, environments with protection rules and
reviewers (depending on plan), variables and secrets, OpenID Connect federation, artefacts and
run history. Microsoft's Power Platform Actions provide `import-data@v1` and `export-data@v1`
alongside `pac data import` and `pac data export`, with Configuration Migration Tool schemas
and packages as the underlying data primitives. It also lacks a per-solution declarative data
contract linked to build identity and solution order. To match the ALM4Dataverse baseline you
would have to build and maintain the configured data entries and their matching and deletion
options; ordered application after solution import, including reverse-order removals before
post-deployment work; build and deployment validation, dependency-aware parallel jobs and
idempotent reruns; export and import workflow orchestration, schema diff review in pull
requests, setup tooling that supports CMT schema conversion, and a comparison report limited
to identifiers and changed columns; and run-summary evidence of row counts, schema version and
environment. Imports also need stable keys, upsert configuration, scoping to the target
environment and a concurrency lock so two imports don't race, while production data stays out
of Git. You own plan-aware approvals, action pinning and maintenance of your workflows and
scripts.

## References and implementation resources

- [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) - CMT schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) - where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) - `pac data export`, `pac data import`, bulk delete and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic record access for custom scripts.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) - throttling behaviour for data loaders.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) - open-source PowerShell module used by ALM4Dataverse for record export and upsert.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Testing and validation](../testing-validation.md)
