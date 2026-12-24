---
description: "Build a Power Platform release once from reviewed source, give it an identity nobody can confuse, record what's in it and keep it as long as you may need it."
---

# Builds and release artefacts

A build turns reviewed source, configuration, data, assets and pinned tools into a numbered artefact. Packing proves you can produce it. A clean install proves it can land on an empty target. Neither tells you what happens to a year's worth of records when you upgrade production.

## What every build must guarantee

The package you validated in test has to be the package you deploy to production. It isn't exported, compiled or repacked on the way. That single rule is what makes approvals meaningful and rollback discussions honest. A healthy build also carries everything a release needs: packed solutions, configuration, data, hooks, scripts, assets and pinned tooling.

If a hook reads a file that wasn't packaged, the deployment fails in a target environment, not in the build where you could still fix it cheaply. Treat the artefact contents as a trust boundary, not a by-product of the build runner. Whatever deployment executes or reads should have been deliberately placed inside the artefact from reviewed source.

## What goes in

| Input | Source | Purpose |
| --- | --- | --- |
| Source commit | Selected branch, tag, or commit SHA | Fixes reviewed source, projects, assets, and hooks |
| Application configuration | Application manifest or `alm-config.psd1` over shared defaults | Declares solutions, mappings, assets, hooks, checks and pinned tools |
| Solution source and mapped projects | `solutions/<name>/` and mapped build projects in ALM4Dataverse | Packed into managed and unmanaged archives |
| Data, assets, and tool pinning | Configured paths, hook output, shared ref, modules, NuGet, PAC CLI, Node.js, CLIs | Copied or resolved into the artefact and lock |

**Validate pull requests without release side effects.** Use read-only access for fast checks on proposed changes. Keep release publishing, tag writes and deployment dispatch on protected branches. A passing check on a pushed commit doesn't prove the proposed merge result will build.

The **build identity** is the CI platform identity running the build, not the developer's account. It needs permission to read the repository, publish artefacts or Releases, and create the tags used for build identity and version claims. Solution Checker and deployment validation each need an identity for their service or environment; a package-only build needs no Dataverse target.

## The build sequence

![Build job sequence from trigger through solution packing, optional checks or validation, artefact publishing, selection of the exact build and deployment to Dataverse](assets/diagrams/build-sequence.svg)

*Figure 1. Build sequence from a reviewed commit to the artefact store and an unchanged deployment to a target environment.*

1. **Resolve source and configuration.** Check out the commit, load the application manifest or configuration (in ALM4Dataverse, `alm-config.psd1` merged over shared defaults), and fail early on invalid version lines, missing assets or unknown solutions.
2. **Prepare pinned tooling.** Install PAC CLI, modules, NuGet packages, Node.js for code apps or sites, and configured CLIs.
3. **Run mapped commands.** Run mapped build commands, such as ALM4Dataverse's mapped build entries, to compile, bundle, sign or generate content before packing.
4. **Pack both package types.** Produce managed and unmanaged zips in dependency order using derived mappings.
5. **Run optional checks.** When enabled, static analysis fails the build on findings at or above your configured threshold.
6. **Claim and validate.** Record version or content claims after checks pass, then optionally deploy a baseline and candidate to the validation environment using normal deployment and hooks.
7. **Assemble, publish and record.** Copy the publishable tree, exclude symbolic links, Terraform state and `.terraform` directories, publish artefacts and reports, create the source tag, and attach a durable copy to a GitHub Release where your process needs one. Failed-build diagnostics never become release packages.

## Validation during the build

**Static validation** inspects packages without importing them; **deployment validation** installs them into a disposable or dedicated environment. Neither proves the application works. Functional testing is separate, as covered in [Testing](testing-validation.md).

