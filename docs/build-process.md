---
description: "How Power Platform builds resolve inputs, choose triggers and identities, validate solutions, and pin dependencies for predictable, repeatable releases."
---

# Building and validating a Power Platform release

A build isn't just a YAML job that zips up a solution. It's the point where reviewed source, configuration, data, assets and tooling become one versioned artefact, and the point where you get to prove that the package can be produced consistently and installed cleanly before anything reaches a real environment.

This page covers what goes into a build, what triggers it, which identity runs it, the sequence of steps you'll see in any Power Platform build, how static and deployment validation fit, and how to pin dependencies for repeatable builds. For what ends up inside the artefact and how to store and promote it, see [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md). For the hub overview and implementation tabs, see [Power Platform builds, packages, and release artefacts](build-and-artifacts.md).

## Build inputs, triggers, and identities

A build only works as well as the inputs it resolves. These are the four that matter:

| Input | Source | Purpose |
| --- | --- | --- |
| Source commit | Selected branch, tag, or commit SHA | Fixes reviewed source, projects, assets, and hooks |
| Application configuration | `alm-config.psd1` over shared defaults | Declares solutions, mappings, assets, hooks, checks, and pinned tools |
| Solution source and mapped projects | `solutions/<name>/` and `buildCommand` projects | Packed into managed and unmanaged archives |
| Data, assets, and tool pinning | Configured paths, hook output, shared ref, modules, NuGet, PAC CLI, Node.js, CLIs | Copied or resolved into the artefact and lock |

Builds run on branch pushes, manual runs, or an export dispatch on GitHub Actions. A failed build only blocks merges if you've configured a build validation branch policy on Azure DevOps or a required status check on GitHub. Watch out for the generated GitHub workflow: it triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or a merge queue. See [BUILD as a merge gate](https://alm4dataverse.github.io/latest/usage/building-releases/#use-build-as-a-merge-gate).

The **build identity** is the CI platform identity running the build, not the developer's account. It needs permission to read the repository, publish artefacts or Releases, and create source and content-claim tags. Solution Checker and deployment validation each need an identity for their service or environment; a package-only build needs no Dataverse target. Keep the build identity separate from setup and deployment identities, grant job-specific permissions, and protect branches, hooks and shared refs that execute under it. [Security, governance, and operations](security-governance.md) covers supply-chain controls.

## The build sequence step by step

These stages are typical of any Power Platform build. ALM4Dataverse implements them directly; custom pipelines using PAC CLI and provider tasks follow the same sequence.

![Build job sequence from trigger through solution packing, optional checks or validation, artefact publishing, selection of the exact build and deployment to Dataverse](assets/diagrams/build-sequence.svg)

*Figure 1. Build sequence from a reviewed commit to the artefact store and an unchanged deployment to a target environment.*

1. **Resolve source and configuration.** Check out the commit, merge `alm-config.psd1` over defaults, and fail early on invalid version lines, missing assets, or unknown solutions.
2. **Prepare pinned tooling.** Install PAC CLI, modules, NuGet packages, Node.js for code apps or sites, and configured CLIs.
3. **Run mapped commands.** Execute `buildCommand` entries to compile, bundle, sign, or generate content before packing.
4. **Pack both package types.** Produce managed and unmanaged zips in dependency order using derived mappings.
5. **Run optional checks.** When enabled, `pac solution check` fails BUILD on findings at or above the threshold.
6. **Claim and validate.** Create content-claim tags after checks pass, then optionally deploy a baseline and candidate to the validation environment using normal deployment and hooks.
7. **Assemble, publish, and record.** Copy the publishable tree, refuse symbolic links, Terraform state, or `.terraform` directories, publish artefacts and reports, create the source tag, and on GitHub attach the archive to a prerelease Release. Failed-build diagnostics never become release packages.

`preBuild` and `postBuild` hooks extend assembly; deployment hooks also run during validation, so they must tolerate validation targets. See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/).

## Validation during build

**Static validation** inspects packages without importing them; **deployment validation** installs them into a disposable or dedicated environment. Neither proves the application works. Functional testing is separate, as covered in [Testing and validation](testing-validation.md).

![Build validation flow checking solution version collisions, Solution Checker findings and BUILD validation before publishing an immutable artefact and deploying the same build identity](assets/diagrams/build-validation-flow.svg)

*Figure 2. Version claims, static checks, and deployment validation decide whether a build becomes a publishable artefact.*

