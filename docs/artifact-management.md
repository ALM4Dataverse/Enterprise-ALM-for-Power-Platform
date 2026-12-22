---
description: "What a Power Platform release artefact contains, how solution, build and release versions differ, and how ALM4Dataverse stores, retains and evidences releases."
---

# Release artefacts, versions and evidence

An artefact is only useful if you can trust it. Build-once promotion means the package you tested in test is the exact package that reaches production: not a fresh export, not a rebuild with newer tooling, and not a zip someone found in a chat message.

The same trust applies to the record around the package. A successful deployment log proves that a job ran; it doesn't prove what was deployed, whether the application works or how to recover.

Knowing what a release artefact contains — managed and unmanaged packages, build, solution and release versions, manifests and evidence — is what makes an audit trail possible. It also shapes how you store, retain and promote artefacts without losing a build you may need later. For the build steps, triggers, validation and dependency pinning that produce the artefact, see [Building releases reproducibly](build-process.md).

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
| Solution version | `1.4.0.7` | Export | One solution; deployment policy compares it with the installed version |
| Build version | `2.1.42-main` (ALM4Dataverse example) | Build pipeline, often from branch version line, run number and suffix | One build; recorded in the artefact manifest or `build-version.json` and a source tag |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control platform | Selects the exact artefact and records what was deployed where |

A **solution version** identifies one solution. In a classic XML layout you'll find it in `solutions/<name>/Other/Solution.xml`. A build can contain several solutions at different versions. Increment the version for changed content and [choose the import operation deliberately](artifacts/solutions-and-packages.md#install-update-or-upgrade).

A **solution version collision guard** prevents two packages claiming the same version: the build fingerprints each package, allows an identical rebuild and fails when content changes under a claimed version. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence); the ALM4Dataverse implementation is below.

A **build version** identifies build, branch and run. It might combine a branch `MAJOR.MINOR` line, the CI run number and a normalised branch name, or use a platform run identifier plus the commit SHA.

What matters is that the manifest or build metadata records version, branch, commit, platform and run ID, and that an annotated source tag points to the exact commit. Keep a branch suffix visible after promotion unless you publish a separate stable version; don't imply a stable release just because a build was promoted.

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID, GitHub Release tag, BUILD name or workflow run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers, stage-success tags or deployment records support baseline selection and stage order, but they aren't backups or rollback guarantees; don't move, rewrite or fabricate them.

## Managed and unmanaged packages and artefact contents

| Aspect | Managed package | Unmanaged package |
| --- | --- | --- |
| Primary use | Downstream test, validation, pre-production, and production targets | Development environments and source exports |
| Effect of import | Adds or updates a managed layer; upgrade can remove components and data | Merges into the environment and can conflict with existing customisations |
| Version behaviour | Check the installed version and choose an explicit import operation | Synchronises development source but isn't a clean reset or three-way merge |
| ALM4Dataverse default | Deployed by `DEPLOY` and build validation | Used by `IMPORT`; a solution can choose unmanaged deployment |

A self-contained artefact packages everything deployment needs: packed managed and unmanaged solutions, configuration keys and templates, configured assets and data, hook scripts, a snapshot of shared deployment scripts, a dependency lock, build metadata, optional managed identity certificate metadata and any Solution Checker reports.

In ALM4Dataverse those include `alm-config.psd1`, the shared deployment script snapshot under `alm/` and `build-version.json`. Hooks run from the artefact, so every file they read must be packaged under `assets` or `data`.

Keep several things out. Secrets, tokens, client secret values and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names and target URLs belong in platform environment configuration, as covered in [Environment-specific settings, values and secrets](settings-and-secrets.md).

Infrastructure state files, `.terraform` directories and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data. The build's symlink and Terraform checks are guard rails, not a secret scanner, so review hook outputs and assets like code.

## Provenance, manifests and evidence

A manifest lets someone answer "what exactly is running in production, and where did it come from?" Record the source commit, pipeline run, build identity, tool versions, dependency locks, included solutions and assets, settings template version where relevant, checksums and test results. Keep the manifest alongside the artefact so it travels with the release.

Evidence has two kinds. **Deployment evidence** includes platform logs and deployment records showing what reached which environment, approvals, backup labels, reconciliation counts and solution history. **Acceptance evidence** includes smoke-test output, test results and user sign-off showing whether it works.

Capture the first for every deployment and pair it with the second in proportion to release risk. Record settings identifiers and hashes rather than secret values or raw connection IDs, and redact secrets and personal data from anything retained.

**PREVIEW** Environment Analysis adds a read-only comparison report for solutions, configured data, infrastructure, SharePoint templates and other configured areas, explicitly labelling unassessed effects such as hooks. It's evidence to review, not a substitute for smoke or functional tests. See [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report).

Retained old packages help with baselines and investigation, but an older package isn't a guaranteed rollback. Plan recovery independently: keep a tested restore, forward-fix or recreation plan and know which artefacts and logs recovery needs. See [Recovery](recovery.md).

