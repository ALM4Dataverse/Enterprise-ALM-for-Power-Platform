---
description: "How to design, package, order, test and operate deployment hooks and PowerShell scripts safely across Dataverse ALM lifecycle points and retries."
---

# Deployment hooks and scripts in ALM

A hook is a custom extension point that runs at a fixed moment in export, build or deployment. Hooks handle work a solution import can't express, such as transformations, migrations or verification. Their arbitrary logic is both their value and why they need review, packaging and deliberate failure handling.

Don't reach for a hook just because it's convenient — reach for it when the declarative options genuinely can't do the job.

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
identifiers without secrets. Understand whether the hook also runs during build deployment validation or import, because those runs use real environments.

Keep migration hooks aligned with staged upgrade ordering: expand the schema additively first, migrate data idempotently while old and new schema coexist, verify, then remove old schema in a later release. See [changing schema during an upgrade](../data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).

**Test and recover deliberately.** Exercise hooks in disposable validation environments
with representative state, review their logs and confirm what they changed. Remember that
a timeout doesn't prove a server-side operation stopped, and hooks generally have no
automatic rollback.

## Where hooks fit in the lifecycle

Hooks run at set moments in export, build and deployment. Beyond transformations, migrations and verification, they can generate files or prepare values that a solution import can't express. Their arbitrary logic is hard to validate statically.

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

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives your release custom logic where a solution import cannot reach. At the declared stages it runs packaged hook scripts from the artefact with target context; validation, import and retries rerun them, so hooks must be repeatable and target-aware, and hook changes reach a deployment only in a new build. Set `skipWhenDataverseDisabled = $true` where a hook applies only with Dataverse.

To configure this, register each hook in guided setup's assets-and-hooks editor (or under `hooks` in `alm-config.psd1`) at stages such as `preBuild`, `postBuild`, `preDeploy`, `dataMigrations`, `postDeploy` and `postDeployVerification`. Package every script and supporting file through `assets` (or a `data` folder), outside folders BUILD excludes; a hook kept only in excluded paths fails with "hook script not found". For more information see [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Hooks in custom pipelines are script steps. Nothing stops them running from the working tree, out of order or unrepeatably, so your pipeline has to impose the contract the shared route builds in.

```yaml
# GitHub Actions — run packaged hooks at the right points, fail loudly
- run: pwsh ./out/hooks/pre-deploy.ps1
  env:
    DATAVERSE_URL: ${{ vars.DATAVERSE_URL }}
- run: pac solution import --environment $env:DATAVERSE_URL --path ./out/ContosoCore.zip
- run: pwsh ./out/hooks/post-deploy.ps1
  env:
    DATAVERSE_URL: ${{ vars.DATAVERSE_URL }}
```

```yaml
# Azure DevOps
- pwsh: ./hooks/pre-deploy.ps1
  displayName: Pre-deployment hook (packaged script, runs again in validation/retries)
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
- pwsh: ./hooks/post-deploy.ps1
  displayName: Post-deployment hook
```

Package scripts into the artefact and execute that copy. Make every hook repeatable and target-aware, because validation, import and retries rerun it, and set `$ErrorActionPreference = 'Stop'` so a timeout isn't mistaken for a stopped server operation. Treat hook changes as deployment changes that need review and a new build. There is no automatic rollback when a hook half-applies, so forward-fix is the plan.

## References and implementation resources

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - operations scripts and hooks may invoke.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) and [Organization service overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/org-service/overview) - programmatic operations from scripts.
- [PowerShell 7 overview](https://learn.microsoft.com/en-us/powershell/scripting/overview) - scripting runtime for ALM4Dataverse hooks and `pwsh` pipeline steps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions around custom script steps.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) - ALM4Dataverse hook stages, script contracts and packaging.

## Related reading

- [Composing delivery actions: YAML, PAC CLI and PowerShell](../composing-delivery-actions.md)
- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Dataverse data migration and reconciliation](../data-migration-and-reconciliation.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Azure infrastructure in ALM](../adjacent/azure-infrastructure.md)
- [Packaging, storing, and promoting Power Platform release artefacts](../artifact-management.md)
- [Testing and validation](../testing-validation.md)
