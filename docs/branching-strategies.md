---
description: "How Power Platform branches map to development environments: shared single branch, PR review, hotfix streams and isolated feature environments."
---

# Power Platform branching strategies and environments

Git branches are cheap; Power Platform environments aren't. A branch records history in Git, but the unmanaged solution you edit lives in a Dataverse environment. If two branches share an environment, they share one set of unmanaged changes. Whichever branch exports next carries whatever is there, including someone else's half-finished work. The branch didn't isolate anything.

Decide how many parallel changes you need, then give each stream its own development environment or serialise the work. This page pairs four common branch models with their environments and explains how merging works.

## One branch, one environment

Treat a development environment as belonging to one branch at a time. It holds that branch's unmanaged solutions, connections and data. Automation exports to the branch and imports or rebuilds from the branch's source. If another branch is checked out or imported over the top, the environment no longer represents your branch.

This follows from how Dataverse works. Unmanaged customisations share one unmanaged layer, so concurrent editors collide over components and layers. Export reads the current solution state, not just your edits, so a colleague's unfinished change can travel in your commit. Importing changes components in place; there's no working tree to stash.

> [!IMPORTANT]
> **A branch only isolates work when its development environment isolates it too.** Sharing an environment between branches mixes unmanaged changes before source control sees them.

**Reservations.** If you can't run an environment per branch, a shared environment can be safe for one stream at a time. Name the owning branch or change, restrict access, freeze edits and exports during handover, run one export or import at a time (provider checks or exclusive locks can enforce that), and reset or import the baseline before passing it on. A reservation serialises access; it doesn't isolate parallel work.

## Compare branching strategies

| Branch model | Branches | Development environments | Parallel work | Good fit |
| --- | --- | --- | --- | --- |
| Single branch | `main` only | One shared Dev | None; changes mix | Prototype or one serial stream |
| Develop and main | `develop`, protected `main` | One shared Dev for `develop` | None | Review and controlled releases, one change stream |
| Develop, hotfix and main | `develop`, hotfix, protected `main` | One each for `develop` and hotfix | Two streams | Live app needing urgent fixes while development continues |
| Feature branches | Short-lived `feature/*`, protected `main` | One per active feature | One per environment | Several makers or features in flight |

## Start with a shared environment (single branch with no isolation)

![Git branch diagram for one main branch, unprotected. Maker A and Maker B both point into a red Dev-main environment badge saying it is shared by every maker with no isolation possible. Commits show change A, then change A mixed with in-progress change B](assets/diagrams/branching-single-main.svg)

*Figure 1. One shared `main` branch and one Dev environment: both makers contribute to the same environment, parallel edits mix before they are committed, and there's nowhere to keep them apart.*

One `main` branch and one Dev environment is the simplest start and fits a prototype or a single serial stream. Everyone edits the same unmanaged layer and exports to `main`. There's no separate branch or environment to hold back someone else's unfinished work. If a colleague changes another component while you prepare a release, the next export includes both.

Protecting `main` controls how commits arrive, but not what's already mixed in the environment. Merging here is committing to the same line: parallel work has mixed before any merge decision. Move on when two people need to work at once or changes need independent review. Usually that means `develop` and `main`.

## Add pull-request review (develop and main)

![Git branch diagram with protected main above develop. Main has no development environment and shows release tags only. Maker A and Maker B both point into the shared Dev-shared environment. Develop branches from a released tag, has commits A, B and C in Dev-shared, and merges to main through PR review and checks](assets/diagrams/branching-develop-main.svg)

*Figure 2. `develop` and protected `main` give you pull-request review and checks, but both makers contribute to one shared Dev environment, so parallel edits still mix in the source that gets exported.*

`develop` is the integration branch; protected `main` is releasable. One shared Dev environment belongs to `develop`: makers edit there, automation exports to `develop`, and a pull request moves reviewed source into `main`. Builds from `main` are validated and deployed. Nobody edits `main` directly, so it has no development environment.