### What the approver checks for build 184

| Manifest field | Example entry |
| --- | --- |
| Source | Reviewed commit `a17c4de` (abbreviated here; store the full value) |
| Build | 184, case service release pipeline |
| Contents | `ContosoService` 2.4.1.0, report definition and dependency lock |
| Integrity | SHA-256 digest of the retained package, also recorded in the protected build record |
| Validation | Upgrade from 183 and link to the accepted reconciliation report |

Compare the digest of the downloaded package with the protected record before target-specific processing. Two matching files from a location the same person can rewrite prove little. If the package has expired, stop. Retrieve a verified retained copy or qualify a new build and seek fresh approval.

## Storage, retention and promotion

Artefacts contain executable scripts and hooks. Limit write access to stores and release channels, protect branches that change build definitions, and treat published artefacts like production binaries.

| Capability | Azure DevOps | GitHub Actions |
| --- | --- | --- |
| Build output | Pipeline artefact `artifacts`, optional `solution-check-report` | Actions artefact `artifacts.zip`, optional `solution-check-report.zip` |
| Durable copy | Pipeline artefact retained by project or pipeline policy | Same archive attached to a prerelease Release |
| Deployment selection | Selected `build` pipeline resource run | Exact Release tag, BUILD name or run ID; Release asset preferred, Actions artefact fallback |
| Cleanup control | Project or pipeline retention policy | `CLEANUP-RELEASES` workflow on schedule, delete events and manual runs |

Retention is operational. Azure DevOps retention policies decide how long runs and artefacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artefacts have limited default retention; Release assets live until deletion, so clean up old prerelease Releases deliberately.

Automated cleanup should keep releases your active pointers reference, preserve metadata to trace deleted assets, and avoid deleting a fixed baseline you need. Cleanup that cannot preview deletions needs particular care: archive artefacts outside CI for longer compliance needs. The ALM4Dataverse cleanup behaviour is described below.

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artefact contents and changes since the target's last deployment, with the target comparison or Environment Analysis report (preview) where available.
3. Confirm target settings, connections, process owner, roles and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership and behaviour.

Promoting isn't rebuilding, and redeploying an older build isn't a guaranteed rollback: downgrades, removed components, unmanaged layers and data migrations can make reverse deployment unsafe. Retain artefacts and backups your tested recovery strategy needs; see the ALM4Dataverse [retry, redeploy and recovery guidance](https://alm4dataverse.github.io/stable/usage/deploying/#retry-redeploy-and-recovery) and [Approvals and promotion](approvals-and-promotion.md).

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives every release one immutable, traceable package. At BUILD each build declared in `alm-config.psd1` produces an artefact selected downstream by exact identity rather than "latest", with metadata recording commit, versions, lock and contents.

To configure this, declare each build through guided setup's build and generated workflow and pipeline configuration in `alm-config.psd1`. Retention stays with your GitHub or Azure DevOps plan, so keep deployed builds and fixed baselines explicitly; `deployed/<environment>` pointers record identity, not backups, and an older package is not a guaranteed rollback. For more information see [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and the [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/).

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps Services, match `DownloadPipelineArtifact@2` to a **Pipeline Artifact**. Don't mix it with Build Artifacts. This step assumes a protected earlier check resolved `approvedRunId` to the numeric run of a successful, eligible build in the same project. Replace the example definition ID `42` and artefact name with yours.

```yaml
- task: DownloadPipelineArtifact@2
  inputs:
    buildType: specific
    project: '$(System.TeamProjectId)'
    definition: '42'
    buildVersionToDownload: specific
    pipelineId: '$(approvedRunId)'
    artifactName: release
    targetPath: '$(Pipeline.Workspace)/release'
```

For GitHub Actions, use a reviewed commit of `actions/download-artifact`. For a different run in the same repository, grant `actions: read` and pass `github-token`, `name`, `path` and `run-id` explicitly. Check the originating workflow, branch, commit and conclusion before trusting a supplied run ID.

This GitHub step pair expects an earlier trusted check to set `APPROVED_RUN_ID` in the job environment. Replace the SHA placeholder with a reviewed commit. Check the ID before invoking the action: an empty input mustn't fall back to the current run.

```yaml
- shell: pwsh
  run: |
    if ($env:APPROVED_RUN_ID -notmatch '^[1-9][0-9]*$') {
      throw 'Missing or invalid approved run ID'
    }
- uses: actions/download-artifact@<full-commit-sha>
  with:
    name: release
    path: release
    run-id: ${{ env.APPROVED_RUN_ID }}
    github-token: ${{ github.token }}
```

On both platforms, reject missing IDs before download. Verify the downloaded package digest against the approved record before import. Test with a newer successful run available: selecting the run for build 184 must retrieve 184. If its package has expired and no verified copy remains, promotion must stop.

## References and implementation resources

- [DownloadPipelineArtifact@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-pipeline-artifact-v2?view=azure-pipelines) — pipeline definition and specific run selectors.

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

- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
