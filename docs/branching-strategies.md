---
description: "How Power Platform branches map to development environments: shared single branch, pull-request review, hotfix streams and isolated feature environments."
---

# Power Platform branching strategies and environments

Git branches are cheap; Power Platform environments aren't. A branch records history in Git, but the unmanaged solution you edit lives in a Dataverse environment. If two branches share an environment, they share one set of unmanaged changes. Whichever branch exports next carries whatever is there, including someone else's half-finished work. The branch didn't isolate anything.

Decide how many parallel changes you need, then give each stream its own environment or serialise the work. This page pairs four branch models with environments and explains merging.

## One branch, one environment

Treat a development environment as belonging to one branch at a time: it holds that branch's unmanaged solutions, connections and data. Automation exports to the branch and imports or rebuilds from its source. If another branch is checked out or imported over the top, the environment no longer represents your branch.

Unmanaged customisations share one unmanaged layer, so concurrent editors collide over components and layers. Export reads the current solution state, not just your edits, so a colleague's unfinished change can travel in your commit. Imports change components in place; there's no working tree to stash.

> [!IMPORTANT]
> **A branch only isolates work when its development environment isolates it too.** Solutions don't change that: all unmanaged solutions in one environment share one unmanaged layer, and the same component, such as a table or column, can belong to only one unmanaged solution at a time. Solutions touching the same table can still layer over or conflict with each other.

**Reservations.** If you can't run an environment per branch, a shared environment can be safe for one stream at a time. Name the owning branch or change, restrict access, freeze edits and exports during handover, run one export or import at a time (provider checks or exclusive locks can enforce that), and reset or import the baseline before passing it on. A reservation serialises access; it doesn't isolate parallel work.

## Compare branching strategies

| Branch model | Branches | Dev environments | Parallel work |
| --- | --- | --- | --- |
| Single branch | `main` only | One shared Dev | None; changes mix |
| Develop and main | `develop`, protected `main` | One shared Dev for `develop` | None |
| Develop, hotfix and main | `develop`, hotfix, protected `main` | One for `develop`, one for hotfix | Two streams |
| Feature branches | Short-lived `feature/*`, protected `main` | One per active feature | One per environment |

## Start with a shared environment (single branch with no isolation)

![Git branch diagram for one main branch, unprotected. Maker A and Maker B both point into a red Dev-main environment badge saying it is shared by every maker with no isolation possible. Commits show change A, then change A mixed with in-progress change B. Each development branch has its own optional Test target; the release path from main runs through optional build validation to UAT and Production](assets/diagrams/branching-single-main.svg)

*Figure 1. One shared `main` branch and one Dev environment: both makers contribute to the same environment, parallel edits mix before they are committed, and there's nowhere to keep them apart.*

One `main` branch and one Dev environment fits a prototype or a single serial stream. Everyone edits the same unmanaged layer and exports to `main`; a colleague's unfinished change travels in the next export. Protecting `main` controls how commits arrive, not what's mixed in the environment. Merging here is committing to the same line. Move on when people need to work at once or changes need independent review; usually that means `develop` and `main`.

## Add pull-request review (develop and main)

![Git branch diagram with protected main above develop. Main has no development environment and shows release tags only. Maker A and Maker B both point into the shared Dev-shared environment. Develop branches from a released tag, has commits A, B and C in Dev-shared, and merges to main through PR review and checks. Each development branch has its own optional Test target; the release path from main runs through optional build validation to UAT and Production](assets/diagrams/branching-develop-main.svg)

*Figure 2. `develop` and protected `main` give you pull-request review and checks, but both makers contribute to one shared Dev environment, so parallel edits still mix in the source that gets exported.*

`develop` is the integration branch; protected `main` is releasable. One shared Dev environment belongs to `develop`: makers edit there, automation exports to `develop`, and a pull request moves reviewed source into `main`. Builds from `main` are validated and deployed. Nobody edits `main` directly, so it has no development environment.

This adds a review gate at little cost, but suits one change stream at a time. The shared Dev environment has one unmanaged layer, so two makers mix unfinished changes before either reaches `develop`. The pull request reviews combined source, not each person's change, so a release can carry unfinished work.

