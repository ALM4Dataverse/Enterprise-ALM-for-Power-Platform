---
description: "What a Power Platform release artefact contains, how build, solution and release versions differ, and how to store, retain and promote artefacts safely."
---

# Packaging, storing, and promoting Power Platform release artefacts

An artefact is only useful if you can trust it. The whole point of build-once promotion is that the package you tested in test is the exact package that reaches production: not a fresh export, not a rebuild with newer tooling, and not a zip someone found in a chat message. Once you've pinned down what a release artefact contains and how its versions work, storage, retention and promotion become much easier to reason about.

This page explains what a release artefact is, how build, solution and release versions differ, what managed and unmanaged packages and artefact contents include, and how to store, retain and promote artefacts without losing a build you may need later. For the build steps, triggers, validation and dependency pinning that produce the artefact, see [Building and validating a Power Platform release](build-process.md). For the approach comparison and overview, see [Power Platform builds, packages, and release artefacts](build-and-artifacts.md).

## What a release artefact is

A **release artefact** is the complete versioned output of one build: managed and unmanaged solution packages, configured assets and hooks, deployment configuration, a snapshot of deployment scripts, a dependency lock, and metadata linking all of it to a source commit and pipeline run.

![From reviewed commit to immutable build artefact](assets/diagrams/build-artifact-lineage.svg)

*Figure 1. A reviewed commit becomes one immutable artefact containing packages, settings templates, assets and hooks, and a dependency lock; every target receives that same artefact with its own settings.*

The diagram shows one reviewed commit producing one artefact, each target receiving it with its own configuration, and evidence attaching to its build identity. "Immutable" is practical: deployment never repackages a published build, and changing a hook, mapping, script default or pinned module creates a new build. Target credentials and values stay outside the artefact. See the [artifact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) and [what never goes in the repository](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository).

> [!IMPORTANT]
> **Any input change creates a new build.** Deployment never repackages a published artefact;
> a change to a hook, mapping, script default or pinned dependency needs a new build identity
> and fresh validation.

## Build, solution, and release versions

| Identifier | Example | Assigned by | Scope and use |
| --- | --- | --- | --- |
| Solution version | `1.4.0.7` | Export | One solution; Dataverse compares during import and may skip same version |
| Build version | `2.1.42-main` | Branch version line, run number, branch name | One build; recorded in `build-version.json` and source tag, always with a branch suffix |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control provider | Selects the exact artefact and records what was deployed where |

A **solution version** is the four-part version in `solutions/<name>/Other/Solution.xml`. Export increments it when solution content changes; one build can contain different versions. Deployment updates on a major-minor match, stages an upgrade otherwise, and skips the installed same version, so changed content needs a version increment. The **solution version collision guard** fingerprints each package in an annotated `alm4dv/solution-content/<solution>/<version>` tag: identical rebuilds pass, while different content under a claimed version fails BUILD. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence) and [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard).

A **build version** identifies build, branch and run. ALM4Dataverse derives it from a `MAJOR.MINOR` line, the CI run number as `PATCH`, and a normalised branch name as the prerelease identifier: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion; there's no stable promotion workflow. `build-version.json` records version, branch, commit, provider and run ID; an annotated source tag such as `v2.1.42-main` points to the commit. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID or a GitHub Release tag, BUILD name, or run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers such as `deployed/<environment>` and GitHub gate tags support baseline selection and stage order, but they aren't backups or rollback guarantees; don't move or fabricate them. See [deployment tags](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-tags).

## Managed and unmanaged packages and artefact contents

| Aspect | Managed package | Unmanaged package |
| --- | --- | --- |
| Primary use | Downstream test, validation, pre-production, and production targets | Development environments and source exports |
| Effect of import | Adds or updates a managed layer; upgrade can remove components and data | Merges into the environment and can conflict with existing customisations |
| Version behaviour | Same-version import is skipped unless an upgrade or holding workflow applies | Synchronises development source but is not a clean reset or three-way merge |
| ALM4Dataverse default | Deployed by `DEPLOY` and build validation | Used by `IMPORT`; a solution can set `deployUnmanaged` |

A self-contained artefact includes packed managed and unmanaged solutions, `alm-config.psd1` with settings keys and templates, configured assets and data, hook scripts, the shared deployment script snapshot under `alm/`, a dependency lock, `build-version.json`, optional managed identity certificate metadata, and any Solution Checker reports. Hooks run from the artefact, so every file they read must be packaged under `assets` or `data`.

Keep several things out. Secrets, tokens, client secret values and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names and target URLs belong in provider environment configuration, as covered in [Deployment settings, connections, and identities](deployment-settings.md). Infrastructure state files, `.terraform` directories and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data captured by accident. The build's symlink and Terraform checks are guard rails, not a general secret scanner, so review hook outputs and assets like code.

## Artefact storage, retention, and promotion

Artefacts contain executable scripts and hooks. Limit write access to stores and release channels, protect branches that change build definitions, and treat published artefacts like production binaries.

