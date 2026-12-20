---
description: "Branching and promotion models for Power Platform: isolate unmanaged work per stream, merge in Git rather than Dataverse, and promote one build."
---

# Branching and promotion models for Power Platform teams

Most branching arguments are really environment arguments. Git branches are cheap and mergeable; Dataverse development environments are expensive, single-occupancy and unmergeable. A branch model that ignores that fact — long-lived branches sharing one unmanaged layer, or merges attempted by importing over each other — produces the conflicts, lost work and false reviews that give branching a bad name.

Three ideas carry the whole topic. First, **a branch is only as isolated as its development environment**: if two streams share one unmanaged layer, they are one stream however the branches look in Git. Second, **merging code and promoting a build are different decisions**: merges decide what source is releasable, promotion decides which tested package reaches the next environment, and confusing them rebuilds untested artefacts. Third, **choose the model by parallelism you actually need**: one serial stream earns one shared environment; every additional concurrent stream costs an environment to provision, secure and retire. This chapter covers those models and the merging discipline they require. For how solutions themselves are divided and packaged, see [Designing Power Platform solutions and branching models](solutions-and-branching.md); for which environments exist, see [Environment roles and topology](environment-topology.md).

## Branching and promotion models

A branch model defines where work lives, how it's reviewed and what counts as releasable; a promotion model defines how a reviewed artefact reaches environments. Merging code decides what source is released; promoting a build decides which package reaches the next environment. Confuse the two and you'll create brittle processes.

![Branching and promotion model: feature branches merge to main, builds are tagged, and one build is promoted through test and production with target settings](assets/diagrams/branching-promotion.svg)

*Figure 1. Branches organise review; numbered builds are promoted unchanged with target-specific settings.*

Avoid long-lived `dev`, `test` and `prod` branches: merging to deploy creates false conflicts and leaves production's source unclear. Use trunk-based flow with short-lived feature branches; see [Azure Repos branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) and [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow). Promote the same build identity through environments: if test and production deploy different branches, the artefact tested isn't the artefact released.

![Promotion states from develop through validate, test, UAT and pre-production to production, with rejection and failed checks returning to development](assets/diagrams/promotion-state-flow.svg)

*Figure 2. One build moves through each promotion state; rejection and failed checks return it to development.*

A branch only isolates work when its development environment isolates it too. Map each branch to its build and target, protect branches that feed production and put approvals on downstream environments.

> [!TIP]
> **Protect the path, not just the branch.** Require review for pipeline definitions, hooks and shared templates as well as application code.

### One branch, one development environment

Git branches are cheap; Power Platform environments aren't. The unmanaged solution you edit lives in a Dataverse environment, not a branch. Treat a development environment as belonging to one branch at a time: automation exports to the branch and imports or rebuilds from its source, and importing another branch over the top breaks that relationship. Unmanaged solutions share one layer, export reads the current state and imports change components in place; there's no working tree to stash.

> [!IMPORTANT]
> **A branch only isolates work when its development environment isolates it too.** The same component, such as a table or column, can belong to only one unmanaged solution at a time, and solutions touching the same table can still conflict.

**Reservations.** If an environment must be shared, reserve it for one stream at a time, run one export or import at a time and reset or import the baseline before handover. A reservation serialises access; it doesn't isolate work. See [environment roles and topology](environment-topology.md) for provisioning and lifecycle.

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

One `main` branch and one Dev environment fits a prototype or a single serial stream. Everyone edits the same unmanaged layer and exports to `main`, so a colleague's unfinished change travels in the next export. Protecting `main` controls how commits arrive, not what's mixed in the environment. Move on when people need to work at once; usually that means `develop` and `main`.

### Add pull-request review

![Develop and protected main: two makers share Dev-shared, develop merges to main through pull-request review and checks, and main builds promote to UAT and Production](assets/diagrams/branching-develop-main.svg)

*Figure 4. `develop` and protected `main` add pull-request review, but parallel edits still mix in one shared Dev environment.*

`develop` is the integration branch; protected `main` is releasable. One shared Dev environment belongs to `develop`: makers edit there, automation exports to it, and a pull request moves reviewed source into `main`. Nobody edits `main` directly, so it has no development environment.

This adds review at little cost but suits one change stream at a time: two makers mix unfinished work in the shared environment, and the pull request reviews combined source. After a merge, rebuild `develop` and its Dev environment from merged source, or the next export can undo the merge. For urgent fixes, add a hotfix stream.

### Run a parallel hotfix stream

![Hotfix branch with its own Dev-hotfix environment alongside develop, merging urgently to protected main and back into develop, with main builds promoting to UAT and Production](assets/diagrams/branching-hotfix-streams.svg)

*Figure 5. A hotfix branch gets its own Dev-hotfix environment, merges to `main` for an urgent release and then merges back so the next release keeps the fix.*

This supports two streams: normal work on `develop` and an urgent fix on a short-lived `hotfix` branch, each with its own environment. `Dev-hotfix` starts from the release tag, so only the smallest fix is present and unfinished `develop` changes don't come along. Export to `hotfix`, review and validate, merge into protected `main` through an expedited but explicit path, and release. Then merge the fix back into `develop` or the next normal build re-releases the bug; import merged source into `Dev-develop` and delete the hotfix branch and environment.

