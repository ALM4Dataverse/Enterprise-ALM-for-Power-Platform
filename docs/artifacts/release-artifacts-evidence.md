---
description: "How to publish immutable release artefacts in ALM with manifests, build identity, provenance, retention, deployment evidence and recovery plans."
---

# Release artefacts, manifests and evidence in ALM

A successful deployment record proves that a job ran; it doesn't prove what was deployed,
whether the application works or how to recover. Reliable ALM links every release to one
immutable artefact, a manifest of its inputs and checksums, and evidence retained long
enough to explain and recover the change. If you can't answer "what exactly is running in
production, and where did it come from?", you're guessing.

## Why release artefacts need explicit identity

Build outputs expire, tags and pointers can move, and logs can contain secrets or personal
data. Without a deliberate artefact contract:

- A pipeline rebuilds separately for each environment, so the package tested in
  validation isn't the package that reaches production.
- A tag or `latest` pointer is promoted instead of an exact build identity.
- Artefacts expire before approvals, investigations or recovery finish.
- A deployment log is mistaken for functional acceptance evidence or retained indefinitely
  with sensitive content.

## Techniques that work across tools

**Build once and promote by exact identity.** Produce one immutable artefact per build from
a reviewed source commit. Pin tool and dependency versions and record them. Select the
exact build for each downstream deployment instead of rebuilding or following a mutable
pointer. Rebuilding per environment throws away the whole point of testing.

**Publish a manifest with checksums and provenance.** Record the source commit, pipeline
run, build identity, tool versions, dependency locks, included solutions and assets, and
checksums. Keep the manifest alongside the artefact and treat it as part of the release,
not as an optional log line.

**Keep tags and retention append-only where required.** Release tags shouldn't be moved to
different content. Align artefact, log and evidence retention with approval, audit and
recovery windows, and protect retained evidence like production content.

**Separate deployment evidence from acceptance evidence.** Logs and deployment records
show what reached which environment. Pair them with smoke tests, functional acceptance and
environment-analysis results to show whether the result works. Redact secrets and
unnecessary personal data from anything retained.

**Plan recovery independently.** Retained old packages help with baselines and
investigation, but an older package isn't a guaranteed rollback. Keep a tested restore,
forward-fix or recreation plan and know which artefacts and logs recovery needs.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse builds numbered immutable artefacts from reviewed source and records the
    source commit, build identity, pinned tool and dependency versions, included solutions,
    data, assets and scripts. Deployment selects a specific artefact rather than rebuilding in
    the target environment, applies target settings and records what reached each environment.
    Artefact and manifest metadata support comparison between the deployed baseline and the
    proposed build.

    Environment Analysis adds a read-only comparison report for solutions, configured data,
    infrastructure, SharePoint templates and other configured areas, explicitly labelling
    unassessed effects such as hooks. It's evidence to review, not a substitute for smoke or
    functional tests. See [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/),
    [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/),
    [Review the environment analysis report](https://alm4dataverse.github.io/stable/usage/deploying/#review-the-environment-analysis-report) and
    [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Publish each release artefact with `PublishPipelineArtifact` and retain it long enough to cover approval, audit and recovery. Create a build manifest containing commit SHA, build ID, solution versions, tool versions, checksums, settings template version and test results. Use tags or build metadata for source traceability, and link the deployment run to the artefact it downloaded.

    Capture approvals, environment deployment history, smoke-test output, backup labels and reconciliation counts as pipeline artefacts or work item attachments. Don't retain secrets or raw connection IDs; record settings identifiers and hashes instead. Protect artefacts from being overwritten and make retention a named owner's responsibility.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Upload artefacts with `actions/upload-artifact` for short-lived runs and attach long-lived releases to GitHub Releases. Include a manifest with commit SHA, run ID, solution and tool versions, checksums and test results. Use workflow summaries and environment deployment records for approvals, verification and backup labels.

    Protect release tags, restrict who can edit Releases and store compliance evidence with an explicit retention period. Record settings identifiers rather than secrets or raw connection IDs. Use GitHub's artifact attestations or an equivalent checksum or signature process where your supply-chain policy requires provenance beyond the workflow run.

## References and implementation resources

- [Azure Pipelines artefacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts), [Azure Pipelines retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) and [release approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) - provider artefact and retention controls.
- [Store and share data with workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data) and [GitHub Actions workflow artifacts REST API](https://docs.github.com/en/rest/actions/artifacts) - storing and retrieving build outputs.
- [GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) and [Azure Artifacts feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/overview) - release storage options.
- [SLSA supply-chain levels](https://slsa.dev/spec/v1.0/levels) - provenance and build integrity concepts.
- [Deployment records and monitoring](https://learn.microsoft.com/en-us/power-platform/admin/monitoring/monitoring-overview) - platform operations evidence.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) and [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) - recovery evidence and planning.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Builds, packages, and release artefacts](../build-and-artifacts.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Testing and validation](../testing-validation.md)
- [Approvals, promotion and recovery](../approvals-recovery.md)
- [Security, governance and operations](../security-governance.md)