| Capability | Azure DevOps | GitHub Actions |
| --- | --- | --- |
| Build output | Pipeline artefact `artifacts`, optional `solution-check-report` | Actions artefact `artifacts.zip`, optional `solution-check-report.zip` |
| Durable copy | Pipeline artefact retained by project or pipeline policy | Same archive attached to a prerelease Release |
| Deployment selection | Selected `build` pipeline resource run | Exact Release tag, BUILD name, or run ID; Release asset preferred, Actions artefact fallback |
| Cleanup control | Project or pipeline retention policy | `CLEANUP-RELEASES` workflow on schedule, delete events, and manual runs |

Retention is operational. Azure DevOps retention policies decide how long runs and artefacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artefacts have limited default retention; Release assets live until deletion. Cleanup keeps the newest configured Releases per branch (default 10) plus Releases referenced by active `deployed/<environment>` pointers, and before deleting writes an `alm4dataverse/metadata/<release-tag>` tag that preserves identity but not asset files. Cleanup has no dry run and can remove a fixed baseline Release not referenced by an active pointer. Archive artefacts outside CI for longer compliance needs. See [GitHub Release cleanup](https://alm4dataverse.github.io/stable/usage/building-releases/#github-release-cleanup).

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artefact contents and changes since the target's last deployment, with the comparison report (preview) where available.
3. Confirm target settings, connections, process owner, roles and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership and behaviour.

Promoting isn't rebuilding, and redeploying an older build isn't a guaranteed rollback: downgrades, removed components, unmanaged layers and data migrations can make reverse deployment unsafe. Retain artefacts and backups your tested recovery strategy needs; see [Retry, redeploy, and recovery](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery).

## How common approaches handle artefact storage and promotion

| Approach | Artefact model and store | Strengths | Limitations and fit boundaries |
| --- | --- | --- | --- |
| Manual export and import | Export zips live wherever the team stores them; imports go through the portal or PAC CLI | Immediate, no pipeline setup, simple mental model | Weak lineage, manual settings, no automated validation; fits prototypes, learning and recovery, not promotion |
| Built-in Dataverse Git integration | Makers commit unmanaged source to a bound Git repo; managed packages built separately, such as with `pac solution pack` or Power Platform Pipelines | Maker-friendly source control, readable source, collaboration | Not a build or release pipeline; no artefact store or validation; fits teams standardising source control before automation |
| Power Platform Pipelines | Platform exports managed and unmanaged solutions on request, stores them in the pipelines host, promotes the same unmodified artefact through stages | Low setup, preflight checks, tamper-protected promotion, host backups | One solution per deployment, no table data or external assets, managed targets, no cross-tenant deployment, limited import behaviour; host retention uses bulk delete jobs and redeploying earlier versions depends on a setting; fits maker-led single-solution apps |
| Custom Azure DevOps or GitHub pipelines | YAML using PAC CLI, Build Tools or GitHub Actions packs, checks, uploads, publishes and deploys; team implements numbering, tags, locking, provenance and retention | Maximum flexibility; can standardise across workloads | Every safeguard, cleanup rule and edge case is your maintenance burden; fits organisations with mature platform engineering |
| ALM4Dataverse | Generated BUILD caller packages a commit using shared scripts and configuration with built-in SemVer, content claims, validation, lock and provider storage | Shared packaging, guards, validation, provenance and cleanup | Needs its configuration model and generated callers; custom behaviour needs hooks or a fork; fits Git-based multi-solution delivery |

A copied zip from manual export has no inherent link to a reviewed commit, tool versions or import settings, so it works for prototypes and recovery but not controlled promotion. Built-in Git integration solves source control and nothing else in the release path. Power Platform Pipelines gives build-once artefact promotion with preflight validation and tamper-protected stages on managed environments, but covers solutions plus connection references and environment variables, keeps one solution per deployment, and leaves data, external assets and cross-tenant deployment out of scope. Custom pipelines let you design any store, retention rule and promotion gate you like, as long as you accept the maintenance. Whatever you choose, make retention deliberate and keep an exit path; Microsoft deprecated the ALM Accelerator for Power Platform, so check pinned dependencies, verifiable identity, visible retention and exit path before standardising.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse's generated BUILD caller packages a branch commit with shared scripts and configuration, with built-in SemVer, content claims, validation, a dependency lock and provider storage; later stages select that package by exact identity. Azure DevOps publishes the `artifacts` pipeline artefact and a source tag. GitHub publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset.

Retention follows the provider. Azure DevOps follows project or pipeline retention policy. On GitHub, cleanup keeps the newest configured Releases per branch (default 10) plus active `deployed/<environment>` pointer targets, writes an `alm4dataverse/metadata/<release-tag>` metadata tag before deletion, leaves source and gate tags alone, has no dry run, and can remove a fixed baseline Release not referenced by an active pointer. The exact packaging tree is documented under [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout), and the tags in the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/). See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

</aside>

## References and custom-pipeline building blocks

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

### Power Platform Pipelines and native Git integration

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
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
