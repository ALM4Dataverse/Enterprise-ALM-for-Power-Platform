---
description: "What a Power Platform release artefact contains, how its versions differ, and how to store, retain and promote artefacts across the three enterprise routes."
---

# Packaging, storing, and promoting Power Platform release artefacts

An artefact is only useful if you can trust it. The whole point of build-once promotion is that the package you tested in test is the exact package that reaches production: not a fresh export, not a rebuild with newer tooling, and not a zip someone found in a chat message. Once you've pinned down what a release artefact contains and how its versions work, storage, retention and promotion become much easier to reason about.

This page explains what a release artefact is, how build, solution and release versions differ, what managed and unmanaged packages and artefact contents include, and how to store, retain and promote artefacts without losing a build you may need later. For the build steps, triggers, validation and dependency pinning that produce the artefact, see [Building and validating a Power Platform release](build-process.md). For the hub overview, see [Power Platform builds, packages, and release artefacts](build-and-artifacts.md); the implementation tabs below compare Azure DevOps, GitHub Actions and ALM4Dataverse storage and promotion.

## What a release artefact is

A **release artefact** is the complete versioned output of one build: managed and unmanaged solution packages, configured assets and hooks, deployment configuration, a snapshot of deployment scripts, a dependency lock, and metadata linking all of it to a source commit and pipeline run.

![From reviewed commit to immutable build artefact](assets/diagrams/build-artifact-lineage.svg)

*Figure 1. A reviewed commit becomes one immutable artefact containing packages, settings templates, assets and hooks, and a dependency lock; every target receives that same artefact with its own settings.*

The diagram shows one reviewed commit producing one artefact, each target receiving it with its own configuration, and evidence attaching to its build identity. "Immutable" is practical: deployment never repackages a published build, and changing a hook, mapping, script default or pinned module creates a new build. Target credentials and values stay outside the artefact. See the ALM4Dataverse [artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) and [what never goes in the repository](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository).

> [!IMPORTANT]
> **Any input change creates a new build.** Deployment never repackages a published artefact;
> a change to a hook, mapping, script default or pinned dependency needs a new build identity
> and fresh validation.

## Build, solution, and release versions

| Identifier | Example | Assigned by | Scope and use |
| --- | --- | --- | --- |
| Solution version | `1.4.0.7` | Export | One solution; Dataverse compares during import and may skip same version |
| Build version | `2.1.42-main` (ALM4Dataverse example) | Build pipeline, often from branch version line, run number and suffix | One build; recorded in the artefact manifest or `build-version.json` and a source tag |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control provider | Selects the exact artefact and records what was deployed where |

A **solution version** is the four-part version in `solutions/<name>/Other/Solution.xml`. Export increments it when solution content changes; one build can contain different versions. Deployment updates on a major-minor match, stages an upgrade otherwise, and skips the installed same version, so changed content needs a version increment. A **solution version collision guard** prevents two different packages claiming the same solution version: the build fingerprints each package, allows an identical rebuild and fails when content changes under a version that has already been claimed. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence); the ALM4Dataverse implementation is described in the tab below.

A **build version** identifies build, branch and run. The exact format belongs to your pipeline: it might combine a branch `MAJOR.MINOR` version line, the CI run number and a normalised branch name, or use a provider run identifier plus the commit SHA. What matters is that the artefact manifest or build metadata records the version, branch, commit, provider and run ID, and that an annotated source tag points to the exact commit. Keep a branch suffix visible after promotion unless you deliberately publish a separate stable version; don't imply a stable release version just because a build was promoted.

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID, a GitHub Release tag, a BUILD name or a workflow run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers, stage-success tags or deployment records can support baseline selection and stage order, but they aren't backups or rollback guarantees; don't move, rewrite or fabricate them.

## Managed and unmanaged packages and artefact contents

| Aspect | Managed package | Unmanaged package |
| --- | --- | --- |
| Primary use | Downstream test, validation, pre-production, and production targets | Development environments and source exports |
| Effect of import | Adds or updates a managed layer; upgrade can remove components and data | Merges into the environment and can conflict with existing customisations |
| Version behaviour | Same-version import is skipped unless an upgrade or holding workflow applies | Synchronises development source but is not a clean reset or three-way merge |
| ALM4Dataverse default | Deployed by `DEPLOY` and build validation | Used by `IMPORT`; a solution can set `deployUnmanaged` |

A self-contained artefact packages everything deployment needs: packed managed and unmanaged solutions, configuration keys and templates, configured assets and data, hook scripts, a snapshot of shared deployment scripts, a dependency lock, build metadata, optional managed identity certificate metadata and any Solution Checker reports. In ALM4Dataverse those include `alm-config.psd1`, the shared deployment script snapshot under `alm/` and `build-version.json`. Hooks run from the artefact, so every file they read must be packaged under `assets` or `data`.

Keep several things out. Secrets, tokens, client secret values and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names and target URLs belong in provider environment configuration, as covered in [Deployment settings, connections, and identities](deployment-settings.md). Infrastructure state files, `.terraform` directories and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data captured by accident. The build's symlink and Terraform checks are guard rails, not a general secret scanner, so review hook outputs and assets like code.

## Artefact storage, retention, and promotion

Artefacts contain executable scripts and hooks. Limit write access to stores and release channels, protect branches that change build definitions, and treat published artefacts like production binaries.

