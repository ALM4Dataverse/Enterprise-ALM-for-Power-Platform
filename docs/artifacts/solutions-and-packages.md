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

For a managed solution, inspect the target **and** decide what should happen to components missing from the candidate. Dataverse offers update, upgrade and stage for upgrade. Your release policy chooses between them. A change in a particular version segment doesn't instruct Dataverse to delete anything.

| Check in this order | Decision | What to verify |
| --- | --- | --- |
| Import active, upgrade pending or unexpected unmanaged changes | Stop and investigate | Identify the operation and affected layers before applying or removing anything |
| Absent | Install | Check dependencies, publisher and data prerequisites |
| Installed version newer than candidate | Refuse the downgrade | Check the target and selected build; use the recovery plan |
| Same version | Verify before skipping | Match the recorded package identity. Reject different content under one version. Check unfinished work after import separately. |
| Candidate newer; keep omitted components | Update | Omitted components remain. Will the old flow still run? |
| Candidate newer; remove omitted components | Upgrade | Check dependencies and data loss. Stage for upgrade if you need old and new components together during migration. Apply the upgrade after reconciliation. |

Suppose `2.4.1.1` omits a column shipped in `2.4.1.0`. An update leaves it in place. An upgrade can delete it and its data. If you expected the column to disappear just because the ZIP changed, a clean install will give you false confidence. Rehearse the actual operation on a copy of the old schema.

Unmanaged imports change the shared unmanaged layer. Leaving a component out of an unmanaged package doesn't give you managed upgrade semantics.

**Keep recovery separate from deployment.** Retained older packages help with baselines
and investigation, but an older solution package isn't a guaranteed downgrade. Use a
forward fix, a tested restore or a recreation plan for recovery; see
[Approvals and promotion](../approvals-and-promotion.md) and
[Recovering from a failed Power Platform deployment](../recovery.md). Testing that restore
path before you need it is time well spent.

![Decision grid showing target solution state leading to install, skip, update, upgrade, resolve pending upgrade or remediate unmanaged customisations](../assets/diagrams/solution-install-update-upgrade-decision.svg)

*Figure 1. Check for drift and pending work before using the intended treatment of omissions to choose an operation.*

How layers stack, why an unmanaged layer can hide a managed update, how publishers own base and application layers, and what the three root component inclusion modes carry are covered in [Solution layers, publishers and component inclusion](solution-layers-and-component-inclusion.md).

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse EXPORT captures changed solution source and increments versions. BUILD packs managed and unmanaged forms and checks version claims. For a managed solution, DEPLOY installs when absent, skips the installed version, updates within the same major/minor pair and stages an upgrade when the pair differs. That's framework policy. Check for downgrades before promotion. An unmerged upgrade for another version blocks deployment.

List solutions in dependency order in guided setup's solutions step (`alm-config.psd1`). Managed is the default; reserve `deployUnmanaged = $true` for an agreed exception. IMPORT synchronises development unmanaged. For more information see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Use `PowerPlatformPackSolution@2` in Azure DevOps or `pac solution pack` in GitHub Actions to produce the intended package type from compatible source. Record solution versions and fingerprints before publishing. Refuse different content under an existing version.

In a protected job, use a reviewed script to check the installed solution, publisher, dependencies and pending upgrades. Select explicit import options from the table above. If you've staged an upgrade, require migration and reconciliation to pass before applying it. Test a missing component against an installed baseline, then repeat with a newer target and confirm the script refuses to write.

## References and implementation resources

- [Update or upgrade a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/update-solutions) — what each import option does to omitted components.

- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged packaging, upgrade and layering behaviour.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack, import, upgrade, version and checker commands.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [Use table segmentation in solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) - solution boundaries and dependencies.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) and [Managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) - publisher, prefix and managed state.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - static analysis of solution packages.

## Related reading

- [Solution layers, publishers and component inclusion](solution-layers-and-component-inclusion.md)
- [Data movement, migration and reconciliation](../data-migration-and-reconciliation.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
