---
description: "Turn reviewed Power Platform source into immutable, validated release artifacts, with guidance on versioning, pinning, retention, and promotion."
---

# Power Platform builds, packages, and release artifacts

A build turns a reviewed source commit into a release artifact that later stages select by exact identity. In a healthy Power Platform process, the package validated in test is the package deployed to production. It is not exported, compiled, or repacked on the way. Dataverse solutions are stateful: deployments upgrade environments, skip same-version imports, and run PowerShell that changes records, so a firm build boundary limits risk. A real release also carries data, hooks, scripts, assets, and pinned tooling.

This page explains what a release artifact contains, how build, solution, and release versions differ, how validation and pinning fit in, and how to store and retire artifacts without losing a build you may need later.

## What a release artifact is

A **release artifact** is the complete versioned output of one build: managed and unmanaged solution packages, configured assets and hooks, deployment configuration, a snapshot of deployment scripts, a dependency lock, and metadata linking all of it to a source commit and pipeline run.

![From reviewed commit to immutable build artifact](assets/diagrams/build-artifact-lineage.svg)

*Figure 1. A reviewed commit becomes one immutable artifact containing packages, settings templates, assets and hooks, and a dependency lock; every target receives that same artifact with its own settings.*

The diagram shows one reviewed commit producing one artifact, each target receiving it with its own configuration, and evidence attaching to its build identity. "Immutable" is practical: deployment never repackages a published build, and changing a hook, mapping, script default, or pinned module creates a new build. Target credentials and values stay outside the artifact. See the [artifact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) and [what never goes in the repository](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository).

## Build inputs, triggers, and identities

| Input | Source | Purpose |
| --- | --- | --- |
| Source commit | Selected branch, tag, or commit SHA | Fixes reviewed source, projects, assets, and hooks |
| Application configuration | `alm-config.psd1` over shared defaults | Declares solutions, mappings, assets, hooks, checks, and pinned tools |
| Solution source and mapped projects | `solutions/<name>/` and `buildCommand` projects | Packed into managed and unmanaged archives |
| Data, assets, and tool pinning | Configured paths, hook output, shared ref, modules, NuGet, PAC CLI, Node.js, CLIs | Copied or resolved into the artifact and lock |

Builds run on branch pushes, manual runs, or an export dispatch on GitHub Actions. A failed build blocks merges only with a build validation branch policy on Azure DevOps or a required status check on GitHub; the generated GitHub workflow triggers on pushes rather than `pull_request`, so merge-result validation needs an extra workflow or merge queue. See [BUILD as a merge gate](https://alm4dataverse.github.io/latest/usage/building-releases/#use-build-as-a-merge-gate).

The **build identity** is the CI platform identity running the build, not the developer's account. It needs permission to read the repository, publish artifacts or Releases, and create source and content-claim tags. Solution Checker and deployment validation need an identity for their service or environment; a package-only build needs no Dataverse target. Keep it separate from setup and deployment identities, grant job-specific permissions, and protect branches, hooks, and shared refs that execute under it. [Security, governance, and operations](security-governance.md) covers supply-chain controls.

## Build, solution, and release versions

| Identifier | Example | Assigned by | Scope and use |
| --- | --- | --- | --- |
| Solution version | `1.4.0.7` | Export | One solution; Dataverse compares during import and may skip same version |
| Build version | `2.1.42-main` | Branch version line, run number, branch name | One build; recorded in `build-version.json` and source tag, always with a branch suffix |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control provider | Selects the exact artifact and records what was deployed where |

A **solution version** is the four-part version in `solutions/<name>/Other/Solution.xml`. Export increments it when solution content changes; one build can contain different versions. Deployment updates on a major-minor match, stages an upgrade otherwise, and skips the installed same version, so changed content needs a version increment. The **solution version collision guard** fingerprints each package in an annotated `alm4dv/solution-content/<solution>/<version>` tag: identical rebuilds pass, while different content under a claimed version fails BUILD. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence) and [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard).

