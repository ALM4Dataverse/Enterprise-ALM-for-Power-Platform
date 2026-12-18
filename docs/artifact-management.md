---
description: "What a Power Platform release artefact contains, how solution, build and release versions differ, and how ALM4Dataverse stores, retains and evidences releases."
---

# Release artefacts, versions and evidence

An artefact is only useful if you can trust it. Build-once promotion means the package you tested in test is the exact package that reaches production: not a fresh export, not a rebuild with newer tooling, and not a zip someone found in a chat message. The same trust applies to the record around the package. A successful deployment log proves that a job ran; it doesn't prove what was deployed, whether the application works or how to recover.

This chapter explains what a release artefact is, how build, solution and release versions differ, what managed and unmanaged packages contain, how manifests and evidence support an audit, and how to store, retain and promote artefacts without losing a build you may need later. For the build steps, triggers, validation and dependency pinning that produce the artefact, see [Building releases reproducibly](build-process.md).

## What a release artefact is

A **release artefact** is the complete versioned output of one build: managed and unmanaged solution packages, configured assets and hooks, deployment configuration, a snapshot of deployment scripts, a dependency lock, and metadata linking all of it to a source commit and pipeline run.

![From reviewed commit to immutable build artefact](assets/diagrams/build-artifact-lineage.svg)

*Figure 1. A reviewed commit becomes one immutable artefact containing packages, settings templates, assets and hooks, and a dependency lock; every target receives that same artefact with its own settings.*

One reviewed commit produces one artefact, each target receives it with its own configuration, and evidence attaches to its build identity. "Immutable" is practical: deployment never repackages a published build, and changing a hook, mapping, script default or pinned module creates a new build. Target credentials and values stay outside the artefact. See the ALM4Dataverse [artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) and [what never goes in the repository](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository).

> [!IMPORTANT]
> **Any input change creates a new build.** Deployment never repackages a published artefact;
> a change to a hook, mapping, script default or pinned dependency needs a new build identity
> and fresh validation.

## Why release artefacts need explicit identity

Build outputs expire, tags and pointers can move, and logs can contain secrets or personal data. Without a deliberate artefact contract, a pipeline rebuilds per environment, a `latest` pointer is promoted instead of an exact build, artefacts expire before approvals or recovery finish, and a deployment log is mistaken for acceptance evidence.

The contract that prevents this is simple. Produce one immutable artefact per build from a reviewed commit, pin and record tool and dependency versions, and select that exact build downstream instead of rebuilding. Publish a manifest with checksums and provenance next to the artefact and treat it as part of the release. Keep release tags append-only where required, and align retention with approval, audit and recovery windows.

## Build, solution and release versions

Different versions answer different questions. Confusing them is one of the easiest ways to lose track of what is running where.

| Identifier | Example | Assigned by | Scope and use |
| --- | --- | --- | --- |
| Solution version | `1.4.0.7` | Export | One solution; Dataverse compares during import and may skip same version |
| Build version | `2.1.42-main` (ALM4Dataverse example) | Build pipeline, often from branch version line, run number and suffix | One build; recorded in the artefact manifest or `build-version.json` and a source tag |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control provider | Selects the exact artefact and records what was deployed where |

A **solution version** is the four-part version in `solutions/<name>/Other/Solution.xml`. Export increments it when content changes; one build can contain different versions. Deployment updates on a major-minor match, stages an upgrade otherwise, and skips the installed same version, so changed content needs an increment. A **solution version collision guard** prevents two packages claiming the same version: the build fingerprints each package, allows an identical rebuild and fails when content changes under a claimed version. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence); the ALM4Dataverse implementation is below.

A **build version** identifies build, branch and run. It might combine a branch `MAJOR.MINOR` line, the CI run number and a normalised branch name, or use a provider run identifier plus the commit SHA. What matters is that the manifest or build metadata records version, branch, commit, provider and run ID, and that an annotated source tag points to the exact commit. Keep a branch suffix visible after promotion unless you publish a separate stable version; don't imply a stable release just because a build was promoted.

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID, GitHub Release tag, BUILD name or workflow run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers, stage-success tags or deployment records support baseline selection and stage order, but they aren't backups or rollback guarantees; don't move, rewrite or fabricate them.

## Managed and unmanaged packages and artefact contents

| Aspect | Managed package | Unmanaged package |
| --- | --- | --- |
| Primary use | Downstream test, validation, pre-production, and production targets | Development environments and source exports |
| Effect of import | Adds or updates a managed layer; upgrade can remove components and data | Merges into the environment and can conflict with existing customisations |
| Version behaviour | Same-version import is skipped unless an upgrade or holding workflow applies | Synchronises development source but is not a clean reset or three-way merge |
| ALM4Dataverse default | Deployed by `DEPLOY` and build validation | Used by `IMPORT`; a solution can set `deployUnmanaged` |