`main` is protected: changes arrive only through reviewed pull requests, never by export or direct push. After a merge, rebuild `develop` and its Dev environment from merged source, or the next export can undo or duplicate the merge. If an urgent fix must run while `develop` holds unfinished work, add a hotfix stream.

## Run a parallel hotfix stream (develop, hotfix and main)

![Git branch diagram with protected main above develop and hotfix. The development team points into Dev-develop, while an on-call developer points into a separate Dev-hotfix. Hotfix branches from a released tag, merges urgently to main, then merges back into develop before the next normal release. Main shows release tags only. Each development branch has its own optional Test target; the release path from main runs through optional build validation to UAT and Production](assets/diagrams/branching-hotfix-streams.svg)

*Figure 3. A hotfix branch gets its own Dev-hotfix environment for the on-call developer, runs alongside normal work in `develop`, merges to `main` for an urgent release and then merges back so the next release keeps the fix.*

This model supports two streams: normal work on `develop` and an urgent fix on a short-lived `hotfix` branch, each with its own environment. `Dev-develop` carries ongoing work. `Dev-hotfix` starts from released source or the release tag, so only the smallest fix is present and unfinished `develop` changes don't come along. Export to `hotfix`, review and validate, merge into protected `main` through an expedited but explicit path, and release.

Then merge the fix back into `develop`. Otherwise the next normal build re-releases the bug: `main` has the fix, `develop` doesn't. Merge the hotfix commit into `develop`, import merged source into `Dev-develop`, and delete the hotfix branch and environment when done.

Two streams are the ceiling: if two features need to progress independently, use feature branches. A hotfix path is faster and narrower, not a bypass; the same checks, build identity and approval evidence apply, and a skipped stage needs a recorded exception.

## Isolate every change (feature branches with full isolation)

![Git branch diagram with protected main above two independent feature branches, feature/a and feature/b. Maker A points into Dev-feature/a and Maker B points into Dev-feature/b. Each feature merges back to main through PR review and checks, with main showing release tags only. Each development branch has its own optional Test target; the release path from main runs through optional build validation to UAT and Production](assets/diagrams/branching-feature-isolation.svg)

*Figure 4. Each feature branch owns its own environment for its own maker, so parallel work stays separate; merge through pull requests and retire the branch and environment afterwards.*

Every change gets a short-lived branch and its own environment: `feature/a` with `Dev-feature/a`, `feature/b` with `Dev-feature/b`. Each environment holds only that feature's unmanaged work, so makers work in parallel, test before integrating and pause one without freezing another's release. Protected `main` stays releasable.

Isolation isn't free. Every branch environment needs provisioning, licensing or capacity, target settings, credentials, access control and cleanup. Tie the environment's life to the branch: build it from the current baseline when work starts, limit access to the people on that change, import merged source when the branch updates, and reset or delete it when the branch merges. Developer environments have per-user limits and licensing rules; branch environments are often sandboxes, so plan cost and lifecycle with [environment roles and topology](environment-topology.md).

Feature isolation makes merging explicit. Update from protected `main` and re-test before opening a pull request. Separate environments prevent accidental mixing, not deliberate integration: two features touching the same component still conflict.

## Merging changes in Power Platform delivery

Git can merge unpacked solution source; Dataverse can't merge two environments.

### Test environments for development branches

Development branches don't have to wait for `main` to be tested. A branch can deploy a build from its own source to its own optional test environment during development, so testers can try a feature or hotfix before merge. Keep each branch's test target separate from `main`'s UAT and Production release path and from other branches' test targets: label which branch feeds it, build the source you intend to test and still run integrated UAT on the merged release.

### What Git merges, and what Dataverse doesn't

Unpacked solution source is XML or YAML files. Git merges those files: changes to different files often combine automatically, while competing edits need a person to resolve the conflict. A clean merge only proves Git combined the text, not that the solution imports, upgrades or works.

Dataverse has no three-way merge for environments. Importing an unmanaged solution merges customisations into the shared unmanaged layer and can conflict; for overlapping components, the last import wins. So merge source in a pull request, build once from the merged commit, deploy that build to a disposable build validation environment and run the checks. Promote the same build onward. A merge commit is reviewed source, not a tested release.

