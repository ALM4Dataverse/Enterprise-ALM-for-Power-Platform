---
description: "How Power Platform builds resolve inputs, validate solutions and pin dependencies, with concrete ALM4Dataverse, Azure DevOps and GitHub steps."
---

# Building and validating a Power Platform release

A build isn't just a YAML job that zips up a solution. It's the point where reviewed source, configuration, data, assets and tooling become one versioned artefact, and the point where you get to prove that the package can be produced consistently and installed cleanly before anything reaches a real environment.

This page covers what goes into a build, what triggers it, which identity runs it, the sequence of steps you'll see in any Power Platform build, how static and deployment validation fit, and how to pin dependencies for repeatable builds. For what ends up inside the artefact and how to store and promote it, see [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md). For the hub overview, see [Power Platform builds, packages, and release artefacts](build-and-artifacts.md); the implementation tabs below give concrete tasks, actions and YAML for all three enterprise routes.

## Build inputs, triggers, and identities

A build only works as well as the inputs it resolves. These are the four that matter:

| Input | Source | Purpose |
| --- | --- | --- |
| Source commit | Selected branch, tag, or commit SHA | Fixes reviewed source, projects, assets, and hooks |
| Application configuration | Application manifest or `alm-config.psd1` over shared defaults | Declares solutions, mappings, assets, hooks, checks and pinned tools |
| Solution source and mapped projects | `solutions/<name>/` and mapped build projects (such as `buildCommand` projects in ALM4Dataverse) | Packed into managed and unmanaged archives |
| Data, assets, and tool pinning | Configured paths, hook output, shared ref, modules, NuGet, PAC CLI, Node.js, CLIs | Copied or resolved into the artefact and lock |

Builds run on branch pushes, manual runs, or an export dispatch on GitHub Actions. A failed build only blocks merges if you've configured a build validation branch policy on Azure DevOps or a required status check on GitHub. Watch out for the generated GitHub workflow: it triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or a merge queue. See [BUILD as a merge gate](https://alm4dataverse.github.io/stable/usage/building-releases/#use-build-as-a-merge-gate).

The **build identity** is the CI platform identity running the build, not the developer's account. It needs permission to read the repository, publish artefacts or Releases, and create the tags used for build identity and version claims. Solution Checker and deployment validation each need an identity for their service or environment; a package-only build needs no Dataverse target. Keep the build identity separate from setup and deployment identities, grant job-specific permissions, and protect branches, hooks and shared refs that execute under it. [Security, governance, and operations](security-governance.md) covers supply-chain controls.

## The build sequence step by step

These stages are typical of any Power Platform build. ALM4Dataverse implements them directly; custom Azure DevOps pipelines and custom GitHub Actions workflows follow the same sequence with their own tasks and actions.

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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    The generated BUILD caller reads solutions in dependency order from `alm-config.psd1`, runs mapped `buildCommand` entries, snapshots shared deployment scripts and defaults, and writes `scriptDependencies.lock.json` and `build-version.json`. Later deployment jobs use the packaged scripts and lock, so tool changes affect the next build, not an older artefact.

    Build versions combine a `MAJOR.MINOR` line, the CI run number as `PATCH` and a normalised branch suffix: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion; there's no stable promotion workflow. `build-version.json` records version, branch, commit, provider and run ID, and an annotated source tag such as `v2.1.42-main` points to the commit. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

    The solution version collision guard fingerprints each package in an annotated `alm4dv/solution-content/<solution>/<version>` tag. Identical rebuilds pass, while different content under a claimed version fails BUILD. Claims are append-only and may remain after a later failure, intentionally leaving a version gap; the guard is enabled by default and requires the build identity to fetch `origin` and create tags. See the [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard).

    Solution Checker runs with the runner's non-interactive Azure identity (client secret, GitHub OIDC, Azure DevOps federation or managed identity through DefaultAzureCredential). Configure `solutionCheck` globally or per solution with thresholds and overrides; deployment validation can deploy a baseline and candidate to a configured environment. The generated GitHub workflow triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or merge queue; configure branch policies or rulesets when a failed build must block merges. On Azure DevOps, BUILD publishes the `artifacts` pipeline artefact and a source tag; on GitHub, it publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    The example below shows an end-to-end export and pack path; in a release pipeline, keep export in a separate sync job and pack the reviewed source commit on every build. Unpack unmanaged source as `Unmanaged` even when you pack a managed package.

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
          SolutionType: Unmanaged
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

    Configure the checker's `ErrorLevel`/`ErrorThreshold` or `FailOnPowerAppsCheckerAnalysisError` inputs when it must block a build, and add a deployment job or separate pipeline for optional validation against a disposable target environment. Deployment jobs should never export or pack.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    The workflow below packs from committed source, runs `check-solution@v1` and uploads the archive; supply the development URL and application credentials from environment variables and secrets as described in the baseline.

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

    Add `export-solution@v1` and `unpack-solution@v1` steps in a separate sync workflow when you export from development. `check-solution@v1` uploads checker logs to the workflow run; it doesn't expose ALM4Dataverse-style severity thresholds, so inspect the report, add a step that fails on the findings you care about, or rely on Solution Checker enforcement in managed environments when you need a blocking gate.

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
