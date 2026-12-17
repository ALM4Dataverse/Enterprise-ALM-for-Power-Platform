---
description: "How Power Platform environments, Dataverse solutions, and branching and promotion models fit together, with a comparison of common ALM approaches."
---

# Power Platform environments, solutions, and branching models

Three decisions shape most Power Platform releases: which environments exist and what each is for, how customisations are divided into Dataverse solutions, and how branches and promotion move a change to production. In my view these three decisions belong together. Make them together and you get a release path that's easy to reason about. Make them separately and you'll get unexplained solution layers, import dependency errors, developers overwriting each other, and a production environment nobody can confidently rebuild.

This page is the hub for those three decisions. It compares how common approaches handle them and shows where each one fits. The practical detail lives in three focused pages:

- [Environment roles and topology](environment-topology.md) covers environment types, tenant and region boundaries, managed environments and licensing, shared versus isolated development, and lifecycle operations such as backup, reset, copy and delete.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) covers solution boundaries, publishers, dependencies, the solution artefact, install versus update versus upgrade, and how branching and promotion models fit together.
- [Branching strategies and environments](branching-strategies.md) covers one branch per environment, the single-branch, develop and main, hotfix and feature-branch models, and how changes merge with source control or fall back to hand reconciliation without it.

## How common approaches handle environments, solutions and branches

No approach gives you a free choice on all three. In-product tools make some combinations easy and rule out others; custom pipelines leave the choices open but make you own the consequences.

| Approach | Environment topology | Solution scope | Branching and promotion | Main constraints |
| --- | --- | --- | --- | --- |
| Manual export and import | Any topology an operator can reach | Any number, managed by hand | Team agreement; often hand-offs | Weak evidence, manual settings, no enforced review |
| Dataverse Git integration | Developer environments with Azure DevOps or GitHub | Syncs solutions and objects to a shared repository layout | Branches and pull requests; promotion handled by pipelines | Not a deployment engine; use in developer environments, not test or production |
| Power Platform Pipelines | Host plus stages; managed targets; cross-geo opt-in | One solution per deployment, one development environment per solution, managed only, no data | Sequential stages with validation and optional approvals | Managed target licensing and enforcement, no multi-solution or data deployment, no cross-tenant deployment |
| Custom Azure DevOps or GitHub pipelines | Any reachable topology you build | Any number of solutions in dependency order plus data and assets | Branch policies, PR validation, environment approvals, tags and artefact stores | Team owns pipeline code, pinning, secrets, retries and maintenance |
| ALM4Dataverse | Any configured topology; connects existing environments | Multiple solutions in dependency order; managed default, optional unmanaged | Main-only, main plus develop and feature branch models with branch-to-environment convention | Team owns branch policies, identities, retention, hooks and recovery |

### Manual export and import

Manual deployment fits any topology, but it collapses export, import and verification into one person's hands, selects target values from memory and hands off files rather than promoting a controlled step. It suits a small, low-change app.

### Dataverse Git integration

Git integration syncs unmanaged solutions between developer environments and Azure DevOps or GitHub, letting makers commit, branch and sync in Power Apps. Teams typically pair it with Power Platform Pipelines or provider pipelines for managed deployment. Its object format stores shared objects once, and code-first assets need a build process that keeps source authoritative. See the [Git integration overview](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview).

### Power Platform Pipelines

Power Platform Pipelines links one development environment and managed target stages around a host that stores configuration and artefacts. It exports once, validates connections and variables, and deploys the same managed artefact sequentially with optional delegated approvals. One solution uses one development environment, each deployment carries one solution and no table data, unmanaged and cross-tenant deployment are unsupported, and targets must be managed with enforcement rolling out from October 2026. See [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines).

### Custom Azure DevOps or GitHub pipelines

Custom pipelines place no inherent limit on topology, solution count or branching model. Teams implement feature environments, dependency-ordered imports, managed and unmanaged targets, data and validation with Build Tools, GitHub Actions and PAC CLI, and own branch mapping, credentials, pinning, retries, partial-failure recovery and platform updates. See the [custom pipeline reference map](custom-pipeline-reference.md).

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse connects to existing environments and doesn't create, copy or reset them ([glossary](glossary.md#environments-solutions-and-branching)). Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance. Setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

Solutions are listed by unique name in dependency order in the `solutions` array of `alm-config.psd1`. Deployment installs managed packages by default, allows `deployUnmanaged` per solution, and applies target connections, environment values, process ownership and security assignments at deployment. IMPORT uses unmanaged packages, builds deploy by identity, and optional build validation updates a shared environment in place. Managed environments are not required. See the [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

For the environment side, start with [environment roles and topology](environment-topology.md). For branch-to-environment mapping and merging, start with [branching strategies and environments](branching-strategies.md). For solution design and artefacts, start with [solutions and branching](solutions-and-branching.md).

</aside>

## Strengths and fit boundaries

| Approach | Strong fit | Poor fit or boundary |
| --- | --- | --- |
| Manual export and import | A small, low-change app or a one-off move between environments | Frequent releases, several makers, enforced change control or proving which package deployed |
| Dataverse Git integration | Maker-heavy fusion teams on Azure DevOps or GitHub working in developer environments | Environments outside managed status where required, XML layouts or cross-tenant use; deployment and promotion still need pipelines |
| Power Platform Pipelines | In-product deployment of one solution into managed targets where validation, host-side retention and optional delegated approvals matter | Multiple solutions or table data in one release, mandatory non-managed targets, cross-tenant delivery or deeper branch review |
| Custom Azure DevOps or GitHub pipelines | Teams with CI/CD skills needing a topology, several solutions, data and assets that in-product tools don't cover | Teams with no platform-engineering capacity to own pipeline code, pinning, tokens and retries |
| ALM4Dataverse | Teams on Azure DevOps or GitHub that want configuration-driven multi-solution releases with provider approvals and no managed-environment requirement | Maker-only in-product deployment, immediate cross-tenant support, or teams that never want to maintain configuration and shared-code upgrades |

The trade-off is always **control versus operating cost**. More control over topology, solution boundaries and promotion means more setup, identities and review work. Keep environment and solution design simple enough that your team can actually operate it.

## References and custom-pipeline building blocks

### Pipelines, Git integration, provider automation and branching

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - host and stage model, single development environment, managed targets, solution limits, region and tenant constraints, approvals and redeployment.
- [Set up pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) and [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) - configuration steps and host details.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) - deployment visibility, retries and managed environment enforcement for pipeline targets.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) and [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) - delegated deployment identities and gated extensions.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) - region settings and artefact redeployment.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - source-control integration scope, object format and code-first considerations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform CLI admin command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) - automation commands for solutions and environment administration.
- [Solution Packager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - packing and unpacking solution source.
- [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branching and protection references.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - status of the deprecated accelerator.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Core principles for trustworthy delivery](core-principles.md)
- [Environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Branching strategies and environments](branching-strategies.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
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
