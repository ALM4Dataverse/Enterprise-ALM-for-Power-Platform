---
description: "How Power Platform builds turn reviewed source into a reproducible release, covering triggers, identities, validation, dependency pinning and ALM4Dataverse."
---

# Building releases reproducibly

A build turns reviewed source, configuration, data, assets and pinned tooling into one versioned artefact. It is also the point where you prove the package can be produced consistently and installed cleanly before anything reaches a real environment. Dataverse solutions are stateful: deployments upgrade environments, skip same-version imports and run PowerShell that changes records, so a firm build boundary limits risk and keeps every later stage predictable.

This chapter covers build inputs, triggers and identities, the stages of any Power Platform build, static and deployment validation, reproducible builds and dependency pinning, and the pitfalls to control. For what ends up inside the artefact and how to store, retain and promote it, see [Release artefacts, versions and evidence](artifact-management.md). For the wider supply-chain view of tools, packages and repeatability, see [Dependencies and pinning](dependencies-and-pinning.md).

## What every build must guarantee

The package you validated in test has to be the package you deploy to production. It isn't exported, compiled or repacked on the way. That single rule is what makes approvals meaningful and rollback discussions honest. A healthy build also carries everything a release needs: packed solutions, configuration, data, hooks, scripts, assets and pinned tooling. If a hook reads a file that wasn't packaged, the deployment fails in a target environment, not in the build where you could still fix it cheaply.

Treat the artefact contents as a trust boundary, not a by-product of the build runner. Whatever deployment executes or reads should have been deliberately placed inside the artefact from reviewed source; whatever merely happened to be lying around — local files, maintenance scripts, generated output, state — must not travel silently. Accidental inclusion leaks state and secrets into a widely retained package. Accidental exclusion fails in the target, at the most expensive possible moment. A reviewer should be able to look at what goes into the artefact and explain why each part is there.

Build design therefore answers four questions before any YAML is written: what inputs the build resolves, which identity runs it and what that identity can reach, which checks block publication, and how the result is recorded so a later job can select it by exact identity. Custom Azure DevOps pipelines and custom GitHub Actions workflows can answer those questions too, but they assemble the answers themselves.

## Build inputs, triggers and identities

A build only works as well as the inputs it resolves. These are the four that matter:

| Input | Source | Purpose |
| --- | --- | --- |
| Source commit | Selected branch, tag, or commit SHA | Fixes reviewed source, projects, assets, and hooks |
| Application configuration | Application manifest or `alm-config.psd1` over shared defaults | Declares solutions, mappings, assets, hooks, checks and pinned tools |
| Solution source and mapped projects | `solutions/<name>/` and mapped build projects (such as `buildCommand` projects in ALM4Dataverse) | Packed into managed and unmanaged archives |
| Data, assets, and tool pinning | Configured paths, hook output, shared ref, modules, NuGet, PAC CLI, Node.js, CLIs | Copied or resolved into the artefact and lock |

Builds run on branch pushes, manual runs, or an export dispatch on GitHub Actions. A failed build only blocks merges if you've configured a build validation branch policy on Azure DevOps or a required status check on GitHub. Watch out for the generated GitHub workflow: it triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or a merge queue. See [BUILD as a merge gate](https://alm4dataverse.github.io/stable/usage/building-releases/#use-build-as-a-merge-gate).

The **build identity** is the CI platform identity running the build, not the developer's account. It needs permission to read the repository, publish artefacts or Releases, and create the tags used for build identity and version claims. Solution Checker and deployment validation each need an identity for their service or environment; a package-only build needs no Dataverse target. Keep the build identity separate from setup and deployment identities, grant job-specific permissions, and protect branches, hooks and shared refs that execute under it. [Release supply chain security](release-supply-chain.md) covers those controls in depth.

## The build sequence step by step

These stages are typical of any Power Platform build. ALM4Dataverse implements them directly; custom Azure DevOps pipelines and custom GitHub Actions workflows would follow the same sequence by assembling their own tasks and actions.