### Keeping merges small and safe

- **Keep branches short-lived and bring `main` in often.** Small, frequent merges cost less than a long branch that collides with everything at the end. Merge or rebase from `main` regularly, then validate.
- **Reduce overlapping ownership.** Give each table or component one owner, and split solutions by lifecycle or ownership where practical; parallel branches are easiest when they touch different files.
- **Resolve conflicts deliberately.** Inspect the XML or YAML, understand what each side changes, and merge the source carefully. Direct editing is fine when you know the file; recreating in a development environment is an option, not a requirement.
- **Synchronise environments after merges.** Merging source doesn't update a development environment. Import or rebuild from the merged source so the next export starts from the same baseline.
- **Add a build validation environment when integration is non-trivial.** Run the built package through a disposable validation target before UAT and production, especially after merging parallel branches, changing schema or data, or upgrading dependent solutions. A clean merge can still fail to import or layer correctly. Imports and hooks mutate it, so serialise use or give concurrent builds separate targets.
- **Merge in the right directions.** Feature branches merge to protected `main` by pull request. Hotfixes merge to `main` and then back to `develop`. Retire a feature branch and its environment after merge.
- **Never merge zipped packages by hand.** A solution zip exported from an environment is a deployment package, not merge source. Loading one over another can silently replace components and leaves no reviewable history.

### Merging when the process is manual

Manual export and import has no real merge. In a shared environment the last save or import wins, with no conflict marker and often no history. With separate environments and zipped hand-offs, nothing detects overlapping components; someone reimports another zip and tries to remember what was in each. That's hand reconciliation, not a merge.

You can limit the damage: name an owner, use freeze windows, import changes one at a time into a dedicated integration environment, verify them, re-export the combined result from a known state and record what each package contained. That serialises work; it doesn't make parallel work safe. Move to source control for concurrent development and reviewable merges.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse maps branches to development targets by convention (for example `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`), with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); configure a hotfix stream the same way. It connects existing environments and doesn't create, copy or reset them, leaving provisioning, access and cleanup to your team.

    EXPORT writes source to the mapped branch and IMPORT rebuilds or synchronises an environment from source so shared or feature environments pick up merged changes. Optional build validation mutates a shared environment, so serialise runs. ALM4Dataverse doesn't merge source, resolve conflicts or enforce branch policies; configure those in Azure DevOps or GitHub and see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline). Express branch-to-environment mapping in YAML: a branch trigger or condition selects the matching deployment stage and Azure Pipelines environment. For each branch you want to build or deploy, create a pipeline or stage template with variables for the target environment and use an `${{ if eq(variables['Build.SourceBranch'], 'refs/heads/main') }}` condition, or a separate pipeline per branch.

    Don't let two branches deploy into the same target environment. Trigger deployment from the pipeline for the branch that owns the target, and use a Branch control check alongside the baseline environment approvals and exclusive locks so only the owning branch can deploy. Pull-request builds should run validation without target deployment; use `pr:` triggers and conditions to exclude deploy jobs.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline). Use workflow triggers and environment branch policies to map branches to environments. A workflow can trigger on `push` to a specific branch and read the target URL, secrets and environment name from a branch-specific environment; a shared workflow takes `environment` as an input. For pull requests, use `on: pull_request` and skip deployment jobs.

    ```yaml
    on:
      push:
        branches: [main]
      workflow_dispatch:
    ```

    Protect each environment with a deployment branch policy so only `main` can deploy to `production` and only `develop` to `test`, adding required reviewers where your plan supports them. Give each active branch its own development environment; never point two branches at one unmanaged environment or merge their exports by hand. Feature branches can run build validation and preview environments without being allowed to deploy production.

## References and implementation resources

### Branching, team development and merging

- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) - developer isolation, branching and component conflict considerations.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) - branch models, merging and release flow.
- [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) and [About merge conflicts](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/about-merge-conflicts) - short-lived branches, pull requests and conflict resolution.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) and [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - environment binding, single-branch behaviour and conflict handling.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - unmanaged layers, imports and conflicts.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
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
