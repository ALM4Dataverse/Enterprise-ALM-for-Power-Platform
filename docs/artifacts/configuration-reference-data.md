---
description: "How to select, version, match, order and safely remove Dataverse configuration and reference data through a deliberate, portable ALM contract."
---

# Configuration and reference data in ALM

Business records aren't solution metadata. Your app may need categories, settings,
templates or other reference rows to work, but their identities often differ between
environments, a rerun can duplicate records and removing a row from source can erase
values users maintain in production. Configuration data needs a narrow, deliberate data
contract, because it combines the usual risks of moving data with the risks of a schema release.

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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

    Configured `data` entries are part of the release artefact. EXPORT writes selected records
    to JSON folders after solutions are exported and versioned. BUILD validates entries and
    packages existing folders. DEPLOY, IMPORT and build deployment validation apply records in
    configured order after customisations are published, process removal markers in reverse
    order, then run `postDeploy`. Data therefore lands after the schema is in place, and
    removals run in reverse so cascading deletes don't remove rows later steps need.

    Entries support column selection, filters, FetchXML, natural keys, `matchOn` fallbacks,
    ignore and no-update columns, deletion options and dependency-aware parallel jobs. The
    setting is for application-owned configuration, not an environment backup or general
    migration service. Guided setup can configure data entries or convert a CMT schema without
    creating record files. Environment Analysis compares a target with the deployed and
    proposed builds and reports identifiers and changed columns, not all values — so treat it
    as a pointer to what changed, not a full data diff.

    See [Version configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/),
    [Configure data in guided setup](https://alm4dataverse.github.io/stable/setup/data-configuration/),
    [Configuration data reference](https://alm4dataverse.github.io/stable/config/alm-config/#configuration-data) and
    [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Package the Configuration Migration Tool schema and data separately from the solution, upload them with the release artefact, and import with `PowerPlatformImportData@2` or `pac data import` after the schema solution is deployed. Use natural keys and upsert settings so a rerun updates rather than duplicates rows.

    Use PowerShell or REST steps for small deletes or transformations, with explicit checks for completion and row counts. Don't commit real customer data; use synthetic or reserved example data in schemas. Record the imported record counts, schema version and environment in the deployment evidence.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Keep the Configuration Migration Tool schema and data in the repository or release artefact and import it with `import-data@v1` or `pac data import` in a deployment job after solution import. Use `export-data@v1` or `pac data export` in development or export workflows to capture changes, and review schema diffs in pull requests.

    Make imports idempotent with stable keys and upsert configuration, keep production data out of Git, and store evidence such as row counts and schema version in the run summary. Scope data jobs to the target environment and use a concurrency lock so two imports don't race.

## References and implementation resources

- [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) - CMT schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) - where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) - `pac data export`, `pac data import`, bulk delete and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic record access for custom scripts.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) - throttling behaviour for data loaders.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) - open-source PowerShell module used by ALM4Dataverse for record export and upsert.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Testing and validation](../testing-validation.md)
