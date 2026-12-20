---
description: "How to design, package, order, test and operate deployment hooks and PowerShell scripts safely across Dataverse ALM lifecycle points and retries."
---

# Deployment hooks and scripts in ALM

A hook is a custom extension point that runs at a fixed moment in export, build or
deployment. Hooks handle work a solution import can't express, such as transformations,
migrations or verification. Their arbitrary logic is both their value and why they need
review, packaging and deliberate failure handling. Don't reach for a hook just because it's
convenient — reach for it when the declarative options genuinely can't do the job.

## Why hooks are both useful and risky

Hooks run with pipeline and deployment credentials. A script that works once can still
fail on retry, depend on a local file, mutate a validation environment or log a sensitive
value. Common problems include:

- **Missing packaging.** Listing a hook script doesn't copy it into the artefact; the
  deployment job then can't find the file or silently skips work.
- **Non-idempotent logic.** A timed-out operation may still be running on the server, so
  rerunning everything can create duplicates or apply a transformation twice.
- **Implicit target assumptions.** A script that works in development may run against a
  validation or production environment without checking which target it reached.
- **Excessive use.** Imperative scripts replace declarative settings and data even when
  those mechanisms could express the change more safely.

## Techniques that work across tools

**Reserve hooks for genuine gaps.** Use declarative settings, mapping or data entries
when they fit. Use a hook for release-specific logic such as a one-time migration,
computed value, external call or verification that those mechanisms can't express.

**Package every script and dependency.** Store hook scripts and helper files in the
immutable artefact, resolve them from the artefact root rather than developer machine
paths, and review scripts like production code. Keep credentials out of scripts and
artefacts; read target values from environment settings at runtime. A script that only
works on the machine of the person who wrote it isn't a deployment asset.

**Make hooks target-aware, ordered and retry-safe.** Check the target environment before
mutating it, check for already-completed work, fail loudly on unexpected state and log
identifiers without secrets. Understand whether the hook also runs during build deployment validation or import, because those runs use real environments. Keep migration hooks aligned with staged upgrade ordering: expand the schema additively first, migrate data idempotently while old and new schema coexist, verify, then remove old schema in a later release. See [changing schema during an upgrade](../data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).

**Test and recover deliberately.** Exercise hooks in disposable validation environments
with representative state, review their logs and confirm what they changed. Remember that
a timeout doesn't prove a server-side operation stopped, and hooks generally have no
automatic rollback.

## Where hooks fit in the lifecycle

Hooks run at set moments in export, build and deployment. Beyond transformations,
migrations and verification, they can generate files or prepare values that a solution
import can't express. Their arbitrary logic is both their value and why they're hard to
validate statically.

Figure 1 shows the typical hook points. Names and timing differ by tool, but the shape is
consistent: extensions around export, around build, and before, during and after
deployment.

![Release path showing export, build, pre-deploy, migration, data, asset and post-deploy extension hooks alongside solution import and upgrade](../assets/diagrams/hook-release-path.svg)

*Figure 1. Hook points span export, build and deployment, with the most consequential extensions running against a target environment.*

Deployment hooks often run during real deployment, build deployment validation against a
shared environment, and import back into development. A script may need to detect its
target or read target-specific variables, and it must assume imports can be skipped while
hooks still run. Hooks should be repeatable, fail loudly on unexpected state, resolve
files from the packaged artefact, and never log credentials.

Because hooks run with pipeline credentials, a hook change alters deployment behaviour and
needs review. A failed hook can leave partial changes, and there's no general automatic
rollback.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

Configured `hooks` run at fixed lifecycle points, including export stages such as
`postExportSolution`, build stages such as `preBuild` and deployment stages such as
`preDeploy`, `dataMigrations` and `postDeploy`. `dataMigrations` is the natural place for
bounded, idempotent old-to-new schema data movement during an upgrade, between the solution
upgrade and later deployment steps. Export hooks run from the source checkout. Build hooks
run during build and import. Deployment hooks run from the immutable artefact with target
connection, environment variables, PAC context and, where supported, Azure context
available. An artefact embeds its scripts, so a hook change needs a new BUILD.

