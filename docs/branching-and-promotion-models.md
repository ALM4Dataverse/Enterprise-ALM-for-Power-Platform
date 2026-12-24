---
description: "Branching and promotion models for Power Platform: isolate unmanaged work per stream, merge in Git rather than Dataverse, and promote one build."
---

# Branching and promotion models for Power Platform teams

Most branching arguments are really environment arguments. Git branches are cheap and mergeable. Dataverse development environments are expensive, single-occupancy and unmergeable. A branch model that ignores that produces the conflicts, lost work and false reviews that give branching a bad name.

Three ideas carry the topic:

- **A branch is only as isolated as its development environment.** If two streams share one unmanaged layer, they are one stream, whatever the branches look like in Git.
- **Merging code and promoting a build are different decisions.** Merges decide what source is releasable. Promotion decides which tested package reaches the next environment.
- **Choose the model by the parallelism you actually need.** One serial stream earns one shared environment. Every additional concurrent stream costs an environment to provision, secure and retire.

For how solutions themselves are divided and packaged, see [Designing Power Platform solutions and branching models](solutions-and-branching.md). For which environments exist, see [Environment roles and topology](environment-topology.md).

## Branching and promotion models

A branch model defines where work lives, how it is reviewed and what counts as releasable. A promotion model defines how a reviewed artefact reaches environments. Confuse the two and the process becomes brittle.

![Branching and promotion model: feature branches merge to main, builds are tagged, and one build is promoted through test and production with target settings](assets/diagrams/branching-promotion.svg)

*Figure 1. Branches organise review; numbered builds are promoted unchanged with target-specific settings.*

Avoid long-lived `dev`, `test` and `prod` branches. Merging to deploy creates false conflicts and leaves production's source unclear. Use trunk-based flow with short-lived feature branches; see [Azure Repos branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) and [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow).

Promote the same build identity through environments. If test and production deploy different branches, the artefact you tested is not the artefact you released.

![Promotion states from develop through validate, test, UAT and pre-production to production, with rejection and failed checks returning to development](assets/diagrams/promotion-state-flow.svg)

*Figure 2. One build moves through each promotion state; rejection and failed checks return it to development.*

A branch isolates work only when its development environment isolates it too. Map each branch to its build and target. Protect the branches that feed production, and put approvals on downstream environments.

> [!TIP]
> **Protect the path, not just the branch.** Require review for pipeline definitions, hooks and shared templates as well as application code.

### One branch, one development environment

Git branches are cheap. Power Platform environments are not. The unmanaged solution you edit lives in a Dataverse environment, not a branch.

Treat a development environment as belonging to one branch at a time. Automation exports to that branch and imports or rebuilds from its source. Importing another branch over the top breaks the relationship. Unmanaged solutions share one layer, export reads the current state, and imports change components in place. There is no working tree to stash.

> [!IMPORTANT]
> **A branch only isolates work when its development environment isolates it too.** Adding a component to a second unmanaged solution doesn't copy it. Both solutions point at the same table or column, so an edit through either one changes both.

**Reservations.** If an environment must be shared, reserve it for one stream at a time. Run one export or import at a time, and reset or import the baseline before handover. A reservation serialises access; it does not isolate work. See [environment roles and topology](environment-topology.md) for provisioning and lifecycle.

### Compare branching strategies

Decide how many parallel changes you need, then give each stream its own environment or serialise the work.

| Branch model | Branches | Dev environments | Parallel work |
| --- | --- | --- | --- |
| Single branch | `main` only | One shared Dev | None; changes mix |
| Develop and main | `develop`, protected `main` | One shared Dev | None |
| Develop, hotfix and main | `develop`, hotfix, protected `main` | One for `develop`, one for hotfix | Two streams |
| Feature branches | Short-lived `feature/*`, protected `main` | One per active feature | One per environment |

### Start with a shared environment