**PAC Solution Checker** statically analyses packed solutions, reporting findings by severity without importing them or assessing runtime behaviour. Configure it globally with `solutionCheck` and override per solution; the fail threshold defaults to `Critical`, with rule set, geography, exclusions, overrides and parallel limit configurable. Authentication uses the runner's non-interactive Azure identity: client secret, GitHub OIDC, Azure DevOps federation, or managed identity through DefaultAzureCredential. Reports include `summary.md`, `solution-check-summary.json`, per-solution logs and a `solution-check-report` artefact. See [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check).

**Deployment validation** asks whether the package installs or upgrades in a real environment. The validation environment is updated in place and mutated by solutions, hooks and data migrations; concurrent builds sharing it interfere. An optional **baseline** deploys a prior successful build first, selected by a pointer such as `@TEST` or a fixed build identifier. If baseline resolution, download or deployment fails, BUILD stops before the candidate; a baseline doesn't restore a snapshot or guarantee a downgrade. Use a target that's safe to rebuild, serialise builds sharing it, and see the [BUILD validation guide](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation).

> [!WARNING]
> **A validation environment is mutated by design.** Imports, hooks and baseline deployments
> change it. Serialise builds, use a disposable target, and don't treat a successful
> validation import as proof that users can complete their work.

## Reproducible builds and dependency pinning

Reproducibility has two layers. **Release identity** means deployment uses a published artefact and never rebuilds it; that part is mandatory. **Build repeatability** means a future rebuild resolves predictable inputs, and that's a spectrum because hosted images, cloud services and package feeds aren't fully under your control. For what counts as a dependency and what pinned versus floating versions mean for repeatability and security, see [Dependencies and pinning](dependencies-and-pinning.md). The table below maps those controls to ALM4Dataverse configuration.

| Dependency | Typical configuration | What the build records | Main limit |
| --- | --- | --- | --- |
| PAC CLI | `pacCliVersion` exact or floating | Installed version in lock | Floating selectors resolve differently over time |
| PowerShell modules and NuGet | `scriptDependencies`, `nugetDependencies` | Exact versions loaded or downloaded | Shared defaults impose minimums; packages execute code |
| Node.js | `nodeVersion` major or exact | Resolved runtime where used | Major selectors accept newer patches |
| Infrastructure CLIs | `azureCliVersion`, `bicepCliVersion`, `terraformCliVersion` | Versions used by build and deploy | Provider downloads and state stay external |
| Runner or container | Provider config or `runner` | Run metadata, not image contents | Hosted images change on provider schedule |

