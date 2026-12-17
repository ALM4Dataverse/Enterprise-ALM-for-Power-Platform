---
description: "How to select, version, match, order and safely remove Dataverse configuration and reference data through a deliberate, portable ALM contract."
---

# Configuration and reference data in ALM

Business records aren't solution metadata. Your app may need categories, settings,
templates or other reference rows to work, but their identities often differ between
environments, a rerun can duplicate records and removing a row from source can erase
values users maintain in production. Configuration data needs a narrow, deliberate data
contract. It's still data, with all the care that implies.

## Why configuration data is risky to move

Configuration data is still data. Its release risks differ from schema deployment:

- **Identity differs by environment.** Primary keys and lookup targets can be different
  GUIDs, especially for records tied to business units or created by makers.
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

## How common approaches handle configuration data

| Approach | How it moves data | Main boundary |
| --- | --- | --- |
| Configuration Migration Tool (CMT) and `pac data` | Schema-based export and import of configuration or test data | Interactive or manually scripted; not designed for large volumes or continuous integration |
| Manual export and import | Operator exports and imports files between environments | Ordering, matching and deletion behaviour depend on memory and manual checks |
| Built-in pipelines | Validate deployment settings and promote solutions | Table data is outside solution packages and needs a separate process |
| Custom pipelines and ALM4Dataverse | Version selected records, match natural keys, apply after solutions and order deletions | Team owns table selection, retention, privacy and integration boundaries |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse treats configured `data` entries as part of the release artefact. EXPORT
writes selected records to JSON folders after solutions are exported and versioned. BUILD
validates entries and packages existing folders. DEPLOY, IMPORT and build deployment
validation apply records in configured order after customisations are published, process
removal markers in reverse order, then run `postDeploy`. In other words, the data lands
after the schema is in place, and removals happen in reverse so cascading deletes don't pull
the rug from under later steps.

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

</aside>

## References and custom-pipeline building blocks

- [Move configuration data across environments](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [Create a schema to export configuration data](https://learn.microsoft.com/en-us/power-platform/admin/create-schema-export-configuration-data) and [Import configuration data](https://learn.microsoft.com/en-us/power-platform/admin/import-configuration-data) - CMT schema and package workflows.
- [Configuration Migration tool in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/configure-and-deploy-tools) - where configuration and test data fit in ALM.
- [Microsoft Power Platform CLI data command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) - `pac data export`, `pac data import`, bulk delete and retention commands.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic record access for custom scripts.
- [Service protection limits and allocations](https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations) - throttling behaviour for data loaders.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) - open-source PowerShell module used by ALM4Dataverse for record export and upsert.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Testing and validation](../testing-validation.md)
