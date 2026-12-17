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

If you split, keep one publisher and prefix per application, keep tables together where practical, never put the same unmanaged component in two solutions, and maintain a dependency-ordered list where nothing depends on something below it. Deploy a managed base into each app development environment and build the app as an unmanaged layer on top. Test that the set installs cleanly into a fresh environment regularly. Microsoft's guidance on [Organise your solutions](https://learn.microsoft.com/power-platform/alm/organize-solutions) and [solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) is worth reading first.

## How common approaches handle this

| Approach | What it gives you | What it leaves with you |
| --- | --- | --- |
| Manual export and import | Any solution set you can import by hand | Order and dependency checking are manual; easy to get wrong |
| Dataverse Git integration | Versioned source for multiple solutions | No segmentation advice or dependency enforcement |
| Power Platform Pipelines | Sequential deployment of one solution per pipeline | Ordering across several solutions is up to you |
| Custom Azure DevOps or GitHub pipelines | Can deploy several solutions in a configured order | Boundary design and dependency rules are yours |
| Other accelerators and scripts | Varies by implementation | Check multi-solution support and ordering |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is designed for multi-solution releases: `alm-config.psd1` lists the solutions, BUILD packs them in dependency order, and DEPLOY installs them in that order as part of one numbered build. That removes manual ordering when a release spans several solutions, and source tags and deployment records show what went out together.

It doesn't design your solution boundaries or untangle a circular dependency. Choosing publishers, deciding what belongs together, moving components and testing a clean install are team decisions. It also expects the documented XML layout and doesn't prevent overlapping unmanaged components. Treat release ordering as a safety net, not a substitute for sensible design; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) — strategies for combining or splitting solutions.
- [Use segmented solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) — table segmentation and layering considerations.
- [Dependency tracking for solution components](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components) — how component and solution dependencies work.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed layers, unmanaged layers and lifecycle actions.
- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) — isolated development, managed bases and component conflicts.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — why downstream layers should be managed.
- [Check for component dependencies](https://learn.microsoft.com/power-platform/alm/check-solution-dependencies) — checking a solution's dependencies.

## Related reading

- [Unmanaged customizations downstream](unmanaged-customizations-downstream.md)
- [Editing production directly](editing-production-directly.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Desktop zip releases](desktop-zip-releases.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform environments, solutions, and branching models](../environments-and-solutions.md)
- [Power Platform builds, packages, and release artefacts](../build-and-artifacts.md)
- [Power Platform ALM approaches compared](../approaches.md)