![Build job sequence from trigger through solution packing, optional checks or validation, artefact publishing, selection of the exact build and deployment to Dataverse](assets/diagrams/build-sequence.svg)

*Figure 1. Build sequence from a reviewed commit to the artefact store and an unchanged deployment to a target environment.*

1. **Resolve source and configuration.** Check out the commit, load the application manifest or configuration (in ALM4Dataverse, `alm-config.psd1` merged over shared defaults), and fail early on invalid version lines, missing assets or unknown solutions.
2. **Prepare pinned tooling.** Install PAC CLI, modules, NuGet packages, Node.js for code apps or sites, and configured CLIs.
3. **Run mapped commands.** Run mapped build commands, such as ALM4Dataverse `buildCommand` entries, to compile, bundle, sign or generate content before packing.
4. **Pack both package types.** Produce managed and unmanaged zips in dependency order using derived mappings.
5. **Run optional checks.** When enabled, static analysis fails the build on findings at or above your configured threshold.
6. **Claim and validate.** Record version or content claims after checks pass, then optionally deploy a baseline and candidate to the validation environment using normal deployment and hooks.
7. **Assemble, publish and record.** Copy the publishable tree, exclude symbolic links, Terraform state and `.terraform` directories, publish artefacts and reports, create the source tag, and attach a durable copy to a GitHub Release where your process needs one. Failed-build diagnostics never become release packages.

Build hooks extend assembly, and deployment hooks also run during validation, so they must tolerate validation targets. In ALM4Dataverse these are `preBuild`, `postBuild` and the deployment hooks; see [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/).

## Validation during build

**Static validation** inspects packages without importing them; **deployment validation** installs them into a disposable or dedicated environment. Neither proves the application works. Functional testing is separate, as covered in [Testing and validation](testing-validation.md).

![Build validation flow checking solution version collisions, Solution Checker findings and BUILD validation before publishing an immutable artefact and deploying the same build identity](assets/diagrams/build-validation-flow.svg)

*Figure 2. Version claims, static checks, and deployment validation decide whether a build becomes a publishable artefact.*

**PAC Solution Checker** statically analyses packed solutions, reporting findings by severity without importing them or assessing runtime behaviour. Authenticate it with a non-interactive pipeline identity or service connection that can reach the checker service, configure rule sets and exclusions, and set a fail threshold that matches your risk appetite. In ALM4Dataverse, `solutionCheck` sets the defaults and per-solution overrides; the fail threshold defaults to `Critical`, and reports include `summary.md`, `solution-check-summary.json`, per-solution logs and a `solution-check-report` artefact. See [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check).

**Deployment validation** asks whether the package installs or upgrades in a real environment. The validation environment is updated in place and mutated by solutions, hooks and data migrations; concurrent builds sharing it interfere. An optional **baseline** deploys a prior successful build first, selected by a recorded build identity or a pointer such as `@TEST` in ALM4Dataverse. If baseline resolution, download or deployment fails, stop before the candidate; a baseline doesn't restore a snapshot or guarantee a downgrade. Use a target that's safe to rebuild, serialise builds sharing it, and see the [deployment validation guidance](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation).

> [!WARNING]
> **A validation environment is mutated by design.** Imports, hooks and baseline deployments
> change it. Serialise builds, use a disposable target, and don't treat a successful
> validation import as proof that users can complete their work.

## Reproducible builds and dependency pinning

Reproducibility has two layers. **Release identity** means deployment uses a published artefact and never rebuilds it; that part is mandatory. **Build repeatability** means a future rebuild resolves predictable inputs, and that's a spectrum because hosted images, cloud services and package feeds aren't fully under your control. For what counts as a dependency and what pinned versus floating versions mean for repeatability and security, see [Dependencies and pinning](dependencies-and-pinning.md). The table below maps those controls to ALM4Dataverse configuration as a worked example.