A hotfix path is faster and narrower, not a bypass: the same checks, build identity and approval evidence apply. If two features need to progress independently, use feature branches.

### Isolate every change with feature branches

![Two feature branches with separate Dev-feature environments, each merging to protected main through pull-request review and checks before promotion to UAT and Production](assets/diagrams/branching-feature-isolation.svg)

*Figure 6. Each feature branch owns its own environment, so parallel work stays separate; merge through pull requests and retire both afterwards.*

Every change gets a short-lived branch and its own environment: `feature/a` with `Dev-feature/a`, `feature/b` with `Dev-feature/b`. Each environment holds only that feature's unmanaged work, so makers work in parallel, test before integrating and pause one without freezing another's release. Protected `main` stays releasable.

Isolation isn't free: every branch environment needs provisioning, licensing or capacity, target settings, credentials, access control and cleanup. Tie its life to the branch: start from the current baseline, limit access to that change's makers, import merged source when the branch updates, and reset or delete it when the branch merges. Separate environments prevent accidental mixing, not deliberate integration: two features touching the same component still conflict.

### Merging changes

Git can merge unpacked solution source; Dataverse can't merge two environments. A development branch can still deploy a build from its own source to its own optional test environment, provided that target stays separate from `main`'s UAT and Production path and integrated UAT still runs on the merged release.

**What Git merges, and what Dataverse doesn't.** Unpacked source is XML or YAML. Git combines changes to different files automatically and asks a person to resolve competing edits; a clean merge only proves Git combined the text, not that the solution imports, upgrades or works. Dataverse has no three-way merge: importing an unmanaged solution merges customisations into the shared unmanaged layer, and for overlapping components the last import wins. So merge in a pull request, build once from the merged commit, deploy to a disposable build validation environment and run checks, then promote that build onward. A merge commit is reviewed source, not a tested release.

**Keeping merges small and safe.**

- **Keep branches short-lived and bring `main` in often.** Small frequent merges cost less than one long branch that collides at the end.
- **Synchronise environments after merges.** Import or rebuild from merged source so the next export starts from the same baseline.
- **Validate non-trivial integrations.** Run the built package through a disposable validation target before UAT and production, especially after parallel merges or schema changes; serialise use or use separate targets.
- **Merge in the right directions.** Features merge to protected `main` by pull request; hotfixes merge to `main` then back to `develop`; retire branches and environments after merge.
- **Never merge zipped packages by hand.** An exported zip is a deployment package, not merge source; loading one over another can silently replace components.

### Scaling branch and environment patterns across repositories

Branch and environment patterns stay consistent when each application repository is thin and follows one shared implementation. Copied branch-mapped pipelines diverge: tooling upgrades and security fixes repeat in every repository, mapping and controls drift, and scarce expertise maintains duplicates. ALM4Dataverse keeps each application repository thin, with `alm-config.psd1` declaring branch and target intent, `solutions/` and application assets, data and hooks carrying its content, and small generated callers pinned by `repository` and `ref` to one shared implementation that platform maintainers upgrade deliberately while application teams own their configuration, solution content and environment choices. See [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md).

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main-and-develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); configure a hotfix stream the same way. EXPORT writes source to the mapped branch and IMPORT rebuilds environments from source, so environments stay disposable and recreatable from Git. Optional build validation mutates a shared environment, so serialise runs or give streams separate targets. ALM4Dataverse doesn't choose your branch model, create or reset environments, merge source or enforce branch policies — those stay with your team and provider controls. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub supply for branch control and promotion, and what you would build to match the branch-to-environment mapping above.

### Custom Azure DevOps pipeline

Azure DevOps natively provides branch policies, build validation, environments with approvals and locks, and Power Platform Build Tools tasks for export and import. What you would have to build and maintain is everything connecting them: branch-to-target mapping with one development environment per active stream, caller pipelines that export to the mapped branch and build from merged commits, a hotfix path from the release tag through the same gates, environment provisioning and retirement tied to branch life, and shared templates that keep the model consistent across repositories. Without that layer, each repository invents its own mapping and the environments drift apart.

### Custom GitHub Actions workflow

GitHub Actions natively provides rulesets, required status checks, environments with branch policies and reviewers where the plan allows, and Power Platform actions for export and import. Matching the baseline means building the same connective tissue yourself: reusable workflows per branch pattern, per-branch target selection and credentials, pull-request validation without deployment, a hotfix route through the same gates, and lifecycle handling for the environments behind feature branches. Plan limits on private-repository protection then become part of your branching design, whether you like it or not.

## References and implementation resources

### Branching, team development and merging

- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) - developer isolation, branching and component conflict considerations.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About merge conflicts](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/about-merge-conflicts), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branch models, conflict resolution and protection references.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) and [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - environment binding, single-branch behaviour and conflict handling.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - ALM4Dataverse branch mapping and boundaries.

## Related reading

- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Power Platform environments, roles and topology](environment-topology.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

