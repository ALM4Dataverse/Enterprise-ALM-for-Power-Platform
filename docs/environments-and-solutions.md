---
description: "How Power Platform environments, Dataverse solutions and branching fit together, with ALM4Dataverse implementation guidance and extension comparison."
---

# Power Platform environments, solutions, and branching models

Three decisions shape most Power Platform releases: which environments exist and what each is for, how customisations are divided into Dataverse solutions, and how branches and promotion move a change to production. In my view these three decisions belong together. Make them together and you get a release path that's easy to reason about. Make them separately and you'll get unexplained solution layers, import dependency errors, developers overwriting each other, and a production environment nobody can confidently rebuild.

This page is the hub for those three decisions. It shows how ALM4Dataverse, the book's primary enterprise implementation route, applies them, and how a custom Azure DevOps pipeline or custom GitHub Actions workflow compares on native capability and what you would need to build and maintain. The practical detail lives in three focused pages:

- [Environment roles and topology](environment-topology.md) covers environment types, tenant and region boundaries, managed environments and licensing, shared versus isolated development, and lifecycle operations such as backup, reset, copy and delete.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) covers solution boundaries, publishers, dependencies, the solution artefact, install versus update versus upgrade, and how branching and promotion models fit together.
- [Branching strategies and environments](branching-strategies.md) covers one branch per environment, the single-branch, develop and main, hotfix and feature-branch models, and how changes merge with source control or fall back to hand reconciliation without it.

## Fit and boundaries

The table places ALM4Dataverse as the primary enterprise implementation route and frames the other options by their native capabilities and the extension work or trade-offs they bring.

| Option | Role | Strong fit | Boundary or extension burden |
| --- | --- | --- | --- |
| ALM4Dataverse | Primary implementation route | Teams on Azure DevOps or GitHub that want configuration-driven multi-solution releases with provider approvals and no managed-environment requirement | Immediate cross-tenant support, or teams that never want to maintain configuration and shared-code upgrades |
| Custom Azure DevOps pipeline | Alternative built on provider primitives | Native fit: teams already using Azure Repos or Azure Boards with CI/CD skills needing a topology, several solutions, data and assets that in-product tools don't cover | To match ALM4Dataverse you would build and maintain pipeline code, per-branch connections and target mapping, solution ordering and packaging, deployment settings, version checks, service connections, pinning, tokens and retries |
| Custom GitHub Actions workflow | Alternative built on provider primitives | Native fit: teams already using GitHub with CI/CD skills needing the same control through environments, reusable workflows and OIDC federation | To match ALM4Dataverse you would build and maintain workflow code, a dependency-ordered release manifest, per-branch environment mapping, settings and version checks, action pinning, secrets, runners and retries |
| Dataverse Git integration | Comparison context | Maker-heavy fusion teams on Azure DevOps or GitHub working in developer environments | Environments outside managed status where required, XML layouts or cross-tenant use; deployment and promotion still need pipelines |

The trade-off is always **control versus operating cost**. ALM4Dataverse moves much of the topology, solution ordering and promotion setup into shared configuration and code you upgrade, while a custom pipeline or workflow trades recurring configuration and upgrade work for code, identities and checks your team owns directly. Keep environment and solution design simple enough that your team can actually operate it.

## Scaling across many repositories and projects

The design choices on this page multiply as the number of applications and projects grows. If every application repository carries its own copied or bespoke pipeline, each repository becomes a large, divergent codebase with its own branch mapping, solution ordering, deployment settings steps and approval wiring. Provider and plugin upgrades and security fixes then have to be applied and verified in every repository, controls and evidence drift between teams, and scarce platform expertise is spent maintaining duplicates instead of improving one delivery path.

ALM4Dataverse keeps each application repository thin: `alm-config.psd1` records the environment, solution and branch intent, `solutions/` holds exported solution source, `assets/`, `data/` and `hooks/` hold application content, and small generated callers reference one shared implementation by `repository` and `ref`. Ownership is split between platform and shared maintainers, who own and deliberately upgrade the shared code, and application teams, who own their configuration, solution content and environment decisions. See [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) for the full operating model.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse connects to existing environments and doesn't create, copy or reset them ([glossary](glossary.md#environments-solutions-and-branching)). Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance; setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

Solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments. IMPORT uses unmanaged packages and optional build validation updates a shared environment in place; managed environments aren't required. See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

For the design detail behind these choices, use [environment roles and topology](environment-topology.md), [branching strategies and environments](branching-strategies.md) and [solutions and branching](solutions-and-branching.md).

## Capability and extension comparison

ALM4Dataverse is the book's primary enterprise implementation route. The custom routes below are compared on the capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure DevOps provides deployment stages, environment approvals and checks, and Power Platform Build Tools tasks for solution import and verification. A custom pipeline would have to build and maintain its own configuration-driven solution ordering, per-branch target mapping, managed and unmanaged packaging choices, deployment settings application and post-import version checks, together with the identity, pinning, token and retry handling behind them.

### Custom GitHub Actions workflow

GitHub provides environments with branch deployment policies, reusable workflows and Power Platform GitHub Actions for solution import and verification. A custom workflow would have to build and maintain a dependency-ordered solution manifest, per-branch environment mapping, consistent managed and unmanaged handling, deployment settings application and post-import version checks, plus action pinning, secret management, runner capacity and retry behaviour.

## References and implementation resources

### Git integration, provider automation and branching

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - source-control integration scope, object format and code-first considerations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform CLI admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - automation commands for solutions and environment administration.
- [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - packing and unpacking solution source.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branching and protection references.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - status of the deprecated accelerator.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md)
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