| Dependency | Typical configuration | What the build records | Main limit |
| --- | --- | --- | --- |
| PAC CLI | `pacCliVersion` exact or floating | Installed version in lock | Floating selectors resolve differently over time |
| PowerShell modules and NuGet | `scriptDependencies`, `nugetDependencies` | Exact versions loaded or downloaded | Shared defaults impose minimums; packages execute code |
| Node.js | `nodeVersion` major or exact | Resolved runtime where used | Major selectors accept newer patches |
| Infrastructure CLIs | `azureCliVersion`, `bicepCliVersion`, `terraformCliVersion` | Versions used by build and deploy | Provider downloads and state stay external |
| Runner or container | Provider config or `runner` | Run metadata, not image contents | Hosted images change on provider schedule |

Pin exact versions where audit or reproducibility needs justify the maintenance, and record the lock for every build. Later deployment jobs read the dependency lock from the artefact, so a version change affects the next build, not an old package. See [runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) and [job runners](https://alm4dataverse.github.io/stable/config/alm-config/#job-runners).

Build commands need similar discipline: use lockfiles, avoid unpinned downloads, and avoid timestamps or machine paths in generated output. Job containers give consistent tools but don't replace the host runner. Self-hosted runners can be pinned and patched, but they add patching, trust, cleanup and credential-isolation duties. Because checker behaviour and feeds can't be frozen, retain and deploy the artefact, not a future rebuild.

## Pitfalls and controls

Most build failures are design problems that show up late. The table pairs the common ones with the control that prevents them.

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Baking target-specific values into the build | Builds behave differently and secrets may leak | Keep connection IDs, variable values and secrets in provider configuration; store only keys and defaults in source |
| Storing secrets, state, or accidental data in artefacts | Artefacts are widely readable and long-lived | Use CI secret stores, review hook outputs, exclude state and generated output, archive only deliberate data |
| Deployment depends on files nobody deliberately packaged | Behaviour changes with the build runner, or fails only in the target | Define the artefact contents explicitly; review inclusions and exclusions like code |
| Moving or deleting tags, or reusing a version | Destroys the audit trail and version semantics | Keep release tags and claims append-only; keep the collision guard enabled |
| Rebuilding instead of promoting, or trusting old builds for rollback | Tools drift and downgrades may not reverse | Retain artefacts, pin tools, and use tested forward-fix or restore recovery |
| Letting retention lapse | The build needed for audit, baseline or recovery disappears | Align retention and cleanup with recovery windows; retain fixed baselines |
| Sharing one validation environment without coordination | Concurrent builds interfere and results mislead | Serialise builds or use separate validation targets; reset deliberately |
| Treating checker success or a clean import as proof of behaviour | Static rules and deployment mechanics don't exercise user scenarios | Add smoke tests and functional testing proportional to release risk |

> [!TIP]
> **Retention is a recovery control.** Keep artefacts and tags long enough for approval,
> audit and recovery windows, and retain named baseline builds needed for validation or
> forward-fix work.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

The generated BUILD caller reads solutions in dependency order from `alm-config.psd1`, runs mapped `buildCommand` entries, snapshots shared deployment scripts and defaults, and writes `scriptDependencies.lock.json` and `build-version.json`. Later deployment jobs use the packaged scripts and lock, so tool changes affect the next build, not an older artefact.

BUILD also excludes repository-maintenance paths from the artefact — `.git`, ignored files, and folders such as `.github`, `docs`, `scripts`, `setup` and `tests`. A hook or script that only worked because it lived beside the shared automation now fails deployment with "hook script not found" until you move it into a packaged folder such as `custom-hooks/` and rebuild. Treat the artefact contents as a contract: if deployment needs a file, it belongs in a folder BUILD packages deliberately. Independent Code App and Power Pages code-site projects build concurrently under `build.parallel` / `build.maxParallel` (default 2) where their paths don't conflict, while uploads that share one target stay sequential.

Build versions combine a `MAJOR.MINOR` line, the CI run number as `PATCH` and a normalised branch suffix: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion; there's no stable promotion workflow. `build-version.json` records version, branch, commit, provider and run ID, and an annotated source tag such as `v2.1.42-main` points to the commit. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

The solution version collision guard fingerprints each package in an annotated `alm4dv/solution-content/<solution>/<version>` tag. Identical rebuilds pass, while different content under a claimed version fails BUILD. Claims are append-only and may remain after a later failure, intentionally leaving a version gap; the guard is enabled by default and requires the build identity to fetch `origin` and create tags. See the [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard).

Solution Checker runs with the runner's non-interactive Azure identity (client secret, GitHub OIDC, Azure DevOps federation or managed identity through DefaultAzureCredential). Configure `solutionCheck` globally or per solution with thresholds and overrides; deployment validation can deploy a baseline and candidate to a configured environment. The generated GitHub workflow triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or merge queue; configure branch policies or rulesets when a failed build must block merges. On Azure DevOps, BUILD publishes the `artifacts` pipeline artefact and a source tag; on GitHub, it publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route and supplies BUILD's dependency-ordered packing, version derivation, collision guard, lock, validation and publishing as generated callers. Power Platform Build Tools and Microsoft's GitHub Actions supply the underlying steps, but custom pipelines and workflows must build and maintain the surrounding process themselves.

### Custom Azure DevOps pipeline

Power Platform Build Tools provides tasks such as `PowerPlatformToolInstaller@2`, `PowerPlatformWhoAmi@2`, `PowerPlatformExportSolution@2`, `PowerPlatformUnpackSolution@2`, `PowerPlatformPackSolution@2` and `PowerPlatformChecker@2`, along with standard Azure Pipelines publishing. To match ALM4Dataverse you would have to build and maintain the release pipeline structure: keep development export in a separate sync job and pack the reviewed source commit on every build, unpack unmanaged source as `Unmanaged` even when packing a managed package, configure `ErrorLevel`/`ErrorThreshold` or `FailOnPowerAppsCheckerAnalysisError` when the checker must block a build, add a deployment job or separate pipeline for optional validation against a disposable target environment, record build identity and tool versions, and ensure deployment jobs never export or pack.

### Custom GitHub Actions workflow

Microsoft's GitHub Actions provide `microsoft/powerplatform-actions/actions-install@v1`, `pack-solution@v1` and `check-solution@v1`, with `export-solution@v1` and `unpack-solution@v1` available for a separate development sync workflow, and `actions/upload-artifact` or a GitHub Release to store the package. To match ALM4Dataverse you would have to build and maintain a sync workflow, commit-SHA and tool-version manifest, pinned tooling and release publishing. `check-solution@v1` uploads checker logs to the workflow run but doesn't expose ALM4Dataverse-style severity thresholds, so you must inspect the report, add a step that fails on the findings you care about, or rely on Solution Checker enforcement in managed environments when you need a blocking gate.

## References and implementation resources

### PAC CLI and packaging

- [Microsoft Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installation, authentication profiles, and command-line basics for build jobs.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.

### Build tools, tasks and GitHub Actions

- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — Azure DevOps extension overview and service connection setup.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — exact task inputs for packing, checking, importing, and deployment settings.
- [Power Platform GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's GitHub Actions for Power Platform operations.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and expressions.
- [GitHub-hosted runner images](https://github.com/actions/runner-images) — image contents and update cadence behind hosted-runner drift.

### Solution validation

- [Use Power Apps checker in the maker portal](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — rule categories, severity levels, and reading checker results.
- [Power Apps checker API overview](https://learn.microsoft.com/en-us/power-platform/alm/checker-api/overview) — programmatic checker integration for custom pipelines.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — solution import behaviour for comparison and troubleshooting.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse BUILD workflow, outputs, validation, collision guard, and cleanup.
- [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) — exact packaging tree produced by BUILD.
- [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and [build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing) — version derivation and build behaviour.
- [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check) — checker settings, authentication, and reports.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) — guided dependency overrides and lock behaviour.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — hook points, packaging, and repeatability.

## Related reading

- [Release artefacts, versions and evidence](artifact-management.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Environment topology](environment-topology.md)
- [Repository structure](repository-structure.md)
- [Testing and validation](testing-validation.md)
- [Release supply chain security](release-supply-chain.md)
- [Approaches compared](approach-comparison.md)
- [Delivery pipeline](delivery-pipeline.md)
