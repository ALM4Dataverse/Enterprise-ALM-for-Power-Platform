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

Any change to an input, including hooks, mappings, script defaults or a pinned version, creates a new build identity and fresh validation. A hotfix follows the same rule on a compressed path: branch from released source, build one package, check and approve quickly, then promote it. The [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's primary enterprise route and records build identity for exact promotion. [Builds and artefacts](../build-and-artifacts.md) and [deployment settings](../deployment-settings.md) go deeper.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. BUILD records its identity in `build-version.json` and a source tag; DEPLOY promotes that build without repacking. On Azure DevOps DEPLOY uses the selected BUILD pipeline artefact; on GitHub it accepts an exact Release tag, BUILD name or run ID and prefers the Release asset. Target connections, environment values and process owners are applied during deployment, not compiled into the package. A blank selector chooses the latest successful build, so name the build explicitly; tags and pointers record identity and order, not package copies or backups. See [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Azure Pipelines separates build and deployment stages, stores build output as pipeline artefacts, and supports approvals and environment checks; Microsoft Power Platform Build Tools packs solutions and imports them using target settings. To match ALM4Dataverse, you would have to build and maintain generated pipelines that keep packing only in the build stage, give every package a unique build ID and commit, record checksums and tool versions in a manifest, bind approvals to that build identity, stop deployment jobs from repacking or exporting source, and retain earlier artefacts for comparison and recovery. The provider tasks run individual steps; the build identity, promotion contract and precedence of explicit build selection over latest are yours to design and keep consistent.

### Custom GitHub Actions workflow

GitHub Actions can build on a commit, upload artefacts or attach a package to a Release, and select a prior run or Release asset; GitHub Actions for Microsoft Power Platform supplies solution packing and import actions. Artefacts expire and workflows often default to the latest run, so to match ALM4Dataverse you would have to build and maintain build identity metadata, durable prerelease Release retention, checksum and tool-version manifests, deployment workflows that select an exact Release tag, build name or run ID rather than the latest, and approvals tied to the run that uses that artefact. You would also maintain the hotfix path so a new commit creates a new build passed through the same stages and retain the previous build for comparison.

## References and implementation resources

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — source control, solutions, automation and promotion context.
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
