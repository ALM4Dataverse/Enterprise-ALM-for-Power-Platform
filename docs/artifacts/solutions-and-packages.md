---
description: "How to package, version and promote Dataverse solutions through managed layers, dependency order, upgrade decisions, rollback limits and recovery paths."
---

# Solutions and packages in ALM

A Dataverse solution is both a packaging unit and part of the target environment's deployment state. Its components define what your application is, while its managed or unmanaged state, version and installed layers decide what an import actually changes. So don't treat the solution package as the whole release. ALM has to treat it as one artefact among several, with its own version, build identity, dependency order and verification step.

## What travels inside a solution

Solutions carry metadata and behaviour, not the business records those components operate on. That catches people out. A solution can import perfectly and still leave you with an app that doesn't work because the rows it relies on aren't there.

| Content | In the solution? | Release responsibility |
| --- | --- | --- |
| Tables, columns, forms, views, apps, flows, web resources, roles, environment variable and connection reference definitions | Yes | Build managed packages for downstream targets and keep unpacked source reviewable |
| Plug-ins, custom controls and code assets | Yes, as components or mapped build output | Build from pinned source, sign where required and map required files into the package |
| Configuration and reference rows, attachments and notes | Schema only | Deliver through a data process or integration |
| Environment-specific values, secrets and connection IDs | No | Supply from platform settings or secret stores at deployment |
| Azure infrastructure, SharePoint templates and classic Power Pages files | No | Deploy as separate ordered release steps |
| Security role definitions and column security profiles | Yes | Ship inside the solution and assign principals per environment separately |

A solution version and a build identity answer different questions. The solution version
tells Dataverse how the incoming package compares with what's already installed. The build
identity records which source commit, pipeline run and pinned inputs produced the release.
Record both, and promote one immutable build instead of rebuilding inside each environment.
If validation tested one build and production got a fresh one, you've learned nothing
useful from your validation.

The unpacked source format and any solution map file belong to that same contract. Choose
YAML or classic XML per solution and keep it consistent; a SolutionPackager map file should
be reviewed like code because it decides which compiled or generated files enter the
package. Mixed repositories and ad hoc pack-time edits make review and reproducibility
harder. The documented ALM4Dataverse solution layout uses classic XML; check the current
release for YAML source-format and map-file support before converting a solution. See
[source control and repository structure](../repository-structure.md) and
[Who is the source of truth?](../pro-code/source-of-truth.md).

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

![Decision grid showing target solution state leading to install, skip, update, upgrade, resolve pending upgrade or remediate unmanaged customisations](../assets/diagrams/solution-install-update-upgrade-decision.svg)

*Figure 1. The target's installed state and layer state decide whether an import installs, updates, upgrades, skips or needs remediation.*

How layers stack, why an unmanaged layer can hide a managed update, how publishers own base and application layers, and what the three root component inclusion modes carry are covered in [Solution layers, publishers and component inclusion](solution-layers-and-component-inclusion.md).

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives every solution a controlled lifecycle. EXPORT captures development state into Git with version increments for changed content; BUILD packs both managed and unmanaged forms from reviewed source; DEPLOY installs managed by default, or unmanaged when a solution sets `deployUnmanaged = $true`; IMPORT always installs unmanaged. A same-version package is skipped, and content claims fail the build when different content reuses a claimed version.

To configure this, list each solution by unique name in dependency order in `alm-config.psd1`; guided setup's solutions step sets that order. Mapped build output joins the package at BUILD; where the installed release supports it, set `sourceFormat` and `mapFile` per solution through guided setup or in `alm-config.psd1` and confirm preview status first. For more information see [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Pack both forms from the same source, then let deployment choose per solution: managed downstream, unmanaged for development sync.

```yaml
# GitHub Actions
- run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
- run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore_unmanaged.zip --packagetype Unmanaged
- run: pac solution import --environment $env:DATAVERSE_URL --path ./out/ContosoCore.zip
```

```yaml
# Azure DevOps
- task: PowerPlatformPackSolution@2
  inputs:
    solutionSourceFolder: '$(Build.SourcesDirectory)/solutions/ContosoCore'
    solutionOutputFile: '$(Build.ArtifactStagingDirectory)/ContosoCore.zip'
    SolutionType: Managed
- publish: '$(Build.ArtifactStagingDirectory)/ContosoCore.zip'
  artifact: ContosoCore
```

Version discipline is yours to implement. Export increments versions on change and same-version imports skip, so hash each packed zip per version and fail the build on a mismatch. Two builds claiming one version with different content must not both reach a target, or the second silently deploys as a phantom change.

## References and implementation resources

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged packaging, upgrade and layering behaviour.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack, import, upgrade, version and checker commands.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - solution boundaries and dependencies.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - publisher, prefix and managed state.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions.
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
- [Solution layers, publishers and component inclusion](solution-layers-and-component-inclusion.md)
- [Packaging, storing, and promoting Power Platform release artefacts](../artifact-management.md)