**PAC Solution Checker** statically analyses packed solutions, reporting findings by severity without importing them or assessing runtime behaviour. Authenticate it with a non-interactive pipeline identity, configure rule sets and exclusions, set a fail threshold matched to your risk appetite, and publish the reports with the build. ALM4Dataverse runs it in BUILD when enabled; see [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/#pac-solution-checker).

**Deployment validation** asks whether the package installs or upgrades in a real environment. The validation environment is updated in place and mutated by solutions, hooks and data migrations; concurrent builds sharing it interfere. An optional **baseline** deploys a prior successful build first, selected by its recorded build identity or deployment pointer.

If baseline resolution, download or deployment fails, stop before the candidate; a baseline doesn't restore a snapshot or guarantee a downgrade. Use a target that's safe to rebuild, serialise builds sharing it, and see the [deployment validation guidance](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation).

> [!WARNING]
> **A validation environment is mutated by design.** Imports, hooks and baseline deployments
> change it. Serialise builds, use a disposable target, and don't treat a successful
> validation import as proof that users can complete their work.

For [build 184](release-story.md), check that the plug-in assembly, payment terms rows and mapping file are all inside the package. Install it on a clean target to catch missing dependencies. That target has no suppliers, so it can't show whether the old payment terms convert. Upgrade a copy of build 171 with realistic suppliers as well. Record both results against 184, including any check you didn't run.

## What comes out

A **release artefact** is the complete versioned output of one build: managed and unmanaged solution packages, configured assets and hooks, deployment configuration, a snapshot of deployment scripts, a dependency lock, and metadata linking all of it to a source commit and pipeline run.

![From reviewed commit to immutable build artefact](assets/diagrams/build-artifact-lineage.svg)

*Figure 2. A reviewed commit becomes one immutable artefact containing packages, settings templates, assets and hooks, and a dependency lock; every target receives that same artefact with its own settings.*

One reviewed commit produces one artefact, each target receives it with its own configuration, and evidence attaches to its build identity. "Immutable" is practical: deployment never repackages a published build, and changing a hook, mapping, script default or pinned module creates a new build. Target credentials and values stay outside the artefact. See the ALM4Dataverse [artefact layout](https://alm4dataverse.github.io/stable/usage/building-releases/#artifact-layout) and [what never goes in the repository](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository).

> [!IMPORTANT]
> **Any input change creates a new build.** Deployment never repackages a published artefact;
> a change to a hook, mapping, script default or pinned dependency needs a new build identity
> and fresh validation.

Keep several things out. Secrets, tokens, client secret values and private signing keys belong in the CI secret store. Target connection IDs, variable values, service-account names and target URLs belong in platform environment configuration, as covered in [Settings, connections and secrets](settings-and-secrets.md).

Infrastructure state files, `.terraform` directories and generated build output stay outside the publishable tree. Configuration data should contain only deliberate reference records, never customer or personal data. The build's symlink and Terraform checks are guard rails, not a secret scanner, so review hook outputs and assets like code.

## Build, solution and release versions

Different versions answer different questions. Confusing them is one of the easiest ways to lose track of what is running where.

| Identifier | Example | Assigned by | Scope and use |
| --- | --- | --- | --- |
| Solution version | `1.4.0.7` | Export | One solution; deployment policy compares it with the installed version |
| Build version | `2.1.42-main` (ALM4Dataverse example) | Build pipeline, often from branch version line, run number and suffix | One build; recorded in the artefact manifest or `build-version.json` and a source tag |
| Release or deployment identity | Run ID, build name, or Release tag | Source-control platform | Selects the exact artefact and records what was deployed where |

A **solution version collision guard** prevents two packages claiming the same version: the build fingerprints each package, allows an identical rebuild and fails when content changes under a claimed version. Claims are append-only and may remain after a later failure, intentionally leaving a version gap. See the [deployment sequence](https://alm4dataverse.github.io/stable/usage/deploying/#deployment-sequence).

The **release or deployment identity** is what an operator selects when promoting: an Azure DevOps run ID, GitHub Release tag, BUILD name or workflow run ID. Promote by explicit identity; a "latest successful" default can move between manual promotions. Pointers, stage-success tags or deployment records support baseline selection and stage order, but they aren't backups or rollback guarantees; don't move, rewrite or fabricate them.

## Evidence that outlives the pipeline run

Evidence has two kinds. **Deployment evidence** includes platform logs and deployment records showing what reached which environment, approvals, backup labels, reconciliation counts and solution history. **Acceptance evidence** includes smoke-test output, test results and user sign-off showing whether it works.

Capture the first for every deployment and pair it with the second in proportion to release risk. Record settings identifiers and hashes rather than secret values or raw connection IDs, and redact secrets and personal data from anything retained.

### What the approver checks for build 184

| Manifest field | Example entry |
| --- | --- |
| Source | Reviewed commit `a17c4de` (abbreviated here; store the full value) |
| Build | 184, supplier onboarding release pipeline |
| Contents | `ContosoSuppliers` 1.4.0.9, payment terms rows, mapping file and dependency lock |
| Integrity | SHA-256 digest of the retained package, also recorded in the protected build record |
| Validation | Upgrade from 171, the version in production, and a link to the accepted reconciliation report |

Compare the digest of the downloaded package with the protected record before target-specific processing. Two matching files from a location the same person can rewrite prove little. If the package has expired, stop. Retrieve a verified retained copy or qualify a new build and seek fresh approval.

## Keep it, then promote it

Retention is operational. Azure DevOps retention policies decide how long runs and artefacts remain; retain deployed builds and fixed baselines explicitly. GitHub Actions artefacts have limited default retention; Release assets live until deletion, so clean up old prerelease Releases deliberately.

To promote a build safely:

1. Confirm the build succeeded, including enabled checks and validation, and record its identity.
2. Review artefact contents and changes since the target's last deployment, with the target comparison or Environment Analysis report (preview) where available.
3. Confirm target settings, connections, process owner, roles and approvals; deploy with the explicit identity, not a "latest" default.
4. Let asynchronous operations finish before retrying, then verify installed versions, connections, variables, ownership and behaviour.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Run BUILD and choose what should block it](https://alm4dataverse.github.io/stable/usage/building-releases/#build-validation). Most configuration warnings don't fail a build until you promote them. The default GitHub workflow checks pushed commits, not the proposed merge.

A [`deployed/<environment>` tag](https://alm4dataverse.github.io/stable/config/git-tags/) tells you what was deployed. It doesn't keep the package.

## References and implementation resources

- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `pack`, `unpack`, `import`, `export`, `create-settings`, and `check` with their parameters.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — solution import behaviour for comparison and troubleshooting.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — recovery evidence and planning.

## Related reading

- [Dependencies and the supply chain](release-supply-chain.md): control what the build pulls in.
- [Testing](testing-validation.md): find out whether the package is any good.
- [Approvals and promotion](approvals-and-promotion.md): move this exact build to production.
