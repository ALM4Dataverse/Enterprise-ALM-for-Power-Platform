---
description: "Ship the parts of a Power Platform release a solution can't carry: configuration rows, files and scripts that load in order and survive being run twice."
---

# Configuration data, assets and hooks

A Dataverse solution carries tables, columns, forms, apps, flows, web resources and plug-ins, but it rarely carries everything an application needs to run. Queues, service-level agreements, reference rows, templates, attachments, portal configuration, Azure resources and helper scripts often live outside solution packages. They still have to reach each environment in the right order, with the right values, without exposing secrets or customer data.

That gap is where releases fail quietly. The solution imports cleanly while the app is unusable because a referenced row is missing, or a post-deployment script runs twice and creates duplicates.

![Release package anatomy showing solutions alongside configuration data, assets, hooks, scripts, and dependency locks](assets/diagrams/release-package-anatomy.svg)

*Figure 1. A release package combines solution binaries with the data definitions, assets, scripts, and hooks needed to make the solution operable in a target environment.*

## What travels with a release

- **Configuration and reference data.** Small, application-owned rows the app needs to behave correctly: categories, settings, templates, queues or service-level agreement items. They are selected explicitly, exported as JSON and applied with repeatable upserts; see [configuration and reference data](#configuration-and-reference-data).
- **Assets.** Files copied verbatim into the release artefact: hook scripts and helper files, deployment templates, mapping files, infrastructure modules, portal files and SharePoint PnP templates. They are executable deployment content, so they need review, ownership and secret hygiene.
- **Deployment hooks.** PowerShell scripts that run at fixed moments in export, build or deployment when declarative settings, mapping or data entries cannot express the work. They are an escape hatch, not the default.

Test and sample data, notes and attachments, and large business records do not belong in the release artefact. Test data is seeded separately; business data belongs in a migration or integration process; see [Data migration](data-migration-and-reconciliation.md). Secrets and environment-specific values belong in the CI secret store and target settings, never in the artefact; see [Settings, connections and secrets](settings-and-secrets.md).

Take a [new list of payment terms](release-story.md). The list itself is configuration: every environment needs the same rows, so it travels with the release. The suppliers are business data and stay where they are. Filling in their new lookup is a one-off migration step, and it can only run once the rows it points to have arrived. Sending an approved supplier to finance belongs to the live process. Don't trigger it from a deployment hook or a bulk update, or a rehearsal could send every supplier again.

## Configuration and reference data

**Version only application-owned configuration.** Choose tables, columns and filters explicitly. Keep small, structured reference data with the application; leave large, continuous, transactional or customer-owned data in an integration process with its own owner and monitoring. An export is not an environment backup and will not restore one.

**Use natural keys and explicit matching.** Match records with stable business keys rather than primary keys, which can be different GUIDs in each environment. Declare fallback matching and columns to ignore or leave unchanged, order dependencies before dependents, and omit a cyclic lookup on the first pass so it can be set after related rows exist.

**Declare removal behaviour.** Decide per data set whether removing a record from source does nothing, deactivates it or deletes it. Test repeated runs and state transitions in a non-production environment; lookup relationships can cascade, and a delete you did not intend can travel further than you think.

**Keep secrets and environment values out of data.** Supply URLs, connection IDs and credentials from deployment settings, not exported records. Review generated diffs in pull requests and limit access to repository history where exported configuration lives; exported JSON is repository content, and it must not contain customer data, personal information, passwords or tokens.

## Assets

Assets carry the files a deployment needs beyond solution packages. They include hook scripts, templates, mapping files, infrastructure modules, portal configuration and SharePoint PnP templates. Paths are copied verbatim into the build artefact at repository-relative locations.

Risky Terraform state, variable and credential filenames are filtered when Terraform modules are configured, but filtering is not secret detection. Review assets like code, keep credentials out of them, restrict write access and assign each asset an owner, test approach and recovery responsibility.

## Deployment hooks

A hook is a custom extension point that runs at a fixed moment in export, build or deployment. Hooks handle work a solution import can't express, such as transformations, migrations or verification. Their arbitrary logic is both their value and why they need review, packaging and deliberate failure handling.

Don't reach for a hook just because it's convenient — reach for it when the declarative options genuinely can't do the job.

![Release path showing export, build, pre-deploy, migration, data, asset and post-deploy extension hooks alongside solution import and upgrade](assets/diagrams/hook-release-path.svg)

*Figure 2. Hook points span export, build and deployment, with the most consequential extensions running against a target environment.*

Hooks run with the pipeline's credentials, so review a hook change as carefully as a change to production. These are the usual ways they go wrong:

- **Missing packaging.** Listing a hook script doesn't copy it into the artefact; the
  deployment job then can't find the file or silently skips work.
- **Non-idempotent logic.** A timed-out operation may still be running on the server, so
  rerunning everything can create duplicates or apply a transformation twice.
- **Implicit target assumptions.** A script that works in development may run against a
  validation or production environment without checking which target it reached.
- **Excessive use.** Imperative scripts replace declarative settings and data even when
  those mechanisms could express the change more safely.

Deployment hooks often run during real deployment, build deployment validation against a shared environment, and import back into development. A script may need to detect its target or read target-specific variables, and it must assume imports can be skipped while hooks still run. Hooks should be repeatable, fail loudly on unexpected state, resolve files from the packaged artefact, and never log credentials.

### Can you safely run the hook twice?

A hook submits a provisioning request. The external service accepts it, but the runner dies before storing the receipt. On retry, look up the request by a stable key such as target, build and operation. If it completed, retain the receipt and skip the write. If the service confirms it never started, submit once. If you can't distinguish the two, stop for reconciliation rather than guessing.

**Test and recover deliberately.** Exercise hooks in disposable validation environments with representative state, review their logs and confirm what they changed. Remember that a timeout doesn't prove a server-side operation stopped, and hooks generally have no automatic rollback.

## Get the order right

Ordering mistakes cause deployments that succeed halfway and then fail. A safe sequence is:

1. Confirm target identity, permissions and environment settings.
2. Apply infrastructure and prerequisites that solutions or data depend on.
3. Import or upgrade solutions in dependency order.
4. Run schema-transition migrations while old and new schema coexist. If the upgrade will remove the old column, migrate after staging it and before applying it. If the migration needs new configuration rows, run it after they load. See [changing schema during an upgrade](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).
5. Publish customisations and activate processes.
6. Apply configuration data in dependency order, process removals in reverse order, then run post-deployment logic and verification.

Retry safety asks what happens if a step runs twice or stops between steps. Upserts should match logical records without duplication; deletes should tolerate an absent row; scripts should check for completed work and fail on unexpected state. A timeout does not prove the server stopped, so confirm target state before retrying; see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [recovery](recovery.md).

> [!WARNING]
> **Removing rows is a production data change.** Ignore removals, deactivate records or delete only after testing repeated runs and state transitions in a non-production environment.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add configuration records](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/) and [set the order they load in](https://alm4dataverse.github.io/stable/setup/deployment-ordering/). Choose what happens to records missing from the build for each table.

[Write, package and test a hook](https://alm4dataverse.github.io/stable/usage/writing-hooks/). Registering a hook doesn't package it. A changed hook reaches a target only in a new build, and retries run it again.

## References and implementation resources

- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — schema, export, import, logging and limitations.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — operations scripts, assets and hooks may invoke.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) - programmatic operations from scripts.

## Related reading

- [Data migration](data-migration-and-reconciliation.md): move business records rather than configuration.
- [Settings, connections and secrets](settings-and-secrets.md): the values that stay out of the package.
- [Recovery](recovery.md): what to do when a hook stops halfway.
