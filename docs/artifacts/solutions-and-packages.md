---
description: "How to package, version and promote Dataverse solutions through managed layers, dependency order, upgrade decisions, rollback limits and recovery paths."
---

# Solutions and packages in ALM

Here's the thing about a Dataverse solution: it's both a packaging unit and part of the
target environment's deployment state. Its components define what your application is, but
its managed or unmanaged state, version and installed layers decide what an import will
actually change. So don't treat the solution package as the whole release. ALM has to
treat it as one artefact among several, with its own version, build identity, dependency
order and verification step.

ALM4Dataverse is the primary enterprise route this guide uses for that contract. Custom
Azure DevOps pipelines and custom GitHub Actions workflows are compared later on native
capability and what you would extend to match.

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
[Approvals and promotion](../approvals-and-promotion.md) and
[Recovering from a failed Power Platform deployment](../recovery.md). Testing that restore
path before you need it is time well spent.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse keeps each configured solution in `solutions` in dependency order and treats
the build as one immutable artefact. EXPORT copies configured solutions from the development
environment, detects changes and updates solution versions through a reserved version
scheme. BUILD packs both managed and unmanaged packages and records the build identity.
DEPLOY selects the managed or unmanaged package through the solution's `deployUnmanaged`
setting (default `$false`) and reports what was deployed, while IMPORT always selects
unmanaged packages. A same-version package is skipped unless the version changes, so a retry
leaves the target alone.

Unpacked source stays reviewable by default, with mapped build output supplied during BUILD.
Solution Checker can run from the build workflow and its report can accompany the artefact.
See [Solutions and Solution Checker in guided setup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/),
[Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/),
[Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/),
[Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and the
[`solutions` configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).
Environment Analysis previews installed solution versions, component differences and
unassessed areas before deployment, so you can see what's about to change before you pull
the trigger.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides the orchestration primitives: Azure Repos and branch policies, YAML
pipelines and templates, environments with approvals and checks, variable groups, service
connections, pipeline artefacts and deployment history. Microsoft's Power Platform Build
Tools and the Power Platform CLI add tasks for the solution lifecycle, including
`PowerPlatformPackSolution@2` for packing from reviewed source, `PowerPlatformChecker@2`
for Solution Checker, `PowerPlatformImportSolution@2` for import,
`PowerPlatformPublishCustomizations@2` for publishing customisations,
`PowerPlatformApplySolutionUpgrade@2` for staged upgrades and
`PowerPlatformDeleteSolution@2` for reviewed retirement.

Those tasks execute individual operations; they don't impose a complete solution delivery
contract. To match the ALM4Dataverse baseline you would have to build and maintain
dependency ordering across multiple solutions, one publisher and prefix convention,
immutable build numbering with a recorded build identity, a rule that deployment promotes an
existing package and never repacks, same-version skip logic so retries leave the target
unchanged, Solution Checker gating with report retention, post-import verification of
installed solution versions, separation of unmanaged packages from production promotion, and
a drift comparison equivalent to Environment Analysis. You would also own recovery retention
for packages and manifests and the review process for your own scripts and templates.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets,
environments with protection rules and reviewers (depending on plan), variables and
secrets, OpenID Connect federation, artefacts and run history. Microsoft's Power Platform
Actions and the Power Platform CLI provide the matching solution operations, including
`pack-solution@v1` for packing from the reviewed commit, `check-solution@v1` for Solution
Checker, `import-solution@v1` for import and publishing, `upgrade-solution@v1` for staged
upgrades and `delete-solution@v1` for reviewed retirement.

Those are building blocks rather than a complete solution release contract. To match the
ALM4Dataverse baseline you would have to build and maintain reusable workflow layers for
export, build, deployment and validation; dependency ordering and one publisher and prefix
convention; immutable package numbering, manifests and proof that deployment jobs never
repack source; same-version retry behaviour; Solution Checker gating and evidence retention;
installed-version verification after import; separation of unmanaged packages from production
promotion; a drift comparison equivalent to Environment Analysis; and package and manifest
retention for the recovery window. Approvals also need to respect GitHub plan capabilities
rather than assuming required reviewers are always available.

## References and implementation resources

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged packaging, upgrade and layering behaviour.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack, import, upgrade, version and checker commands.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - solution boundaries and dependencies.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - publisher, prefix and managed state.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - static analysis of solution packages.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Power Platform environment roles and topology](../environment-topology.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Building and validating a Power Platform release](../build-process.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Custom connectors and API integrations](custom-connectors.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Packaging, storing, and promoting Power Platform release artefacts](../artifact-management.md)