![One main branch and a shared Dev environment where two makers' changes mix; build validation leads to UAT and Production](assets/diagrams/branching-single-main.svg)

*Figure 3. A shared `main` branch and Dev environment mix parallel edits before commit.*

One `main` branch and one Dev environment fits a prototype or a single serial stream. Everyone edits the same unmanaged layer and exports to `main`, so a colleague's unfinished change travels in the next export.

Protecting `main` controls how commits arrive. It does not control what is mixed in the environment. Move on when people need to work at the same time; usually that means `develop` and `main`.

### Add pull-request review

![Develop and protected main: two makers share Dev-shared, develop merges to main through pull-request review and checks, and main builds promote to UAT and Production](assets/diagrams/branching-develop-main.svg)

*Figure 4. `develop` and protected `main` add pull-request review, but parallel edits still mix in one shared Dev environment.*

`develop` is the integration branch. Protected `main` is releasable. One shared Dev environment belongs to `develop`: makers edit there, automation exports to it, and a pull request moves reviewed source into `main`. Nobody edits `main` directly, so it needs no development environment.

This adds review at little cost, but it still suits one change stream at a time. Two makers mix unfinished work in the shared environment, and the pull request reviews combined source. After a merge, rebuild `develop` and its Dev environment from merged source, or the next export can undo the merge. For urgent fixes, add a hotfix stream.

### Run a parallel hotfix stream

![Hotfix branch with its own Dev-hotfix environment alongside develop, merging urgently to protected main and back into develop, with main builds promoting to UAT and Production](assets/diagrams/branching-hotfix-streams.svg)

*Figure 5. A hotfix branch gets its own Dev-hotfix environment, merges to `main` for an urgent release and then merges back so the next release keeps the fix.*

This supports two streams: normal work on `develop`, and an urgent fix on a short-lived `hotfix` branch. Each has its own environment. `Dev-hotfix` starts from the release tag, so only the smallest fix is present and unfinished `develop` changes do not come along.

Export to `hotfix`, review and validate, merge into protected `main` through an expedited but explicit path, and release. Then merge the fix back into `develop`, or the next normal build re-releases the bug. Import merged source into `Dev-develop`, and delete the hotfix branch and environment.

A hotfix path is faster and narrower, not a bypass. The same checks, build identity and approval evidence apply. If two features need to progress independently, use feature branches.

Suppose a form in development already depends on an unreleased column. Production needs a fix to a flow trigger today. Start from the released commit in a separate hotfix environment. Verify the export doesn't include the new column, promote the fix and merge it back. Capture outstanding maker edits before refreshing development. Test the fixed flow again with the new column present.

### Isolate every change with feature branches

![Two feature branches with separate Dev-feature environments, each merging to protected main through pull-request review and checks before promotion to UAT and Production](assets/diagrams/branching-feature-isolation.svg)

*Figure 6. Each feature branch owns its own environment, so parallel work stays separate; merge through pull requests and retire both afterwards.*

Every change gets a short-lived branch and its own environment: `feature/a` with `Dev-feature/a`, `feature/b` with `Dev-feature/b`. Each environment holds only that feature's unmanaged work, so makers work in parallel, test before integrating, and pause one without freezing another's release. Protected `main` stays releasable.

Isolation is not free. Every branch environment needs provisioning, licensing or capacity, target settings, credentials, access control and cleanup. Tie its life to the branch: start from the current baseline, limit access to that change's makers, import merged source when the branch updates, and reset or delete it when the branch merges.

Separate environments prevent accidental mixing. They do not prevent deliberate integration: two features that touch the same component still conflict.

### Merging changes

Git can merge unpacked solution source. Dataverse cannot merge two environments. A development branch can still deploy a build from its own source to its own optional test environment, provided that target stays separate from `main`'s UAT and Production path, and integrated UAT still runs on the merged release.

**What Git merges, and what Dataverse does not.** Unpacked source is XML or YAML. Git combines changes to different files automatically and asks a person to resolve competing edits. A clean merge proves that Git combined the text; it does not prove that the solution imports, upgrades or works.

Dataverse has no three-way merge. Importing an unmanaged solution merges customisations into the shared unmanaged layer, and for overlapping components the last import wins. So merge in a pull request, build once from the merged commit, deploy to a disposable build validation environment and run checks, then promote that build onward. A merge commit is reviewed source, not a tested release.

**Keeping merges small and safe.**

- **Keep branches short-lived and bring `main` in often.** Small frequent merges cost less than one long branch that collides at the end.
- **Synchronise environments after merges.** Import or rebuild from merged source so the next export starts from the same baseline.
- **Validate non-trivial integrations.** Run the built package through a disposable validation target before UAT and production, especially after parallel merges or schema changes. Serialise use or use separate targets.
- **Merge in the right directions.** Features merge to protected `main` by pull request. Hotfixes merge to `main`, then back to `develop`. Retire branches and environments after merge.
- **Never merge zipped packages by hand.** An exported zip is a deployment package, not merge source. Loading one over another can silently replace components.

### When solution source conflicts

Sooner or later two people change the same form and Git shows you several hundred lines of XML. Don't pick a side and hope.

| What conflicted | What to do |
| --- | --- |
| Solution version | Take the higher number, then let the next export set the new one. Never reuse a version for different content. |
| Root component list | Usually keep both additions. Check that every listed component has its source files. |
| A form, view or site map | Don't hand-merge anything beyond a trivial edit. Keep one side, import it into a development environment, make the other change again there and export. |
| A flow or canvas app | Treat it as a rebuild. Keep one version and repeat the other change in the designer. |
| Plug-in or script source | Merge it as ordinary code and run the tests. Never merge the compiled output. |

Then build the merged commit and import it somewhere disposable. Valid XML can still be a broken form.

Redoing somebody's change feels wasteful. It's normally quicker than finding out which GUID you dropped. If the same form conflicts every week, the problem is ownership, not merging.

### Scaling branch and environment patterns across repositories

Standardise how teams reserve and release environments. Refuse a second reservation for the same target unless the teams have explicitly chosen shared development. Record the branch, owner and expiry against the reservation. See [scaling across repositories](scaling-across-repositories.md).

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Map branches to development environments](https://alm4dataverse.github.io/stable/usage/branching-strategies/). EXPORT writes to the mapped branch. IMPORT updates that environment from source but doesn't reset it, so leftovers can remain.

## Implementing this in your own Azure DevOps or GitHub pipelines

Maintain an approved mapping from branch to development environment. In Azure DevOps, use template parameters to select a known stage and service connection. In GitHub Actions, map trusted refs to predefined environments and restrict which branches may deploy. Reject an unknown branch rather than falling back to a shared target.

Allocate, seed and retire each isolated development environment explicitly. Test with two feature branches: they mustn't overwrite one another's unmanaged changes. Promote the selected build after merge rather than rebuilding from a target branch.

## References and implementation resources

### Branching, team development and merging

- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) — developer isolation, branching and component conflict considerations.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About merge conflicts](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/about-merge-conflicts), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branch models, conflict resolution and protection references.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) and [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) — environment binding, single-branch behaviour and conflict handling.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse branch mapping and boundaries.

## Related reading

- [Source control and repository structure](repository-structure.md)
- [Power Platform branches, reviews, and repository hygiene](branches-and-reviews.md)
- [Release cadence, trains and hotfixes](release-cadence-and-feature-flags.md)
