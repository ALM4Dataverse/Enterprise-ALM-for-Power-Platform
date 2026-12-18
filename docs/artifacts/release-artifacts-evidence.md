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

## Implementation with ALM4Dataverse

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

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native artefact, manifest and
evidence capability and on what you would have to extend or build to match ALM4Dataverse's
release contract. Both providers store build outputs and deployment history, but neither
defines an immutable Power Platform release package, its manifest fields, its checksum
process or a comparison against the deployed baseline. See
[Tools and building blocks](../tools-and-building-blocks.md) for the provider tasks,
actions and community tools involved.

### Custom Azure DevOps pipeline

Azure Pipelines provides pipeline artefacts, retention policies, YAML pipelines and
templates, environments with approvals and checks, variable groups, service connections,
deployment history, Azure Artifacts feeds and build tags, while Power Platform Build Tools
tasks and the Power Platform CLI provide solution export, pack and import operations. Those primitives can store an
output and link a deployment run to it, but they don't enforce a build-once promotion model
or know which solutions, data, assets and scripts belong to a Power Platform release.
Matching ALM4Dataverse would mean building and maintaining numbered immutable build
artefacts with checksums and a manifest covering source commit, build identity, pinned tool
and dependency versions, included content, settings template version and test results;
preventing deployment jobs from rebuilding or overwriting artefacts; aligning artefact, log
and evidence retention with approval, audit and recovery windows; protecting release tags
from being moved; capturing approvals, smoke-test output, backup labels and reconciliation
counts as redacted evidence; recording settings identifiers and hashes rather than secrets
or raw connection IDs; and producing a drift comparison equivalent to Environment Analysis.
You would also own the separation between deployment evidence and functional acceptance
evidence, and a named owner for retention and recovery planning.

### Custom GitHub Actions workflow

GitHub Actions provides workflows and reusable workflows, environments with protection
rules and reviewers depending on plan, secrets and variables, OpenID Connect federation,
workflow artifacts, GitHub Releases, run history and deployment records, rulesets, tag
protection and artifact attestations, while Microsoft's Power Platform Actions and the Power
Platform CLI provide solution export, pack and import operations. Those controls can store
build outputs and provenance signals, but they don't supply an immutable numbered Power
Platform release package, its manifest or an environment comparison report. Matching
ALM4Dataverse would mean building and maintaining the same numbered build-once artefacts and
manifest with commit, run, build, solution, tool, checksum and test metadata; retaining
short-lived workflow artifacts separately from long-lived releases with an explicit
retention period; linking environment deployment records, approvals, smoke-test output and
backup labels to the exact artefact deployed; restricting who can edit releases and keeping
release tags append-only; redacting secrets and raw connection IDs so only settings
identifiers are stored; adding attestations or an equivalent checksum or signature process
where supply-chain policy requires provenance beyond the workflow run; and building a
read-only comparison report for the deployed baseline. You would also own plan-aware
approval gates and a named owner for evidence retention and recovery.

## References and implementation resources

- [Azure Pipelines artefacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts), [Azure Pipelines retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention) and [release approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) - provider artefact and retention controls.
- [Store and share data with workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data) and [GitHub Actions workflow artifacts REST API](https://docs.github.com/en/rest/actions/artifacts) - storing and retrieving build outputs.
- [GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) and [Azure Artifacts feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/overview) - release storage options.
- [SLSA supply-chain levels](https://slsa.dev/spec/v1.0/levels) - provenance and build integrity concepts.
- [Deployment records and monitoring](https://learn.microsoft.com/en-us/power-platform/admin/monitoring/monitoring-overview) - platform operations evidence.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) and [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) - recovery evidence and planning.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Builds, packages, and release artefacts](../build-and-artifacts.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Testing and validation](../testing-validation.md)
- [Approvals, promotion and recovery](../approvals-recovery.md)
- [Security, governance and operations](../security-governance.md)
