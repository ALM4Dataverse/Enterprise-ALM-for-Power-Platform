---
description: "Compare how Power Platform build, packaging and release artefact approaches work, then find focused detail on building, validating and promoting releases."
---

# Power Platform builds, packages, and release artefacts

A build takes a reviewed source commit and turns it into a release artefact that later stages select by exact identity. In a healthy Power Platform process, the package you validated in test is the package you deploy to production. It isn't exported, compiled or repacked on the way. Dataverse solutions are stateful: deployments upgrade environments, skip same-version imports and run PowerShell that changes records, so a firm build boundary limits risk. A real release also carries data, hooks, scripts, assets and pinned tooling.

So where does the detail live? This page is the hub. Below you'll find implementation tabs for ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows, the pitfalls to watch for, and the references to go deeper. The companion pages take the technical detail:

- [Building and validating a Power Platform release](build-process.md) covers build inputs, triggers and identities, the build sequence step by step, static and deployment validation, and reproducible builds with dependency pinning.
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md) covers what a release artefact contains, how build, solution and release versions differ, managed and unmanaged packages, and how to store, retain and promote artefacts.
- [Dependencies and pinning](dependencies-and-pinning.md) explains how tool versions, actions, lockfiles and shared automation affect build repeatability and supply-chain security.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse's BUILD workflow or pipeline turns a branch commit into a numbered package selected by exact identity in later deployment stages. It reads solutions in dependency order from `alm-config.psd1`, runs mapped build commands, packs managed and unmanaged packages, copies configured assets and data, snapshots shared deployment scripts and defaults, and writes `scriptDependencies.lock.json` and `build-version.json`. Later deployment jobs use the packaged scripts and lock, so tool changes affect the next build, not an older artefact. [Building and validating a Power Platform release](build-process.md) walks through that sequence, the validation options and dependency pinning.

    The build version combines branch-based `MAJOR.MINOR` lines with the CI run number and a branch suffix. Solution version reservations and content claims are documented in the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/); the collision guard is enabled by default and requires the build identity to fetch `origin` and create tags. Solution Checker can run globally or per solution with thresholds and overrides, and deployment validation can deploy a baseline and candidate to a configured environment. BUILD doesn't add branch policies or pull-request gates; configure them yourself when a failed build must block merges.

    Azure DevOps publishes the `artifacts` pipeline artefact and a source tag. GitHub publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset. GitHub cleanup protects pointer-referenced Releases, writes metadata tags before deletion, and leaves source and gate tags alone; Azure DevOps retention follows project policy. [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md) explains the versioning, contents, storage and promotion detail. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

=== "Custom Azure DevOps pipeline"

    Use the Power Platform Build Tools (or `pac` CLI scripts) in a dedicated build pipeline. A typical pipeline installs tools with `PowerPlatformToolInstaller@2`, verifies connectivity with `PowerPlatformWhoAmi@2`, packs source with `PowerPlatformPackSolution@2`, runs `PowerPlatformChecker@2`, publishes artefacts with `PublishPipelineArtifact` and tags the build. The deployment pipeline references that build and never packs again.

    Keep build identity separate from deployment identity: the build service connection can read the source and publish artefacts, while deployment service connections are authorised only for their target environments. Pin task versions, record tool versions in the manifest and keep artefacts longer than approval and recovery windows.