A **build version** identifies build, branch, and run. ALM4Dataverse derives it from a `MAJOR.MINOR` line, the CI run number as `PATCH`, and a normalized branch name as the prerelease identifier: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion; there is no stable promotion workflow. `build-version.json` records version, branch, commit, provider, and run ID; an annotated source tag such as `v2.1.42-main` points to the commit. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and the [Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID or a GitHub Release tag, BUILD name, or run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers such as `deployed/<environment>` and GitHub gate tags support baseline selection and stage order, but are not backups or rollback guarantees; do not move or fabricate them. See [deployment tags](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-tags).

## The build sequence step by step

These stages are typical of any Power Platform build. ALM4Dataverse implements them directly; custom pipelines using PAC CLI and provider tasks follow the same sequence.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer or EXPORT
    participant Build as BUILD job
    participant Checks as Checker or validation
    participant Store as Artifact store
    participant Deploy as DEPLOY stage
    participant Target as Dataverse

    Dev->>Build: Push, dispatch EXPORT, or start run
    Build->>Build: Pack solutions and assemble artifact
    opt Solution Checker or deployment validation enabled
        Build->>Checks: Check packages or validate baseline and candidate
        Checks-->>Build: Pass or fail the build
    end
    Build->>Store: Publish artifact and source tag
    Deploy->>Store: Select the exact build identity
    Store-->>Deploy: Download the package unchanged
    Deploy->>Target: Apply settings, import, run hooks
    Target-->>Deploy: Deployment result and solution history
```

*Figure 2. Build sequence from a reviewed commit to the artifact store and an unchanged deployment to a target environment.*

1. **Resolve source and configuration.** Check out the commit, merge `alm-config.psd1` over defaults, and fail early on invalid version lines, missing assets, or unknown solutions.
2. **Prepare pinned tooling.** Install PAC CLI, modules, NuGet packages, Node.js for code apps or sites, and configured CLIs.
3. **Run mapped commands.** Execute `buildCommand` entries to compile, bundle, sign, or generate content before packing.
4. **Pack both package types.** Produce managed and unmanaged zips in dependency order using derived mappings.
5. **Run optional checks.** When enabled, `pac solution check` fails BUILD on findings at or above the threshold.
6. **Claim and validate.** Create content-claim tags after checks pass, then optionally deploy a baseline and candidate to the validation environment using normal deployment and hooks.
7. **Assemble, publish, and record.** Copy the publishable tree, refuse symbolic links, Terraform state, or `.terraform` directories, publish artifacts and reports, create the source tag, and on GitHub attach the archive to a prerelease Release. Failed-build diagnostics are never release packages.

`preBuild` and `postBuild` hooks extend assembly; deployment hooks also run during validation, so they must tolerate validation targets. See [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/).

## Validation during build

**Static validation** inspects packages without importing them; **deployment validation** installs them into a disposable or dedicated environment. Neither proves the application works; functional testing is separate, as covered in [Testing and validation](testing-validation.md).

```mermaid
flowchart TB
    A["Reviewed commit and merged configuration"] --> B["Build commands and solution packing"]
    B --> C{"Solution version already claimed?"}
    C -->|Different package content| D["Fail build and increment solution version"]
    C -->|Same content or new version| E{"Solution Checker enabled?"}
    E -->|Findings at or above threshold| D
    E -->|Pass or not enabled| F{"BUILD validation enabled?"}
    F -->|No| H["Publish immutable artifact and source tag"]
    F -->|Yes| G["Deploy optional baseline then candidate"]
    G -->|Failure| D
    G -->|Success| H
    H --> I["Deploy the same artifact by exact build identity"]
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    class A,B,E,F,G,I core
    class C accent
    class D warn
    class H core
```

*Figure 3. Version claims, static checks, and deployment validation decide whether a build becomes a publishable artifact.*

**PAC Solution Checker** statically analyzes packed solutions, reporting findings by severity without importing them or assessing runtime behavior. Configure it globally with `solutionCheck` and override per solution; fail threshold defaults to `Critical`, with rule set, geography, exclusions, overrides, and parallel limit configurable. Authentication uses the runner's non-interactive Azure identity: client secret, GitHub OIDC, Azure DevOps federation, or managed identity through DefaultAzureCredential. Reports include `summary.md`, `solution-check-summary.json`, per-solution logs, and a `solution-check-report` artifact. See [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check).

**Deployment validation** asks whether the package installs or upgrades in a real environment. The validation environment is updated in place and mutated by solutions, hooks, and data migrations; concurrent builds sharing it interfere. An optional **baseline** deploys a prior successful build first, selected by a pointer such as `@TEST` or a fixed build identifier. If baseline resolution, download, or deployment fails, BUILD stops before the candidate; a baseline does not restore a snapshot or guarantee a downgrade. Use a target safe to rebuild, serialize builds sharing it, and see the [BUILD validation guide](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation).

## Reproducible builds and dependency pinning

Reproducibility has two layers. **Release identity** means deployment uses a published artifact and never rebuilds it; this is mandatory. **Build repeatability** means a future rebuild resolves predictable inputs, a spectrum because hosted images, cloud services, and package feeds are not fully under your control.

| Dependency | Typical configuration | What the build records | Main limit |
| --- | --- | --- | --- |
| PAC CLI | `pacCliVersion` exact or floating | Installed version in lock | Floating selectors resolve differently over time |
| PowerShell modules and NuGet | `scriptDependencies`, `nugetDependencies` | Exact versions loaded or downloaded | Shared defaults impose minimums; packages execute code |
| Node.js | `nodeVersion` major or exact | Resolved runtime where used | Major selectors accept newer patches |
| Infrastructure CLIs | `azureCliVersion`, `bicepCliVersion`, `terraformCliVersion` | Versions used by build and deploy | Provider downloads and state stay external |
| Runner or container | Provider config or `runner` | Run metadata, not image contents | Hosted images change on provider schedule |

Pin exact versions where audit or reproducibility needs justify the maintenance, and record the lock for every build. Later deployment jobs read the dependency lock from the artifact, so a version change affects the next build, not an old package. See [runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) and [job runners](https://alm4dataverse.github.io/stable/config/alm-config/#job-runners).

Build commands need similar discipline: use lockfiles, avoid unpinned downloads, and avoid timestamps or machine paths in generated output. Job containers give consistent tools but do not replace the host runner. Self-hosted runners can be pinned and patched but add patching, trust, cleanup, and credential-isolation duties. Because checker behavior and feeds cannot be frozen, retain and deploy the artifact, not a future rebuild.

## Managed and unmanaged packages and artifact contents

| Aspect | Managed package | Unmanaged package |
| --- | --- | --- |
| Primary use | Downstream test, validation, pre-production, and production targets | Development environments and source exports |
| Effect of import | Adds or updates a managed layer; upgrade can remove components and data | Merges into the environment and can conflict with existing customizations |
| Version behavior | Same-version import is skipped unless an upgrade or holding workflow applies | Synchronizes development source but is not a clean reset or three-way merge |
| ALM4Dataverse default | Deployed by `DEPLOY` and build validation | Used by `IMPORT`; a solution can set `deployUnmanaged` |

A self-contained artifact includes packed managed and unmanaged solutions, `alm-config.psd1` with settings keys and templates, configured assets and data, hook scripts, the shared deployment script snapshot under `alm/`, a dependency lock, `build-version.json`, optional managed identity certificate metadata, and any Solution Checker reports. Hooks run from the artifact, so every file they read must be packaged under `assets` or `data`.

Keep several things out. Secrets, tokens, client secret values, and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names, and target URLs belong in provider environment configuration, as covered in [Deployment settings, connections, and identities](deployment-settings.md). Infrastructure state files, `.terraform` directories, and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data captured by accident. The build's symlink and Terraform checks are guard rails, not a general secret scanner, so review hook outputs and assets like code.

## Artifact storage, retention, and promotion

Artifacts contain executable scripts and hooks. Limit write access to stores and release channels, protect branches that change build definitions, and treat published artifacts like production binaries.

| Capability | Azure DevOps | GitHub Actions |
| --- | --- | --- |
| Build output | Pipeline artifact `artifacts`, optional `solution-check-report` | Actions artifact `artifacts.zip`, optional `solution-check-report.zip` |
| Durable copy | Pipeline artifact retained by project or pipeline policy | Same archive attached to a prerelease Release |
| Deployment selection | Selected `build` pipeline resource run | Exact Release tag, BUILD name, or run ID; Release asset preferred, Actions artifact fallback |
| Cleanup control | Project or pipeline retention policy | `CLEANUP-RELEASES` workflow on schedule, delete events, and manual runs |

Retention is operational. Azure DevOps retention policies decide how long runs and artifacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artifacts have limited default retention; Release assets live until deletion. Cleanup keeps the newest configured Releases per branch (default 10) plus Releases referenced by active `deployed/<environment>` pointers, and before deleting writes an `alm4dataverse/metadata/<release-tag>` tag that preserves identity but not asset files. Cleanup has no dry run and can remove a fixed baseline Release not referenced by an active pointer. Archive artifacts outside CI for longer compliance needs. See [GitHub Release cleanup](https://alm4dataverse.github.io/stable/usage/building-releases/#github-release-cleanup).

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artifact contents and changes since the target's last deployment, with the comparison report (preview) where available.
3. Confirm target settings, connections, process owner, roles, and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership, and behavior.

Promoting is not rebuilding, and redeploying an older build is not a guaranteed rollback: downgrades, removed components, unmanaged layers, and data migrations can make reverse deployment unsafe. Retain artifacts and backups your tested recovery strategy needs; see [Retry, redeploy, and recovery](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery).

## How common approaches handle builds and artifacts

| Approach | Build and artifact model | Strengths | Limitations and fit boundaries |
| --- | --- | --- | --- |
| Manual export and import | Export zips from development and import them through the portal or PAC CLI; files live wherever the team stores them | Immediate, no pipeline setup, simple mental model | Weak lineage, manual import settings, no automated validation; fits prototypes, learning, recovery, not multi-environment promotion |
| Built-in Dataverse Git integration | Makers commit unmanaged source to a bound Git repository; managed packages are built separately, such as with `pac solution pack` or Power Platform Pipelines | Maker-friendly source control, readable source, collaboration | Not a build or release pipeline; supplies no artifact store or validation; fits teams standardizing source control before deployment automation |
| Power Platform Pipelines | Platform exports managed and unmanaged solutions on request, stores them in the pipelines host, and promotes the same unmodified artifact through stages | Low setup effort, preflight checks, tamper-protected promotion, host backups | One solution per deployment, no table data or external assets, managed targets, no cross-tenant deployment, limited import behavior; fits maker-led single-solution apps |
| Custom Azure DevOps or GitHub pipelines | YAML using PAC CLI, Build Tools, or GitHub Actions packs, checks, uploads, publishes, and deploys; the team implements numbering, tags, locking, provenance, and retention | Maximum flexibility; can be standardized across workloads | Every safeguard, cleanup rule, and edge case is your maintenance burden; fits organizations with mature platform engineering |
| ALM4Dataverse | Generated BUILD caller packages a commit using shared scripts and configuration, with built-in SemVer, content claims, validation, lock, and provider storage | Shared packaging, guards, validation, provenance, and cleanup | Requires adopting its configuration model and generated callers; custom behavior needs hooks or a fork; fits Git-based multi-solution delivery |

**Manual export and import** suits prototypes or recovery, but a copied zip has no inherent link to a reviewed commit, tool versions, or import settings. **Built-in Git integration** solves maker source control; closing the release gap needs a build and deployment path. **Power Platform Pipelines** provides build-once artifact promotion and preflight validation, but covers solutions plus connection references and environment variables; host retention uses bulk delete jobs, and redeploying earlier versions depends on a setting. **Custom pipelines** give complete control, but collision handling, locking, hooks, comparison, tag hygiene, and cleanup become code you own. Microsoft deprecated the ALM Accelerator for Power Platform; evaluate other tools on pinned dependencies, verifiable identity, visible retention, and an exit path.

## How ALM4Dataverse approaches this

ALM4Dataverse's BUILD workflow or pipeline turns a branch commit into a numbered package selected by exact identity in later deployment stages. It reads solutions in dependency order from `alm-config.psd1`, runs mapped build commands, packs managed and unmanaged packages, copies configured assets and data, snapshots shared deployment scripts and defaults, and writes `scriptDependencies.lock.json` and `build-version.json`. Later deployment jobs use the packaged scripts and lock, so tool changes affect the next build, not an older artifact.

The build version combines branch-based `MAJOR.MINOR` lines with the CI run number and branch suffix. Solution version reservations and content claims are documented in the [Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/); the collision guard is enabled by default and requires the build identity to fetch `origin` and create tags. Solution Checker can run globally or per solution with thresholds and overrides, and deployment validation can deploy a baseline and candidate to a configured environment. BUILD does not add branch policies or pull-request gates; configure them when a failed build must block merges.

Azure DevOps publishes the `artifacts` pipeline artifact and a source tag. GitHub publishes Actions artifacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset. GitHub cleanup protects pointer-referenced Releases, writes metadata tags before deletion, and leaves source and gate tags alone; Azure DevOps retention follows project policy. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Baking target-specific values into the build | Builds behave differently and secrets may leak | Keep connection IDs, variable values, and secrets in provider configuration; store only keys and defaults in source |
| Storing secrets, state, or accidental data in artifacts | Artifacts are widely readable and long-lived | Use CI secret stores, review hook outputs, exclude state and generated output, archive only deliberate data |
| Moving or deleting tags, or reusing a version | Destroys audit trail and version semantics | Keep release tags and claims append-only; keep the collision guard enabled |
| Rebuilding instead of promoting, or trusting old builds for rollback | Tools drift and downgrades may not reverse | Retain artifacts, pin tools, and use tested forward-fix or restore recovery |
| Letting retention lapse | The build needed for audit, baseline, or recovery disappears | Align retention and cleanup with recovery windows; retain fixed baselines |
| Sharing one validation environment without coordination | Concurrent builds interfere and results mislead | Serialize builds or use separate validation targets; reset deliberately |
| Treating checker success or a clean import as proof of behavior | Static rules and deployment mechanics do not exercise user scenarios | Add smoke tests and functional testing proportional to release risk |

## References and custom-pipeline building blocks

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
- [GitHub `upload-artifact` action](https://github.com/actions/upload-artifact) and [`download-artifact` action](https://github.com/actions/download-artifact) — artifact upload, download, and retention inputs.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and expressions.
- [GitHub-hosted runner images](https://github.com/actions/runner-images) — image contents and update cadence behind hosted-runner drift.

### Artifact storage, retention, and releases

- [Publish and download pipeline artifacts in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) — pipeline artifact storage and consumption.
- [Set retention policies for pipelines and releases](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) — retention configuration for runs and artifacts.
- [Workflow artifacts in GitHub Actions](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) — artifact retention, access, and limits.
- [About releases in GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) — Releases, tags, and durable release assets.
- [Azure Pipelines hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted) — hosted image behavior and job limits.
- [Azure Pipelines caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/caching/) and [GitHub Actions limits](https://docs.github.com/en/actions/reference/limits) — caching patterns, runtime limits, and storage constraints.

### Solution validation

- [Use Power Apps checker in the maker portal](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — rule categories, severity levels, and reading checker results.
- [Power Apps checker API overview](https://learn.microsoft.com/en-us/power-platform/alm/checker-api/overview) — programmatic checker integration for custom pipelines.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — solution import behavior for comparison and troubleshooting.
- [Managed environment overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — managed environment capabilities and prerequisites.

### Power Platform Pipelines and native Git integration

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — automatic export and host storage, same-artifact stage promotion, managed environment requirements, and limitations.
- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — maker workflow, preflight checks, and connection or variable prompts.
- [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — supported extensibility points for custom integration.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native solution source control and building managed packages from source.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse BUILD workflow, outputs, validation, collision guard, and cleanup.
- [Artifact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) — exact packaging tree produced by BUILD.
- [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and [build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing) — version derivation and build behavior.
- [Solution Check configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solution-check-pac-solution-check) — checker settings, authentication, and reports.
- [Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) — guided dependency overrides and lock behavior.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — hook points, packaging, and repeatability.

## Related reading

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
