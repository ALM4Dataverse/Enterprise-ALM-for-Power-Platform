---
description: "Why one giant solution and uncontrolled splitting both cause slow imports, dependency cycles and layering conflicts, and how to choose boundaries."
---

# One giant solution or uncontrolled splitting

There are two ways teams get solution boundaries wrong, and they look like opposites. In the first, everything lives in one enormous solution, so changing a label means redeploying the whole application. In the second, solutions multiply without a plan, split by component type or by whoever created them, until the dependency graph looks like a plate of spaghetti.

Both are the same underlying problem: nobody deliberately decided where the boundaries should be. And both tend to bite late, when a release fails or someone tries to move a component.

## Why teams fall into it

A single solution is the default because it works. For a small app it keeps everything together, easy to deploy and audit. Splitting looks mature, and guidance about multiple solutions gets read as "split everything". Splitting by component type, with tables in one solution and flows in another, feels tidy but ignores actual dependencies.

Nobody owns boundaries as teams, vendors and apps grow either. Each maker creates a solution, components go wherever someone happened to be working, and the structure reflects history rather than design.

## What it costs

Be fair to the single solution first. For a small or medium app owned by one team, it's often right. The pain shows when it grows: imports take longer, releases carry every recent change, and unrelated work is coupled. A small fix can't ship without half-finished features, and a failed import hits the whole application.

Uncontrolled splitting has sharper failure modes. Solutions depend on each other, so they must be installed in a set order; get it wrong and imports fail with missing dependencies. Worse, dependencies can go both ways: A needs B and B needs A. Circular dependencies mean the set can't be installed into a clean environment in any order, and can't easily be removed or evolved later. You often discover the cycle at a production go-live, where step-by-step upgrades hid it.

Layering problems follow. The same unmanaged component can end up in two solutions, or an unchanged table can layer over another team's customisation. Multiple publishers make components hard to move, and unowned components get forgotten. The result is fragile releases and a team afraid to change anything.

## How to spot it

- The number of solutions grows, but nobody can explain the boundary or name an owner for each.
- Deployment order lives in a wiki page or someone's head, or is discovered by trial and error.
- The same table or component appears in several unmanaged solutions.
- Imports fail in a fresh environment with missing dependencies, while they worked in environments that already had everything.
- A small change needs a huge import, or one release drags unrelated changes along.

## How to fix it

Decide boundaries on purpose. Start with [environments and solutions](../environments-and-solutions.md): a single solution for small and medium apps with one team, or multiple solutions with dedicated development environments when ownership, release cadence or compliance scope differ.

If you split, keep one publisher and prefix per application, keep tables together where practical, never put the same unmanaged component in two solutions, and maintain a dependency-ordered list in which each solution comes after the solutions it depends on. Deploy a managed base into each app development environment and build the app as an unmanaged layer on top. Test that the set installs cleanly into a fresh environment regularly. Microsoft's guidance on [Organise your solutions](https://learn.microsoft.com/power-platform/alm/organize-solutions) and [solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) is worth reading first.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. List solutions in dependency order in the `solutions` array of `alm-config.psd1`: BUILD reads and packs them in that order and DEPLOY installs them in the same order as one numbered build. Source tags and deployment records show what went out together. Release ordering is a safety net, not a design fix: it doesn't choose publishers, move components, untangle circular dependencies or prevent overlapping unmanaged components, and it expects the documented XML layout; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Split solutions by ownership, deployment cadence and dependency, and keep a manifest recording build and deployment order. A single build pipeline should pack each solution in dependency order with `PowerPlatformPackSolution@2` and publish one artefact containing every zip and the manifest; deployment jobs import them in the same order with `PowerPlatformImportSolution@2`. Validate the dependency order in a clean environment, record installed versions per target, keep shared components in a dependency solution and avoid adding unrelated apps to one solution.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Split solutions by ownership and lifecycle, build them in dependency order with `pack-solution@v1` steps or a matrix, and publish one release artefact with a manifest. Deployment jobs follow the manifest order with `import-solution@v1`, using environment-scoped settings for each solution. Keep shared components in a foundation solution, validate the full dependency chain against a clean validation environment, record installed versions after deployment, and use CODEOWNERS or path-scoped workflows so each team reviews changes to its own solutions.

## References and implementation resources

- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) — strategies for combining or splitting solutions.
- [Use segmented solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) — table segmentation and layering considerations.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) — how component and solution dependencies work.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed layers, unmanaged layers and lifecycle actions.
- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) — isolated development, managed bases and component conflicts.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — why downstream layers should be managed.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — packing and importing solutions in each custom route.
- [Check for component dependencies](https://learn.microsoft.com/power-platform/alm/check-solution-dependencies) — checking a solution's dependencies.

## Related reading

- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Editing production directly](editing-production-directly.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Desktop zip releases](desktop-zip-releases.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
- [Power Platform builds, packages, and release artefacts](../build-and-artifacts.md)
- [Power Platform ALM approaches compared](../approaches.md)
