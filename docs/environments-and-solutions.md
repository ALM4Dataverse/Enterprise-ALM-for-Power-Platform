---
description: "How Power Platform environments, Dataverse solutions and branching fit together, with implementation tabs for three enterprise delivery routes."
---

# Power Platform environments, solutions, and branching models

Three decisions shape most Power Platform releases: which environments exist and what each is for, how customisations are divided into Dataverse solutions, and how branches and promotion move a change to production. In my view these three decisions belong together. Make them together and you get a release path that's easy to reason about. Make them separately and you'll get unexplained solution layers, import dependency errors, developers overwriting each other, and a production environment nobody can confidently rebuild.

This page is the hub for those three decisions. It shows how the three enterprise routes—ALM4Dataverse, a custom Azure DevOps pipeline and a custom GitHub Actions workflow—implement them, and where context-only options such as manual delivery, Dataverse Git integration and Power Platform Pipelines fit. The practical detail lives in three focused pages:

- [Environment roles and topology](environment-topology.md) covers environment types, tenant and region boundaries, managed environments and licensing, shared versus isolated development, and lifecycle operations such as backup, reset, copy and delete.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) covers solution boundaries, publishers, dependencies, the solution artefact, install versus update versus upgrade, and how branching and promotion models fit together.
- [Branching strategies and environments](branching-strategies.md) covers one branch per environment, the single-branch, develop and main, hotfix and feature-branch models, and how changes merge with source control or fall back to hand reconciliation without it.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse connects to existing environments and doesn't create, copy or reset them ([glossary](glossary.md#environments-solutions-and-branching)). Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance; setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

    Solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments. IMPORT uses unmanaged packages and optional build validation updates a shared environment in place; managed environments aren't required. See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

    For the design detail behind these choices, use [environment roles and topology](environment-topology.md), [branching strategies and environments](branching-strategies.md) and [solutions and branching](solutions-and-branching.md).

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline). Represent environments as deployment stages in `azure-pipelines.yml`, and give each branch its own development connection and unmanaged environment so exports can't overwrite one another. Create solutions with a single publisher and prefix, keep dependencies in one solution or an ordered list, and pack one managed and one unmanaged zip per solution in dependency order.

    Deploy solution packages in dependency order with `PowerPlatformImportSolution@2` and verify the installed solution versions after import.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline). Represent each target as a GitHub environment with branch deployment policies, and map each branch to its own development environment so exports don't collide. Build one release artefact containing managed and unmanaged zips plus a dependency-ordered manifest, using one publisher and prefix and a predictable solution order.

    Use a dedicated environment for build validation so concurrent runs don't share unmanaged layers, deploy with `import-solution@v1` in manifest order, and verify the installed solution versions after import.

## Strengths and fit boundaries

The table covers the three implementation routes alongside the context-only options above so you can see where each fits; the book's implementation depth stays with the three routes.

| Approach | Strong fit | Poor fit or boundary |
| --- | --- | --- |
| Manual export and import | A small, low-change app or a one-off move between environments | Frequent releases, several makers, enforced change control or proving which package deployed |
| Dataverse Git integration | Maker-heavy fusion teams on Azure DevOps or GitHub working in developer environments | Environments outside managed status where required, XML layouts or cross-tenant use; deployment and promotion still need pipelines |
| Power Platform Pipelines | In-product deployment of one solution into managed targets where validation, host-side retention and optional delegated approvals matter | Multiple solutions or table data in one release, mandatory non-managed targets, cross-tenant delivery or deeper branch review |
| Custom Azure DevOps pipeline | Teams already using Azure Repos or Azure Boards with CI/CD skills needing a topology, several solutions, data and assets that in-product tools don't cover | Teams with no platform-engineering capacity to own pipeline code, service connections, pinning, tokens and retries |
| Custom GitHub Actions workflow | Teams already using GitHub with CI/CD skills needing the same control through environments, reusable workflows and OIDC federation | Teams without capacity to own workflow code, action pinning, secrets, runners and retries |
| ALM4Dataverse | Teams on Azure DevOps or GitHub that want configuration-driven multi-solution releases with provider approvals and no managed-environment requirement | In-product only deployment with no repository workflow, immediate cross-tenant support, or teams that never want to maintain configuration and shared-code upgrades |

The trade-off is always **control versus operating cost**. More control over topology, solution boundaries and promotion means more setup, identities and review work. Keep environment and solution design simple enough that your team can actually operate it.

## References and implementation resources

### Platform context, Git integration, provider automation and branching

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - context on in-product solution promotion, managed target requirements and limits.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - source-control integration scope, object format and code-first considerations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform CLI admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - automation commands for solutions and environment administration.
- [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - packing and unpacking solution source.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branching and protection references.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - status of the deprecated accelerator.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Core principles for trustworthy delivery](core-principles.md)
- [Environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/)