This adds a real review gate at little environment cost, and suits a team that can run one change stream at a time. Its limit is concurrency. The shared Dev environment has one unmanaged layer, so two makers mix unfinished changes before either reaches `develop`. The pull request reviews the combined source, not each person's isolated change, so a release can carry work someone else hasn't finished.

`main` is protected: changes arrive only through reviewed pull requests, never by export or direct push. After a merge, import or rebuild `develop` and its Dev environment from the merged source before the next export, or that export can undo or duplicate the merged change. If an urgent fix must run while `develop` holds unfinished work, one shared environment isn't enough; add a hotfix stream.

## Run a parallel hotfix stream (develop, hotfix and main)

![Git branch diagram with protected main above develop and hotfix. The development team points into Dev-develop, while an on-call developer points into a separate Dev-hotfix. Hotfix branches from a released tag, merges urgently to main, then merges back into develop before the next normal release. Main shows release tags only](assets/diagrams/branching-hotfix-streams.svg)

*Figure 3. A hotfix branch gets its own Dev-hotfix environment for the on-call developer, runs alongside normal work in `develop`, merges to `main` for an urgent release and then merges back so the next release keeps the fix.*

This model supports two streams: normal work on `develop` and an urgent fix on a short-lived `hotfix` branch, each with its own environment. `Dev-develop` carries ongoing work. `Dev-hotfix` starts from released source or the release tag, so only the smallest fix is present and none of the unfinished `develop` changes come along. Export to `hotfix`, review and validate, merge into protected `main` through an expedited but explicit path, and release.

Then merge the fix back into `develop`. Skipping that is a classic way to lose a hotfix: `main` has it, `develop` doesn't, and the next normal build re-releases the bug. Merge the hotfix commit into `develop`, import merged source into `Dev-develop`, and delete the hotfix branch and environment when done.

Two streams are the ceiling: if two features need to progress independently, use feature branches. A hotfix path is faster and narrower, not a bypass. The same checks, build identity and approval evidence apply, and any skipped stage needs a recorded exception.

## Isolate every change (feature branches with full isolation)

![Git branch diagram with protected main above two independent feature branches, feature/a and feature/b. Maker A points into Dev-feature/a and Maker B points into Dev-feature/b. Each feature merges back to main through PR review and checks, with main showing release tags only](assets/diagrams/branching-feature-isolation.svg)

*Figure 4. Each feature branch owns its own environment for its own maker, so parallel work stays separate; merge through pull requests and retire the branch and environment afterwards.*

Every change gets a short-lived branch and its own environment: `feature/a` with `Dev-feature/a`, `feature/b` with `Dev-feature/b`. Each environment holds only that feature's unmanaged work, so makers work in parallel without stepping on each other, test a feature before it joins the integration line, and pause one without freezing another's release. Protected `main` stays releasable.

Isolation isn't free. Every branch environment needs provisioning, licensing or capacity, target settings, credentials and access control, then cleanup. Tie the environment's life to the branch: build it from the current baseline when work starts, limit access to the people on that change, import merged source when the branch updates, and reset or delete it when the branch merges. A stale feature environment is just drift with a nice name. Developer environments have per-user limits and licensing rules; branch environments are often sandboxes, so plan cost and lifecycle with [environment roles and topology](environment-topology.md).

Feature isolation makes merging explicit. Bring the branch up to date with protected `main` and re-test before opening a pull request. Separate environments prevent accidental mixing, not deliberate integration: two features touching the same component still conflict. When a change merges, delete the branch, retire its environment and build from `main`.

## Merging changes in Power Platform delivery

Merging is where branch and environment choices meet. Git can merge unpacked solution source; Dataverse can't merge two environments.

### What Git merges, and what Dataverse doesn't

Unpacked solution source is XML or YAML files. Git merges those files: changes to different files often combine automatically, while competing edits need a person to resolve the conflict. A clean merge only proves Git combined the text, not that the solution imports, upgrades or works.

Dataverse has no three-way merge for environments. Importing an unmanaged solution merges customisations into the shared unmanaged layer and can conflict; for overlapping components, the last import wins. So merge source in a pull request, build once from the merged commit, deploy that build to a validation environment and run the checks. Promote the same build onward. A merge commit is reviewed source, not a tested release.