| Capability | Azure DevOps | GitHub Actions |
| --- | --- | --- |
| Build output | Pipeline artefact `artifacts`, optional `solution-check-report` | Actions artefact `artifacts.zip`, optional `solution-check-report.zip` |
| Durable copy | Pipeline artefact retained by project or pipeline policy | Same archive attached to a prerelease Release |
| Deployment selection | Selected `build` pipeline resource run | Exact Release tag, BUILD name, or run ID; Release asset preferred, Actions artefact fallback |
| Cleanup control | Project or pipeline retention policy | `CLEANUP-RELEASES` workflow on schedule, delete events, and manual runs |

Retention is operational. Azure DevOps retention policies decide how long runs and artefacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artefacts have limited default retention; Release assets live until deletion, so clean up old prerelease Releases deliberately. Any automated cleanup should keep the releases your active deployment pointers reference, preserve enough metadata to trace deleted assets, and avoid deleting a fixed baseline you still need. Cleanup that cannot preview its deletions needs particular care: archive artefacts outside CI for longer compliance needs. The ALM4Dataverse cleanup behaviour is described in the tab below.

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artefact contents and changes since the target's last deployment, with the target comparison or Environment Analysis report (preview) where available.
3. Confirm target settings, connections, process owner, roles and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership and behaviour.

Promoting isn't rebuilding, and redeploying an older build isn't a guaranteed rollback: downgrades, removed components, unmanaged layers and data migrations can make reverse deployment unsafe. Retain artefacts and backups your tested recovery strategy needs; see [Recovery](recovery.md) and the ALM4Dataverse [retry, redeploy and recovery guidance](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse's generated BUILD caller packages a branch commit with shared scripts and configuration, with built-in SemVer, content claims, validation, a dependency lock and provider storage; later stages select that package by exact identity. Azure DevOps publishes the `artifacts` pipeline artefact and a source tag. GitHub publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset.

    Build versions combine branch-based `MAJOR.MINOR` lines with the CI run number as `PATCH` and a normalised branch suffix: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion, and `build-version.json` records version, branch, commit, provider and run ID alongside an annotated source tag such as `v2.1.42-main`. Solution content claims fingerprint packages in annotated `alm4dv/solution-content/<solution>/<version>` tags: identical rebuilds pass, different content under the same version fails BUILD, and claims are append-only. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver), the [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

    Promote by explicit identity, not a "latest" default. Pointers such as `deployed/<environment>` and GitHub gate tags support baseline selection and stage order but aren't backups or rollback guarantees; don't move or fabricate them. See [deployment tags](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-tags).

    Retention follows the provider. Azure DevOps follows project or pipeline retention policy. On GitHub, cleanup keeps the newest configured Releases per branch (default 10) plus active `deployed/<environment>` pointer targets, writes an `alm4dataverse/metadata/<release-tag>` metadata tag before deletion, leaves source and gate tags alone, has no dry run, and can remove a fixed baseline Release not referenced by an active pointer. The exact packaging tree is documented under [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout), and the tags in the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/). See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [GitHub Release cleanup](https://alm4dataverse.github.io/stable/usage/building-releases/#github-release-cleanup).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Publish the package and manifest with `PublishPipelineArtifact@1` and consume them in deployment stages with `DownloadPipelineArtifact@2`. A pipeline artefact is immutable once attached to a run; retention is controlled by the pipeline's retention policy. Give the artefact an identity that includes build ID, commit, version and checksum manifest.

    ```yaml
    - publish: $(Build.ArtifactStagingDirectory)/artifacts
      artifact: release-$(Build.BuildId)
      displayName: Publish immutable release artefact
    ```

    Deployment jobs select a completed build by ID and download that artefact. For longer retention, store a copy in Azure Artifacts or an approved blob container with immutable policy and an index that links build ID, commit and checksums.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Upload the release folder with `actions/upload-artifact` with a short retention day count for CI, or attach it to an immutable GitHub Release for a long-lived release record. Use a build manifest with commit SHA, run ID, solution versions, tool versions and SHA-256 checksums.

    ```yaml
    - uses: actions/upload-artifact@<commit-sha>
      with:
        name: release-${{ github.sha }}
        path: artifacts/
        retention-days: 90
    ```

    In deployment jobs, download by artefact name or use `gh release download` for the chosen tag; never rebuild. Protect release tags and keep release assets write-restricted. Workflow artefacts expire; long-lived evidence belongs in Releases or approved external storage.

## References and implementation resources

### PAC CLI and packaging

- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.

### Build tools, tasks, and GitHub Actions

- [GitHub `upload-artifact` action](https://github.com/actions/upload-artifact) and [`download-artifact` action](https://github.com/actions/download-artifact) — artefact upload, download, and retention inputs.

### Artefact storage, retention, and releases

- [Publish and download pipeline artifacts in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) — pipeline artefact storage and consumption.
- [Set retention policies for pipelines and releases](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) — retention configuration for runs and artefacts.
- [Workflow artifacts in GitHub Actions](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) — artefact retention, access, and limits.
- [About releases in GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) — Releases, tags, and durable release assets.
- [Azure Pipelines hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted) — hosted image behaviour and job limits.

### Power Platform Pipelines and native Git integration (context)

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — automatic export and host storage, same-artefact stage promotion, managed environment requirements, and limitations.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native solution source control and building managed packages from source.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — ALM4Dataverse BUILD workflow, outputs, validation, collision guard, and cleanup.
- [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) — exact packaging tree produced by BUILD.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — hook points, packaging, and repeatability.

## Related reading

- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Building and validating a Power Platform release](build-process.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
