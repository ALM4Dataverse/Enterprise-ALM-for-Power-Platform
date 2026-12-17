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

A **hook** is a custom extension point that runs at a set moment in export, build or
deployment. Hooks handle work a solution import can't express, such as generating files,
transforming values, migrating data between schema versions or running verification. Their
arbitrary logic is both their value and why they're hard to validate statically.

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

## How common approaches handle deployment hooks

| Approach | Extension model | Main boundary |
| --- | --- | --- |
| Manual scripts | Operator runs a script before or after import | Ordering, repeatability and evidence depend on the operator |
| Power Platform Pipelines | Gated extensions backed by Dataverse business events and Power Automate flows | Custom pipelines host required; personal pipelines cannot be extended; not an arbitrary asset script system |
| Custom Azure DevOps or GitHub pipelines | Scripts or tasks at chosen pipeline stages | Team owns packaging, credentials, target checks, retry safety and monitoring |
| ALM4Dataverse | PowerShell hooks at fixed export, build and deployment points | Hooks are trusted code; scripts must be packaged and steps designed for validation and retries |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse runs configured `hooks` at fixed lifecycle points, including export stages
such as `postExportSolution`, build stages such as `preBuild` and deployment stages such
as `preDeploy`, `dataMigrations` and `postDeploy`. `dataMigrations` is the natural place
for bounded, idempotent old-to-new schema data movement during an upgrade, between the
solution upgrade and later deployment steps. Export hooks run from the source
checkout. Build hooks run during build and import. Deployment hooks run from the immutable
artefact with target connection, environment variables, PAC context and, where supported,
Azure context available. An artefact embeds its scripts, so a hook change needs a new
BUILD.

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

</aside>

## References and custom-pipeline building blocks

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) - built-in gated extensions and their boundaries.
- [Dataverse business events](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/business-events) - event model behind pipeline extensions.
- [Power Automate overview](https://learn.microsoft.com/en-us/power-automate/getting-started) - flow-backed pipeline extension logic.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - operations hooks may invoke.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic operations from scripts.
- [PowerShell 7 overview](https://learn.microsoft.com/en-us/powershell/scripting/overview) - scripting runtime for ALM4Dataverse hooks.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Dataverse data migration and reconciliation](../data-migration-and-reconciliation.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [Release artefacts, manifests and evidence](release-artifacts-evidence.md)
- [Testing and validation](../testing-validation.md)