A self-contained artefact packages everything deployment needs: packed managed and unmanaged solutions, configuration keys and templates, configured assets and data, hook scripts, a snapshot of shared deployment scripts, a dependency lock, build metadata, optional managed identity certificate metadata and any Solution Checker reports. In ALM4Dataverse those include `alm-config.psd1`, the shared deployment script snapshot under `alm/` and `build-version.json`. Hooks run from the artefact, so every file they read must be packaged under `assets` or `data`.

Keep several things out. Secrets, tokens, client secret values and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names and target URLs belong in provider environment configuration, as covered in [Environment-specific settings, values and secrets](settings-and-secrets.md). Infrastructure state files, `.terraform` directories and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data. The build's symlink and Terraform checks are guard rails, not a secret scanner, so review hook outputs and assets like code.

## Provenance, manifests and evidence

A manifest lets someone answer "what exactly is running in production, and where did it come from?" Record the source commit, pipeline run, build identity, tool versions, dependency locks, included solutions and assets, settings template version where relevant, checksums and test results. Keep the manifest alongside the artefact so it travels with the release.

Evidence has two kinds. **Deployment evidence** includes provider logs and deployment records showing what reached which environment, approvals, backup labels, reconciliation counts and solution history. **Acceptance evidence** includes smoke-test output, test results and user sign-off showing whether it works. Capture the first for every deployment and pair it with the second in proportion to release risk. Record settings identifiers and hashes rather than secret values or raw connection IDs, and redact secrets and personal data from anything retained.

Environment Analysis adds a read-only comparison report for solutions, configured data, infrastructure, SharePoint templates and other configured areas, explicitly labelling unassessed effects such as hooks. It's evidence to review, not a substitute for smoke or functional tests. See [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

Retained old packages help with baselines and investigation, but an older package isn't a guaranteed rollback. Plan recovery independently: keep a tested restore, forward-fix or recreation plan and know which artefacts and logs recovery needs. See [Recovery](recovery.md).

## Storage, retention and promotion

Artefacts contain executable scripts and hooks. Limit write access to stores and release channels, protect branches that change build definitions, and treat published artefacts like production binaries.

| Capability | Azure DevOps | GitHub Actions |
| --- | --- | --- |
| Build output | Pipeline artefact `artifacts`, optional `solution-check-report` | Actions artefact `artifacts.zip`, optional `solution-check-report.zip` |
| Durable copy | Pipeline artefact retained by project or pipeline policy | Same archive attached to a prerelease Release |
| Deployment selection | Selected `build` pipeline resource run | Exact Release tag, BUILD name or run ID; Release asset preferred, Actions artefact fallback |
| Cleanup control | Project or pipeline retention policy | `CLEANUP-RELEASES` workflow on schedule, delete events and manual runs |

Retention is operational. Azure DevOps retention policies decide how long runs and artefacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artefacts have limited default retention; Release assets live until deletion, so clean up old prerelease Releases deliberately. Automated cleanup should keep releases your active pointers reference, preserve metadata to trace deleted assets, and avoid deleting a fixed baseline you need. Cleanup that cannot preview deletions needs particular care: archive artefacts outside CI for longer compliance needs. The ALM4Dataverse cleanup behaviour is described below.

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artefact contents and changes since the target's last deployment, with the target comparison or Environment Analysis report (preview) where available.
3. Confirm target settings, connections, process owner, roles and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership and behaviour.