Because deployment hooks also run during build deployment validation and import, a hook
must expect repeated execution and verify target state before acting. Listing a hook
script in configuration doesn't package it: add the script or its folder to `assets` or a
`data` folder. Maintenance folders such as `scripts/` and `.github/` are excluded from
the artefact entirely, so a hook kept only there fails deployment with "hook script not
found" — move shared hooks into a packaged folder such as `custom-hooks/` and rebuild.
Guided setup can edit hook stages and assets and warns about hooks that
aren't packaged. Environment Analysis compares hook file content but never runs hooks and
marks their deployment effects unassessed — it can't tell you what a script will do to a
target by reading it.

See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/),
[Configure deployment assets and hooks in guided setup](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/),
[`hooks` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#hooks) and the
[advanced data import and export hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match ALM4Dataverse's hook contract. Both providers can run
scripts in deployment jobs, but neither supplies the configured lifecycle stages, artefact
packaging rules or build metadata that ALM4Dataverse treats as part of a hook definition.
See [Tools and building blocks](../tools-and-building-blocks.md) for the provider tasks,
actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides YAML pipelines and templates, jobs and steps, pipeline artefacts with
retention, environments with approvals and checks, variable groups, service connections and
deployment history. Power Platform Build Tools tasks and the Power Platform CLI cover
solution export, pack, check, import and upgrade operations, so a pipeline can run
PowerShell or other scripts between them. What isn't native is a Power Platform hook model:
the provider doesn't know which scripts belong to export, build or deployment stages, embed
them in the immutable artefact, expose a manifest of their checksums, or warn when a listed
script isn't packaged. Matching ALM4Dataverse would mean building and maintaining ordered
hook stages such as `postExportSolution`, `preBuild`, `preDeploy`, `dataMigrations` and
`postDeploy`; packaging scripts and dependencies into the artefact; resolving them from the
artefact root; supplying target connection, environment, PAC and Azure context; keeping
script execution repeatable across build validation, validation deployments, import and
retries; verifying target state before acting; capturing logs as evidence; and treating a
hook change as requiring a new build. You would also own timeout handling, failure review
and the fact that hooks have no automatic rollback.

### Custom GitHub Actions workflow

GitHub Actions provides workflows and reusable workflows, jobs, composite actions, runner
contexts, environments with protection rules and reviewers, environment-scoped secrets and
variables, OpenID Connect federation, workflow artifacts and run history. Microsoft's Power
Platform Actions and the Power Platform CLI provide solution export, pack, check, import and
upgrade operations around which custom steps can run. The provider has no Power Platform
hook lifecycle: it doesn't manage hook stages, package hook files into a release artefact
with checksums, or record hook definitions in a build manifest. Matching ALM4Dataverse would
mean building and maintaining the same configured stage ordering and packaging rules;
resolving scripts from the release artefact rather than a fresh checkout; passing target
context through protected environment variables; making hooks idempotent and target-aware
across validation, re-runs and retries; keeping hooks away from pull-request jobs with write
permissions or production secrets; uploading hook output and logs as evidence; enforcing
timeouts; and reviewing hook changes as production code with an upgrade path for your own
scripts and pinned actions.

## References and implementation resources

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - operations scripts and hooks may invoke.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic operations from scripts.
- [PowerShell 7 overview](https://learn.microsoft.com/en-us/powershell/scripting/overview) - scripting runtime for ALM4Dataverse hooks and `pwsh` pipeline steps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions around custom script steps.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) - ALM4Dataverse hook stages, script contracts and packaging.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Dataverse data migration and reconciliation](../data-migration-and-reconciliation.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Azure infrastructure in ALM](../adjacent/azure-infrastructure.md)
- [Packaging, storing, and promoting Power Platform release artefacts](../artifact-management.md)
- [Testing and validation](../testing-validation.md)
