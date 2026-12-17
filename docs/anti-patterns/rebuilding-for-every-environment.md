---
description: "Why rebuilding the package separately for each environment breaks the evidence chain, and how building once and promoting one artefact fixes it."
---

# Rebuilding for every environment

You build the package for test on Monday. It passes UAT. On Thursday the release runs again for production, packing the same source afresh. Same code, same result, right? Probably. But "probably" is doing a lot of work there, and what you tested isn't strictly what you shipped.

A rebuild feels harmless because the source is meant to be the same. In practice it's a fresh roll of the dice on everything around it: the commit, tools, dependencies and whatever was in the development environment when the export ran.

## Why teams fall into it

Mostly because pipelines grow that way. You add a stage for test, then UAT, then production, and each stage does what a deployment needs: export or pack, then import. It works, so nobody questions it.

Other pressures point the same way:

- Exporting from development per target is simple when the latest work lives there.
- Environment-specific configuration feels like a reason to build differently, so each branch builds its own package.
- Hotfixes are made on environment branches and rebuilt only for that environment.
- Tool versions stay on "latest", so nobody notices two builds resolved different inputs.

## What it costs

The headline cost is that your test evidence stops applying. The package that reaches production was built from a different commit, runner image, CLI version or dependency feed from Monday's. It might contain generated assets or hooks that differ from what was tested. The approval was for one build identity; a different package turned up.

That's hard to see because a Dataverse solution version doesn't identify a build. Two packages packed from different commits can carry the same four-part solution version, and whoever approved "1.4.0.7" can't know which one is arriving. When a defect appears in production but not test, you can't tell whether it's code, environment or build.

Recovery gets murkier too. If you can't rebuild the tested package, promoting an earlier release means building something new and hoping. Meanwhile storage fills with packages claiming to be the same release.

## How to spot it

- Pack or export steps sit inside every deployment stage rather than in one build step.
- Each environment has its own build run, and nobody can point to a shared build identity.
- Production deployments are triggered straight from development or a branch that was never tested.
- Target-specific values are baked into packages or committed per environment.
- The last tested package wasn't retained, so someone says "we'll rebuild it for prod".

## How to fix it

Build once from a reviewed commit into a numbered, immutable package. Promote that exact build to each environment, supplying target values at deployment from the environment overlay and secret store instead of baking them in. Pin tools and dependencies, record what the build resolved, and retain packages longer than your approval and recovery window.

Any change to an input, including hooks, mappings, script defaults or a pinned version, creates a new build identity and fresh validation. A hotfix follows the same rule on a compressed path: branch from released source, build one package, check and approve quickly, then promote it. [Builds and artefacts](../build-and-artifacts.md) and [deployment settings](../deployment-settings.md) go deeper.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. BUILD records its identity in `build-version.json` and a source tag; DEPLOY promotes that build without repacking. On Azure DevOps DEPLOY uses the selected BUILD pipeline artefact; on GitHub it accepts an exact Release tag, BUILD name or run ID and prefers the Release asset. Target connections, environment values and process owners are applied during deployment, not compiled into the package. A blank selector chooses the latest successful build, so name the build explicitly; tags and pointers record identity and order, not package copies or backups. See [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Keep `PowerPlatformPackSolution@2` and `PublishPipelineArtifact` only in the build pipeline; deployment jobs use `DownloadPipelineArtifact` and `PowerPlatformImportSolution@2` with target-specific settings, and must never pack or export source. Put a unique build ID and commit in the artefact name, record checksums in a manifest, and bind approvals to that build. For a hotfix, create a new commit and build, pass it through the same stages and retain the previous artefact for comparison.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Build in a workflow triggered by the commit, upload the package with `actions/upload-artifact` or attach it to a GitHub Release, and make every deployment job download that exact artefact before importing with `import-solution@v1`. Don't run `pack-solution@v1` in deployment jobs or rebuild from a different branch for each environment. Name artefacts with the commit SHA or run ID, record checksums and tool versions, and ensure approvals reference a run that uses that artefact. Use `workflow_run` or environment deployment records when a separate deployment workflow must select a prior build by ID rather than latest.

## References and implementation resources

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — source control, solutions, automation and promotion context.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — context only: how in-product Pipelines stores an exported artefact and promotes it through stages.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider build and deployment building blocks.
- [Azure Pipelines artefacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) — publishing and consuming build output.
- [GitHub Actions artefacts REST API](https://docs.github.com/en/rest/actions/artifacts) — querying retained packages.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and rollback planning.
- [Build releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build identity and deployment sequence.
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/) — artefact, comparison and environment analysis options.

## Related reading

- [Desktop zip releases](desktop-zip-releases.md)
- [Target values and secrets in Git](target-values-and-secrets-in-git.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform builds, packages, and release artefacts](../build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](../deployment-settings.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