Promoting isn't rebuilding, and redeploying an older build isn't a guaranteed rollback: downgrades, removed components, unmanaged layers and data migrations can make reverse deployment unsafe. Retain artefacts and backups your tested recovery strategy needs; see the ALM4Dataverse [retry, redeploy and recovery guidance](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [Approvals and promotion](approvals-and-promotion.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse's generated BUILD caller packages a branch commit with shared scripts and configuration, with SemVer, content claims, validation, a dependency lock and provider storage; later stages select that package by exact identity. It records the source commit, build identity, tool and dependency versions, included solutions, data, assets and scripts. Deployment selects a specific artefact rather than rebuilding, applies target settings and records what reached each environment; metadata supports comparison between deployed baseline and proposed build.

Azure DevOps publishes the `artifacts` pipeline artefact and a source tag. GitHub publishes Actions artefacts and attaches the same archives to a prerelease Release as `artifacts.zip` and `solution-check-report.zip` when present, and DEPLOY prefers the Release asset.

Build versions combine branch-based `MAJOR.MINOR` lines with the CI run number as `PATCH` and a normalised branch suffix: `main` at base `2.1` yields `2.1.42-main`, while `feat/abc` at base `1.0` yields `1.0.43-feat-abc`. The branch suffix remains after promotion, and `build-version.json` records version, branch, commit, provider and run ID alongside an annotated source tag such as `v2.1.42-main`. Solution content claims fingerprint packages in annotated `alm4dv/solution-content/<solution>/<version>` tags: identical rebuilds pass, different content under the same version fails BUILD, and claims are append-only. See [BUILD SemVer](https://alm4dataverse.github.io/stable/config/alm-config/#build-semver), the [collision guard](https://alm4dataverse.github.io/stable/usage/building-releases/#solution-version-collision-guard) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/#build-source-identity-and-github-releases).

Promote by explicit identity, not a "latest" default. Pointers such as `deployed/<environment>` and GitHub gate tags support baseline selection and stage order but aren't backups or rollback guarantees; don't move or fabricate them. See [deployment tags](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-tags).

Retention follows the provider. Azure DevOps follows project or pipeline retention policy. On GitHub, cleanup keeps the newest configured Releases per branch (default 10) plus active `deployed/<environment>` pointer targets, writes an `alm4dataverse/metadata/<release-tag>` metadata tag before deletion, leaves source and gate tags alone, has no dry run, and can remove a fixed baseline Release not referenced by an active pointer. The packaging tree is documented under [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout), and the tags in the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/). See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [GitHub Release cleanup](https://alm4dataverse.github.io/stable/usage/building-releases/#github-release-cleanup).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route and provides packaging, version metadata, content claims, provider publishing, explicit identity promotion, environment comparison and provider retention as described above. Both providers store build outputs and deployment history, but neither defines an immutable Power Platform release package, its manifest fields, checksum process or comparison against the deployed baseline. Custom pipelines and workflows can use provider storage primitives, but must build and maintain artefact identity, manifest, evidence and retention around them. See [Tools and building blocks](tools-and-building-blocks.md) for provider tasks and actions.

### Custom Azure DevOps pipeline

Azure Pipelines provides pipeline artefacts, retention policies, environments with approvals and checks, variable groups, service connections, deployment history and Azure Artifacts feeds; Power Platform Build Tools tasks and the CLI provide solution export, pack and import. Pipeline artefacts are immutable once attached to a run. To match ALM4Dataverse you would build and maintain numbered artefacts with checksums and a manifest covering source commit, build identity, pinned tools and dependencies, included content, settings template version and test results; deployment jobs that download that artefact by ID without rebuilding; protected, unmoved release tags; longer retention through an approved archive indexed by build, commit and checksums; redacted captures of approvals, smoke-test output, backup labels and reconciliation counts; settings identifiers and hashes rather than secrets or raw connection IDs; and a drift comparison equivalent to Environment Analysis. You would also own the split between deployment and acceptance evidence, and a named owner for retention and recovery.

### Custom GitHub Actions workflow

GitHub Actions provides reusable workflows, environments with protection rules and reviewers depending on plan, secrets and variables, OpenID Connect federation, workflow artifacts, Releases, run history and deployment records, rulesets, tag protection and artifact attestations; Microsoft's Power Platform Actions and CLI provide solution export, pack and import. Workflow artifacts have configurable retention and Releases act as long-lived records. To match ALM4Dataverse you would build and maintain numbered build-once artefacts and a manifest with commit SHA, run ID, build and solution versions, tool versions and SHA-256 checksums; download logic that never rebuilds; release tag and asset write protection; deliberate retention or external archiving because workflow artefacts expire; links from deployment records, approvals, smoke-test output and backup labels to the exact artefact; redaction of secrets and raw connection IDs; attestations or an equivalent signature process where policy requires provenance beyond the workflow run; and a read-only comparison report for the deployed baseline. You would also own plan-aware approval gates and a named owner for evidence retention and recovery.

## References and implementation resources

### PAC CLI and packaging

- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed versus unmanaged solutions, layering, and downstream deployment.

### Build tools, tasks and GitHub Actions

- [GitHub `upload-artifact` action](https://github.com/actions/upload-artifact) and [`download-artifact` action](https://github.com/actions/download-artifact) — artefact upload, download, and retention inputs.

### Artefact storage, retention and releases

- [Publish and download pipeline artifacts in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) and [set retention policies for pipelines and releases](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) — pipeline artefact storage, consumption and retention.
- [Workflow artifacts in GitHub Actions](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) — artefact retention, access, and limits.
- [About releases in GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) — Releases, tags, and durable release assets.
- [SLSA supply-chain levels](https://slsa.dev/spec/v1.0/levels) — provenance and build integrity concepts.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) and [business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — recovery evidence and planning.

### ALM4Dataverse build documentation

- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — BUILD workflow, outputs, validation, collision guard, and cleanup.
- [Artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) — exact packaging tree produced by BUILD.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — source tags, content claims, pointers, gates, and cleanup metadata.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) — deployment sequence, environment analysis, promotion, recovery and hook packaging.

## Related reading

- [Building releases reproducibly](build-process.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Environment-specific settings, values and secrets](settings-and-secrets.md)
- [Data assets and hooks](data-assets-hooks.md)
- [Solutions and packages](artifacts/solutions-and-packages.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Recovery](recovery.md)
- [Release supply chain security](release-supply-chain.md)
- [Operations](operations.md)
- [Tools and building blocks](tools-and-building-blocks.md)