### Keeping merges small and safe

- **Keep branches short-lived and bring `main` in often.** Small, frequent merges cost far less than a long branch that collides with everything at the end. Merge or rebase from protected `main` into feature branches regularly, then validate.
- **Reduce overlapping ownership.** Give each table or component one owning team, and split solutions by lifecycle or ownership where practical. Parallel branches are easiest when they touch different files.
- **Resolve conflicts deliberately.** Inspect the XML or YAML, understand what each side changes, and merge the source carefully. Direct editing is fine when you know the file; recreating in a development environment is an option, not a requirement.
- **Synchronise environments after merges.** Merging source doesn't update a development environment. Import or rebuild from the merged source so the next export starts from the same baseline.
- **Merge in the right directions.** Feature branches merge to protected `main` by pull request. Hotfixes merge to `main` and then back to `develop`. Retire a feature branch and its environment after merge.
- **Never merge zipped packages by hand.** A solution zip exported from an environment is a deployment package, not merge source. Loading one over another can silently replace components and leaves no reviewable history.

> [!TIP]
> **Treat the merged commit as a new candidate.** Resolve conflicts, build once, validate in a target-like environment, then promote it. Don't reuse a package built before the merge.

### Merging when the process is manual

Manual export and import has no real merge. In a shared environment two people edit one unmanaged layer and the last save or import wins, with no conflict marker and often no history. With separate environments and zipped hand-offs, nothing detects overlapping components; someone reimports another zip and tries to remember what was in each. That's hand reconciliation, not a merge.

You can limit the damage: name an owner, use freeze windows, import changes one at a time into a dedicated integration environment, verify them, re-export the combined result from a known state and record what each package contained. That serialises work; it doesn't make parallel work safe. Move to source control when you need concurrent development and reviewable merges.

## How common approaches handle branches and environments

| Approach | Branch-to-environment mapping | Merging and review | Constraints |
| --- | --- | --- | --- |
| Manual export and import | Usually one shared Dev; extra environments by hand | No automated merge; hand-offs and reapplication | No enforced history or conflict detection |
| Dataverse Git integration | One branch per environment binding; solution binding splits folders or branches | Pull requests and merges in the provider; promotion needs Pipelines or CI | Single-branch binding, commit-all behaviour and managed-environment prerequisites |
| Power Platform Pipelines | One development environment per solution with fixed managed stages | No branch collaboration; sequential promotion | Single stream, no parallel branch environments and managed target licensing |
| Custom Azure DevOps or GitHub pipelines | Team maps each branch or stream to an environment, or reserves a shared one | Pull-request policies, validation, build once and validation environments | Team owns provisioning, credentials, locks, cleanup and merge discipline |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse maps branches to development targets by convention, such as `main` to `Dev-main`, `develop` to `Dev-develop` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); the same convention covers a hotfix stream you configure. It connects existing environments and doesn't create, copy or reset them, leaving provisioning, access, reservations and cleanup to your team.

EXPORT writes source to the mapped branch; IMPORT rebuilds or synchronises an environment from source, which is how a shared or feature environment picks up merged changes. BUILD produces a numbered immutable package and deploy promotes it by identity; optional build validation updates a shared environment in place, so serialise concurrent use. ALM4Dataverse doesn't merge source, resolve conflicts or enforce branch policies; configure those in Azure DevOps or GitHub. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

</aside>

## References and custom-pipeline building blocks

### Branching, team development and merging

- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) - developer isolation, branching and component conflict considerations.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) - branch models, merging and release flow.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - protecting release branches and requiring review.
- [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) and [About merge conflicts](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/about-merge-conflicts) - short-lived branches, pull requests and conflict resolution.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) and [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - environment binding, single-branch behaviour and conflict handling.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - unmanaged layers, imports and conflicts.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - host, stages and development environment model for in-product pipelines.

## Related reading

- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Power Platform source control and repository structure](source-control.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Branches, reviews, and repository hygiene](branches-and-reviews.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Glossary](glossary.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