=== "Custom GitHub Actions workflow"

    Use `microsoft/powerplatform-actions/actions-install@v1` to install pinned PAC tooling, then `pack-solution@v1` and optionally `check-solution@v1` in a build workflow. Upload the package with `actions/upload-artifact` or attach it to a GitHub Release. Record the commit SHA, workflow run ID, tool versions and checksums in a manifest.

    Keep the build job on a clean hosted runner with `contents: read` and no environment secrets. Pin every third-party action to a commit SHA. Deployment workflows download the same artefact by name or Release tag and never rebuild from source. If you use a custom container or self-hosted runner, treat its image and credentials as part of the release supply chain.

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Baking target-specific values into the build | Builds behave differently and secrets may leak | Keep connection IDs, variable values and secrets in provider configuration; store only keys and defaults in source |
| Storing secrets, state, or accidental data in artefacts | Artefacts are widely readable and long-lived | Use CI secret stores, review hook outputs, exclude state and generated output, archive only deliberate data |
| Moving or deleting tags, or reusing a version | Destroys the audit trail and version semantics | Keep release tags and claims append-only; keep the collision guard enabled |
| Rebuilding instead of promoting, or trusting old builds for rollback | Tools drift and downgrades may not reverse | Retain artefacts, pin tools, and use tested forward-fix or restore recovery |
| Letting retention lapse | The build needed for audit, baseline or recovery disappears | Align retention and cleanup with recovery windows; retain fixed baselines |
| Sharing one validation environment without coordination | Concurrent builds interfere and results mislead | Serialise builds or use separate validation targets; reset deliberately |
| Treating checker success or a clean import as proof of behaviour | Static rules and deployment mechanics don't exercise user scenarios | Add smoke tests and functional testing proportional to release risk |

> [!TIP]
> **Retention is a recovery control.** Keep artefacts and tags long enough for approval,
> audit and recovery windows, and retain named baseline builds needed for validation or
> forward-fix work.

## References and implementation resources

### PAC CLI and packaging

- [Microsoft Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installation, authentication profiles, and command-line basics for build jobs.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) — mapping semantics (`Folder`, `FileToFile`, `FileToPath`) used when packing solutions.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed versus unmanaged solutions, layering, and downstream deployment.
- [`pac solution import` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution#pac-solution-import) — switches such as `--activate-plugins`, `--force-overwrite`, `--import-as-holding`, and `--settings-file`.

### Build tools, tasks, and GitHub Actions

- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — Azure DevOps extension overview and service connection setup.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — exact task inputs for packing, checking, importing, and deployment settings.
- [Power Platform GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — Microsoft's GitHub Actions for Power Platform operations.
- [GitHub `upload-artifact` action](https://github.com/actions/upload-artifact) and [`download-artifact` action](https://github.com/actions/download-artifact) — artefact upload, download, and retention inputs.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and expressions.
- [GitHub-hosted runner images](https://github.com/actions/runner-images) — image contents and update cadence behind hosted-runner drift.

### Artefact storage, retention, and releases

- [Publish and download pipeline artifacts in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) — pipeline artefact storage and consumption.
- [Set retention policies for pipelines and releases](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) — retention configuration for runs and artefacts.
- [Workflow artifacts in GitHub Actions](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) — artefact retention, access, and limits.
- [About releases in GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) — Releases, tags, and durable release assets.
- [Azure Pipelines hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted) — hosted image behaviour and job limits.
- [Azure Pipelines caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/caching/) and [GitHub Actions limits](https://docs.github.com/en/actions/reference/limits) — caching patterns, runtime limits, and storage constraints.

### Solution validation

- [Use Power Apps checker in the maker portal](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — rule categories, severity levels, and reading checker results.
- [Power Apps checker API overview](https://learn.microsoft.com/en-us/power-platform/alm/checker-api/overview) — programmatic checker integration for custom pipelines.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — solution import behaviour for comparison and troubleshooting.
- [Managed environment overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — managed environment capabilities and prerequisites.

### Power Platform Pipelines and native Git integration

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — automatic export and host storage, same-artefact stage promotion, managed environment requirements, and limitations.
- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — maker workflow, preflight checks, and connection or variable prompts.
- [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — supported extensibility points for custom integration.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native solution source control and building managed packages from source.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse BUILD workflow, outputs, validation, collision guard, and cleanup.
- [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) — exact packaging tree produced by BUILD.
- [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and [build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing) — version derivation and build behaviour.
- [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check) — checker settings, authentication, and reports.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) — guided dependency overrides and lock behaviour.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — hook points, packaging, and repeatability.

## Related reading

- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
