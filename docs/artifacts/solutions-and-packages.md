---
description: "How to package, version and promote Dataverse solutions through managed layers, dependencies, upgrade decisions, rollback limits and recovery."
---

# Solutions and packages in ALM

Here's the thing about a Dataverse solution: it's both a packaging unit and part of the
target environment's deployment state. Its components define what your application is, but
its managed or unmanaged state, version and installed layers decide what an import will
actually change. So don't treat the solution package as the whole release. ALM has to
treat it as one artefact among several, with its own version, build identity, dependency
order and verification step.

## What travels inside a solution

Solutions carry metadata and behaviour, not the business records those components operate
on. That catches people out. A solution can import perfectly and still leave you with an
app that doesn't work because the rows it relies on aren't there.

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages for downstream targets and keep unpacked source reviewable |
| Plug-ins, custom controls and code assets | Yes, as components or mapped build output | Build from pinned source, sign where required and map required files into the package |
| Configuration and reference rows, attachments and notes | Schema only | Deliver through a data process or integration |
| Environment-specific values, secrets and connection IDs | No | Supply from provider settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy as separate ordered release steps |
| Security role definitions and column security profiles | Yes | Ship inside the solution and assign principals per environment separately |

A solution version and a build identity answer different questions. The solution version
tells Dataverse how the incoming package compares with what's already installed. The build
identity records which source commit, pipeline run and pinned inputs produced the release.
Record both, and promote one immutable build instead of rebuilding inside each environment.
If validation tested one build and production got a fresh one, you've learned nothing
useful from your validation.

## Install, update, or upgrade?

The target's installed state decides how an import behaves, not what the pipeline intended.
That's why a release can behave differently in a clean environment than in one that's been
patched for months.

| Target state | Decision | Main risk or check |
| --- | --- | --- |
| Solution not installed | Install | Check dependencies, publisher, prerequisites and any data that must follow |
| Same version already installed | Skip | A retry should leave the target unchanged; bump the version when content changes |
| Different version with the same major and minor | Update | Typically additive; confirm the package does not need to remove components or reshape data |
| Different major or minor version | Upgrade | Applies a new managed layer and can remove components omitted from the package |
| Pending upgrade already staged | Resolve first | Apply or deliberately remove it before another conflicting upgrade |
| Unmanaged customisation in the target | Remediate | Managed import can overwrite or conflict with unmanaged changes |

**Prefer additive upgrades and explicit migrations.** Keep schema changes additive where
practical, run data migrations while old and new components coexist, and verify the target
after the upgrade applies. When an upgrade removes a table, column or component, test with
production-like data first and record what's intentionally removed or transformed. It's a
lot easier to reason about an upgrade that only adds things.

**Keep recovery separate from deployment.** Retained older packages help with baselines
and investigation, but an older solution package isn't a guaranteed downgrade. Use a
forward fix, a tested restore or a recreation plan for recovery; see
[Approvals, promotion and recovery](../approvals-recovery.md). Testing that restore path
before you need it is time well spent.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Baseline: [ALM4Dataverse setup baseline](../implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse keeps each configured solution in `solutions` in dependency order and
    treats the build as one immutable artefact. EXPORT copies configured solutions from the
    development environment, detects changes and updates solution versions through a reserved
    version scheme. BUILD packs both managed and unmanaged packages and records the build
    identity. DEPLOY selects the managed or unmanaged package through the solution's
    `deployUnmanaged` setting (default `$false`) and reports what was deployed, while IMPORT
    always selects unmanaged packages. A same-version package is skipped unless the version
    changes, so a retry leaves the target alone.

    Unpacked source stays reviewable by default, with mapped build output supplied during
    BUILD. Solution Checker can run from the build workflow and its report can accompany the
    artefact. See [Solutions and Solution Checker in guided setup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/),
    [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/),
    [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/),
    [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and the
    [`solutions` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).
    Environment Analysis previews installed solution versions, component differences and
    unassessed areas before deployment, so you can see what's about to change before you pull
    the trigger.

=== "Custom Azure DevOps pipeline"

    Baseline: [custom Azure DevOps pipeline setup baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Pack managed and unmanaged packages with `PowerPlatformPackSolution@2` (or `pac solution pack`) from the reviewed source, and run `PowerPlatformChecker@2` where you gate on Solution Checker. After import, run `PowerPlatformPublishCustomizations@2`; use `PowerPlatformApplySolutionUpgrade@2` for staged upgrades and `PowerPlatformDeleteSolution@2` only through a reviewed retirement change.

    Keep one publisher and prefix, maintain dependency order in the manifest and record installed solution versions after import. Don't promote unmanaged packages to production, and never pack a new zip in a deployment job.

=== "Custom GitHub Actions workflow"

    Baseline: [custom GitHub Actions workflow setup baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Pack managed and unmanaged packages with `pack-solution@v1` (or `pac solution pack`) from the reviewed commit, and run `check-solution@v1` where you gate on Solution Checker. Deploy with `import-solution@v1` and `publish-changes: true`; use `upgrade-solution@v1` for staged upgrades and `delete-solution@v1` only in a reviewed retirement workflow.

    Keep one publisher and prefix, maintain dependency order and verify installed solution versions after import. Never promote an unmanaged package to production and never pack a new zip in deployment jobs. Retain packages and manifests for the recovery window.

## References and implementation resources

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged packaging, upgrade and layering behaviour.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack, import, upgrade, version and checker commands.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - solution boundaries and dependencies.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - publisher, prefix and managed state.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - static analysis of solution packages.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Builds, packages, and release artefacts](../build-and-artifacts.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Custom connectors and API integrations](custom-connectors.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Release artefacts, manifests and evidence](release-artifacts-evidence.md)
