---
description: "How to design, package, order, test, and operate deployment hooks and PowerShell scripts safely across all Dataverse ALM stages and retries."
---

# Deployment hooks and scripts in ALM

A hook is a custom extension point that runs at a fixed moment in export, build or
deployment. Hooks handle work a solution import cannot express, such as transformations,
migrations or verification. Their arbitrary logic is both their value and why they need
review, packaging and deliberate failure handling.

## Why hooks are both useful and risky

Hooks run with pipeline and deployment credentials. A script that works once can still
fail on retry, depend on a local file, mutate a validation environment or log a sensitive
value. Common problems include:

- **Missing packaging.** Listing a hook script does not copy it into the artifact; the
  deployment job then cannot find the file or silently skips work.
- **Non-idempotent logic.** A timed-out operation may still be running on the server, so
  rerunning everything can create duplicates or apply a transformation twice.
- **Implicit target assumptions.** A script that works in development may run against a
  validation or production environment without checking which target it reached.
- **Excessive use.** Imperative scripts replace declarative settings and data even when
  those mechanisms could express the change more safely.

## Techniques that work across tools

**Reserve hooks for genuine gaps.** Use declarative settings, mapping or data entries
when they fit. Use a hook for release-specific logic such as a one-time migration,
computed value, external call or verification that those mechanisms cannot express.

**Package every script and dependency.** Store hook scripts and helper files in the
immutable artifact, resolve them from the artifact root rather than developer machine
paths, and review scripts like production code. Keep credentials out of scripts and
artifacts; read target values from environment settings at runtime.

**Make hooks target-aware, ordered and retry-safe.** Check the target environment before
mutating it, check for already-completed work, fail loudly on unexpected state and log
identifiers without secrets. Understand whether the hook also runs during build deployment
validation or import, because those runs use real environments. Keep migration hooks
aligned with staged upgrade ordering.

**Test and recover deliberately.** Exercise hooks in disposable validation environments
with representative state, review their logs and confirm what they changed. Remember that
a timeout does not prove a server-side operation stopped, and hooks generally have no
automatic rollback.

## How common approaches handle deployment hooks

| Approach | Extension model | Main boundary |
| --- | --- | --- |
| Manual scripts | Operator runs a script before or after import | Ordering, repeatability and evidence depend on the operator |
| Power Platform Pipelines | Gated extensions backed by Dataverse business events and Power Automate flows | Custom pipelines host required; personal pipelines cannot be extended; not an arbitrary asset script system |
| Custom Azure DevOps or GitHub pipelines | Scripts or tasks at chosen pipeline stages | Team owns packaging, credentials, target checks, retry safety and monitoring |
| ALM4Dataverse | PowerShell hooks at fixed export, build and deployment points | Hooks are trusted code; scripts must be packaged and steps designed for validation and retries |

## How ALM4Dataverse approaches this

ALM4Dataverse runs configured `hooks` at fixed lifecycle points, including export stages
such as `postExportSolution`, build stages such as `preBuild` and deployment stages such
as `preDeploy`, `dataMigrations` and `postDeploy`. Export hooks run from the source
checkout. Build hooks run during build and import. Deployment hooks run from the immutable
artifact with target connection, environment variables, PAC context and, where supported,
Azure context available.

Because deployment hooks also run during build deployment validation and import, a hook
must expect repeated execution and verify target state before acting. Listing a hook
script in configuration does not package it: add the script or its folder to `assets` or a
`data` folder. Guided setup can edit hook stages and assets and warns about hooks that are
not packaged. Environment Analysis compares hook file content but never runs hooks and
marks their deployment effects unassessed.

See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/),
[Configure deployment assets and hooks in guided setup](https://alm4dataverse.github.io/stable/setup/assets-and-hooks/),
[`hooks` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#hooks) and the
[advanced data import and export hook example](https://alm4dataverse.github.io/stable/config/example-hooks/data-import-export/).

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
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [Release artifacts, manifests and evidence](release-artifacts-evidence.md)
- [Testing and validation](../testing-validation.md)
