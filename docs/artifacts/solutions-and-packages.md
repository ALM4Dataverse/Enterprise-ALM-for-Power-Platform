---
description: "Learn how to package, version, and promote Dataverse solutions through managed layers, dependencies, updates, upgrades, rollback boundaries, and recovery."
---

# Solutions and packages in ALM

A Dataverse solution is both a packaging unit and part of the target environment's
deployment state. Its components define what an application is; its managed or unmanaged
state, version and installed layers determine what an import will actually change. ALM
treats the solution package as one artifact among several, with its own version, build
identity, dependency order and verification step.

## What travels inside a solution

Solutions carry metadata and behavior, not the business records those components operate
on.

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages for downstream targets and keep unpacked source reviewable |
| Plug-ins, custom controls and code assets | Yes, as components or mapped build output | Build from pinned source, sign where required and map required files into the package |
| Configuration and reference rows, attachments and notes | Schema only | Deliver through a data process or integration |
| Environment-specific values, secrets and connection IDs | No | Supply from provider settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy as separate ordered release steps |
| Security role definitions and column security profiles | Yes | Ship inside the solution and assign principals per environment separately |

A solution version and a build identity answer different questions. The solution version
tells Dataverse how the incoming package compares with what is installed. The build
identity records which source commit, pipeline run and pinned inputs produced the release.
Record both, and promote one immutable build instead of rebuilding inside each environment.

## Install, update, or upgrade?

The target's installed state, not the pipeline's intent, decides how an import behaves.

| Target state | Decision | Main risk or check |
| --- | --- | --- |
| Solution not installed | Install | Check dependencies, publisher, prerequisites and any data that must follow |
| Same version already installed | Skip | A retry should leave the target unchanged; bump the version when content changes |
| Different version with the same major and minor | Update | Typically additive; confirm the package does not need to remove components or reshape data |
| Different major or minor version | Upgrade | Applies a new managed layer and can remove components omitted from the package |
| Pending upgrade already staged | Resolve first | Apply or deliberately remove it before another conflicting upgrade |
| Unmanaged customization in the target | Remediate | Managed import can overwrite or conflict with unmanaged changes |

**Prefer additive upgrades and explicit migrations.** Keep schema changes additive where
practical, run data migrations while old and new components coexist, and verify the target
after the upgrade applies. When an upgrade removes a table, column or component, test with
production-like data first and record what is intentionally removed or transformed.

**Keep recovery separate from deployment.** Retained older packages help with baselines
and investigation, but an older solution package is not a guaranteed downgrade. Use a
forward fix, a tested restore or a recreation plan for recovery; see
[Approvals, promotion and recovery](../approvals-recovery.md).

## How common approaches handle solutions

### Manual export and import

A maker exports a solution and another person imports it into the target. This is easy to
start and transparent for occasional changes, but depends on operator ordering, has weak
version and evidence controls and makes it easy to import an unmanaged package downstream.

### Git integration and Power Platform Pipelines

Dataverse Git integration syncs solutions and solution objects between a developer
environment and Azure DevOps or GitHub. Power Platform Pipelines promotes solutions
through stages with approvals, delegated deployments and preconfigured settings. The
built-in path fits solution-centric teams, but has limits on single development
environments per solution, one solution per deployment and managed target requirements.
See [Approaches compared](../approaches.md) for the full boundary.

### Custom pipelines and ALM4Dataverse

Custom Azure DevOps pipelines or GitHub workflows using PAC CLI, Power Platform Build
Tools or GitHub Actions provide full control over unpacking, versioning, packing and
deployment order. The team owns the layout, version policy, validation and recovery.
ALM4Dataverse implements that pattern as a configurable framework for teams that want
consistent solution handling without writing every step.

## How ALM4Dataverse approaches this

ALM4Dataverse keeps each configured solution in `solutions` in dependency order and
treats the build as one immutable artifact. EXPORT copies configured solutions from the
development environment, detects changes and updates solution versions through a reserved
version scheme. BUILD packs both managed and unmanaged packages and records the build
identity. DEPLOY selects the package kind from the solution setting and reports what was
deployed, while IMPORT always selects unmanaged packages. A same-version package is
skipped unless the version changes.

Unpacked source stays reviewable by default, with mapped build output supplied during
BUILD. Solution Checker can run from the build workflow and its report can accompany the
artifact. See [Solutions and Solution Checker in guided setup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/),
[Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/),
[Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/),
[Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and the
[`solutions` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).
Environment Analysis previews installed solution versions, component differences and
unassessed areas before deployment.

## References and custom-pipeline building blocks

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged packaging, upgrade and layering behavior.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack, import, upgrade, version and checker commands.
- [Organize your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - solution boundaries and dependencies.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - publisher, prefix and managed state.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - static analysis of solution packages.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Builds, packages, and release artifacts](../build-and-artifacts.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Release artifacts, manifests and evidence](release-artifacts-evidence.md)
