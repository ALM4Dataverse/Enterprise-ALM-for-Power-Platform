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

## Implementation by approach

=== "ALM4Dataverse"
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
    `data` folder. Guided setup can edit hook stages and assets and warns about hooks that
    aren't packaged. Environment Analysis compares hook file content but never runs hooks and
    marks their deployment effects unassessed — it can't tell you what a script will do to a
    target by reading it.

    See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/),
    [Configure deployment assets and hooks in guided setup](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/),
    [`hooks` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#hooks) and the
    [advanced data import and export hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Copy hook scripts into the release artefact from the reviewed commit and verify their checksums in the manifest. In the deployment job, run each hook as an explicit `pwsh` step from that artefact, passing target context through environment variables, and make each hook idempotent so retries and validation deployments are safe. Set a timeout and capture logs as pipeline output or an artefact.

    Don't fetch scripts from a mutable branch during deployment. Hooks can run during validation and retries, so check whether a hook manipulates data or has external side effects before enabling it on a validation environment.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Package hook scripts in the release artefact and run them in the deployment job with `shell: pwsh` (or bash) from that artefact, not from a fresh checkout of a branch. Pass target context through environment variables from the protected environment, upload hook output as evidence and enforce timeouts.

    Make hooks idempotent with completion checks. Don't run hooks from pull-request jobs with write permissions or production secrets. Validate hooks against a disposable environment because workflow retries and re-runs can execute them more than once.

## References and implementation resources

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - operations scripts and hooks may invoke.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic operations from scripts.
- [PowerShell 7 overview](https://learn.microsoft.com/en-us/powershell/scripting/overview) - scripting runtime for ALM4Dataverse hooks and `pwsh` pipeline steps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions around custom script steps.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) - ALM4Dataverse hook stages, script contracts and packaging.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Dataverse data migration and reconciliation](../data-migration-and-reconciliation.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [Release artefacts, manifests and evidence](release-artifacts-evidence.md)
- [Testing and validation](../testing-validation.md)