Pin exact versions where audit or reproducibility needs justify the maintenance, and record the lock for every build. Later deployment jobs read the dependency lock from the artefact, so a version change affects the next build, not an old package. See [runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) and [job runners](https://alm4dataverse.github.io/stable/config/alm-config/#job-runners).

Build commands need similar discipline: use lockfiles, avoid unpinned downloads, and avoid timestamps or machine paths in generated output. Job containers give consistent tools but don't replace the host runner. Self-hosted runners can be pinned and patched, but they add patching, trust, cleanup and credential-isolation duties. Because checker behaviour and feeds can't be frozen, retain and deploy the artefact, not a future rebuild.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse's generated BUILD caller turns a branch commit into a numbered package that later deployment stages select by exact identity. It reads solutions in dependency order from `alm-config.psd1`, runs mapped `buildCommand` entries, packs managed and unmanaged packages, copies configured assets and data, snapshots shared deployment scripts and defaults, and writes `scriptDependencies.lock.json` and `build-version.json`. Later deployment jobs use the packaged scripts and lock, so tool changes affect the next build, not an older artefact.

    A **build version** identifies build, branch and run. ALM4Dataverse derives it from a `MAJOR.MINOR` line, the CI run number as `PATCH`, and a normalised branch name as the prerelease identifier: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion; there's no stable promotion workflow. `build-version.json` records version, branch, commit, provider and run ID, and an annotated source tag such as `v2.1.42-main` points to the commit. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

    The **solution version collision guard** fingerprints each package in an annotated `alm4dv/solution-content/<solution>/<version>` tag. Identical rebuilds pass, while different content under a claimed version fails BUILD. Claims are append-only and may remain after a later failure, intentionally leaving a version gap; the guard is enabled by default and requires the build identity to fetch `origin` and create tags. See the [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard).

    Solution Checker can run globally or per solution with thresholds and overrides, and deployment validation can deploy a baseline and candidate to a configured environment. BUILD doesn't add branch policies or pull-request gates; configure them when a failed build must block merges. On GitHub the generated workflow triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or merge queue. For outputs, Azure DevOps publishes the `artifacts` pipeline artefact and a source tag; GitHub publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

=== "Custom Azure DevOps pipeline"

    Use the Power Platform Build Tools in a build pipeline, with a development service connection for export and no target service connection for a package-only build. A minimal sequence is:

    ```yaml
    steps:
      - task: PowerPlatformToolInstaller@2
      - task: PowerPlatformWhoAmi@2
        inputs:
          authenticationType: PowerPlatformSPN
          PowerPlatformSPN: contoso-dev
      - task: PowerPlatformExportSolution@2
        inputs:
          authenticationType: PowerPlatformSPN
          PowerPlatformSPN: contoso-dev
          SolutionName: ContosoCore
          SolutionOutputFile: $(Build.ArtifactStagingDirectory)/ContosoCore.zip
      - task: PowerPlatformUnpackSolution@2
        inputs:
          SolutionInputFile: $(Build.ArtifactStagingDirectory)/ContosoCore.zip
          SolutionTargetFolder: solutions/ContosoCore
          SolutionType: Managed
      - task: PowerPlatformPackSolution@2
        inputs:
          SolutionSourceFolder: solutions/ContosoCore
          SolutionOutputFile: $(Build.ArtifactStagingDirectory)/ContosoCore_managed.zip
          SolutionType: Managed
      - task: PowerPlatformChecker@2
        inputs:
          PowerPlatformSPN: contoso-dev
          FilesToAnalyze: '$(Build.ArtifactStagingDirectory)/ContosoCore_managed.zip'
          RuleSet: '0ad12346-e108-40b8-a956-9a8f95ea18c9'
      - publish: $(Build.ArtifactStagingDirectory)
        artifact: release-$(Build.BuildId)
    ```

    Set the service connection and branch conditions as variables, pin task versions and add a deployment job or separate pipeline for optional BUILD validation against a disposable target environment.

=== "Custom GitHub Actions workflow"

    Use a clean hosted runner, explicit Node and tool setup, and Microsoft's Power Platform Actions. They authenticate with an application user's `app-id`, `client-secret` and `tenant-id`; use an environment or repository secret scoped to the workflow. The equivalent workflow is:

    ```yaml
    jobs:
      build:
        runs-on: ubuntu-latest
        permissions:
          contents: read
          actions: write
        steps:
          - uses: actions/checkout@<commit-sha>
          - uses: microsoft/powerplatform-actions/actions-install@v1
          - uses: microsoft/powerplatform-actions/pack-solution@v1
            with:
              solution-folder: solutions/ContosoCore
              solution-file: out/ContosoCore_managed.zip
              solution-type: Managed
          - uses: microsoft/powerplatform-actions/check-solution@v1
            with:
              environment-url: ${{ vars.DEV_URL }}
              app-id: ${{ secrets.PP_APP_ID }}
              client-secret: ${{ secrets.PP_CLIENT_SECRET }}
              tenant-id: ${{ secrets.PP_TENANT_ID }}
              path: out/ContosoCore_managed.zip
              geo: Europe
          - uses: actions/upload-artifact@<commit-sha>
            with:
              name: release-${{ github.sha }}
              path: out/
    ```

    Add `export-solution@v1` and `unpack-solution@v1` steps before packing when the workflow exports from development as well. For workload identity federation instead of a client secret, use `pac` CLI steps with GitHub OIDC (`id-token: write`) and a federated Entra credential; `powerplatform-actions` currently expects application credentials.

## References and implementation resources

### PAC CLI and packaging

- [Microsoft Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installation, authentication profiles, and command-line basics for build jobs.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.

### Build tools, tasks, and GitHub Actions

- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — exact task inputs for packing, checking, importing, and deployment settings.
- [Power Platform GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's GitHub Actions for Power Platform operations.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and expressions.

### Solution validation

- [Use Power Apps checker in the maker portal](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — rule categories, severity levels, and reading checker results.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse BUILD workflow, outputs, validation, collision guard, and cleanup.
- [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and [build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing) — version derivation and build behaviour.
- [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check) — checker settings, authentication, and reports.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) — guided dependency overrides and lock behaviour.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — hook points, packaging, and repeatability.

## Related reading

- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM approaches compared](approaches.md)
