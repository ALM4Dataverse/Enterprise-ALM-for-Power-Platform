---
description: "How to protect Power Platform release branches with reviews, approvals and secrets hygiene, choose Azure DevOps or GitHub, and plan a repository."
---

# Power Platform branches, reviews, and repository hygiene

In my experience, a repository only protects your releases if the path into production is guarded. That means deciding which branches can deploy, who can merge into them, who can approve a release, and where credentials live. Get those right and review becomes a routine part of delivery. Leave them to good intentions and someone will eventually push straight to the branch that feeds production.

This page covers branch controls, approvals, secrets hygiene, choosing between Azure DevOps and GitHub, and a checklist for a new repository, with implementation guidance for ALM4Dataverse, the book's primary enterprise implementation route, and a capability and extension comparison for custom Azure DevOps pipelines and GitHub Actions workflows. It also explains how those controls scale across many repositories without copying and maintaining a separate pipeline in each one. For what belongs in Git and how to lay out unpacked solution source, see [structuring a Power Platform source repository](repository-structure.md); for the overview of approaches, see [source control and repository structure](source-control.md).

## Branches, reviews, and protecting the release path

Release branches need configured controls. Decide which branches may trigger deployment and who may merge into them. A common model uses feature branches for isolated work and a protected integration or production branch whose commits are reviewed and built. Teams in shared environments often export to `develop` and merge to `main` through a pull request; teams with isolated environments can export feature branches and merge through PRs. The [branching strategies and environments](branching-strategies.md) page explains how each model pairs branches with development environments and how changes merge; the [branching strategies guide](https://alm4dataverse.github.io/stable/usage/branching-strategies/) describes the models supported by ALM4Dataverse.

| Control | GitHub | Azure DevOps |
| --- | --- | --- |
| Protect release branches | Rulesets or protected branches with required reviews and status checks | Branch policies for reviewers, linked work items, comment resolution, build validation |
| Require specialist review | CODEOWNERS with "Require review from Code Owners" | Automatic reviewers with path filters or required reviewer groups |
| Gate merges on validation | Required status checks; merge queue | Build validation and external status checks |
| Protect deployment credentials | Environment rules, reviewers where supported, branch/tag policies | Environment approvals and checks, exclusive locks, variable-group permissions |
| Restrict privileged automation | Rulesets, CODEOWNERS on workflows, explicit workflow permissions | Branch policies and path-scoped reviewers for pipelines and templates |
| Restrict tags and releases | Tag rulesets or protection where supported | Repository tag and pipeline permissions |

Workflow files and templates are privileged code because they execute hooks and use deployment identities. Require review for `.github/workflows`, shared actions, `pipelines/`, hooks and `alm-config.psd1` as strictly as for app code. Confirm who can approve deployments: approvals and required reviewers are plan-dependent. On private GitHub repositories, plans below Enterprise Cloud may provide environments without required-reviewer approvals; ALM4Dataverse's manual gate-tag mode records order, not independent approval. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations).

> [!IMPORTANT]
> **Workflow files and hooks are privileged code.** Anyone able to change them can influence
> what runs with deployment credentials. Protect workflow, pipeline, hook and configuration
> paths as strictly as application code.

## Secrets and repository hygiene

Treat secrets hygiene as a design property: credentials should never enter Git history, artefacts or review comments. GitHub and Azure DevOps provide secret stores, variable groups and workload identity options. The [GitHub secrets reference](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable-group reference](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) and [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) document ALM4Dataverse configuration and the difference between application identities and process-owner accounts.

- **Prefer workload identity federation or OIDC.** Federated credentials remove stored client secrets; where a secret is required, scope and rotate it on a schedule.
- **Separate identities by environment.** Use distinct application identities and users for production and non-production; don't reuse maker credentials in automation.
- **Treat fork pull requests as untrusted.** Don't expose secrets or deployment identities to workflows an untrusted PR can modify. Review environment reachability and service-connection authorisation.
- **Use provider safeguards.** Enable secret scanning and push protection, restrict who can change workflows, pipelines and tags, and pin third-party actions or tasks to reviewed versions.
- **Inspect exported content and plan for leaks.** Exported data, logs, hook output and Terraform plans can contain sensitive values. If a secret is committed, revoke or rotate it, remove it from use, and assess whether history rewriting is needed.

The [security and governance page](security-governance.md) covers pipeline supply-chain security and access governance, and [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) covers deployment-time role and team changes.

## Choosing Azure DevOps or GitHub

Both providers offer mature Git workflows, pull requests, branch protections, CI runners,
environments with plan differences, and ALM4Dataverse support. The [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) compare details. The full comparison of free and paid runner limits, approval behaviour, storage, self-hosted runners and tenant constraints is in [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md).

- Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor for boards, repos and pipelines. ALM4Dataverse setup expects the organisation and Dataverse environments to share an Entra tenant, and free private hosted jobs have a 60-minute limit.
- Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and reusable workflows, or needs OIDC federation. Private repositories need a plan with environments; independent required-reviewer approvals generally need GitHub Enterprise Cloud, and minutes and storage differ by plan.
- My advice: don't migrate source control just to adopt a framework. Both providers are supported by ALM4Dataverse; migration carries cost in history, policies, integrations and identities. Prices change, so check the official [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing).

## A repository decision checklist

Before creating or restructuring a repository, answer these questions with its owners:

1. **What is the unit of release?** One solution, several dependent solutions, or an app with data and infrastructure assets? Match repository boundaries to independent release and ownership.
2. **Who edits what, and where?** Do makers work in shared or isolated environments? Will source be committed by Git integration, pipeline EXPORT, or developer pull requests? These choices drive branch design.
3. **Which unpacked format will be used?** XML or YAML, and does every tool support it? Record the decision so solutions don't mix layouts accidentally.
4. **What must never be committed?** Secrets, environment values, build output, Terraform state, customer data and generated reports; add ignore rules and review habits.
5. **Who reviews privileged changes?** Name owners for solution source, pipeline configuration, workflow or pipeline files, hooks and shared automation.
6. **Which platform controls exist on the current plan?** Check branch protection, required reviewers, environments, runner minutes, storage retention and private repository limits.
7. **How will the repository survive a tooling change?** Keep standard Git history, documented identities and exportable packages so the team can change providers or approaches without losing source.

The [environment and solutions page](environments-and-solutions.md) covers topology and solution segmentation, the [build and artefacts page](build-and-artifacts.md) explains packaging and lineage, and the [build chapter](build-process.md) shows how ALM4Dataverse builds and promotes releases.

> [!TIP]
> **Keep the exit path open.** Document the unpacked format, identities and artefact retention
> so the team can change providers or frameworks without losing source history or
> deployable packages.

## Scaling controls across many repositories

Protecting one repository is manageable by hand; protecting dozens of application repositories with a copied or bespoke pipeline in each is not. Copies of workflow or pipeline definitions diverge as teams adapt them, so provider and plugin upgrades, action or task version bumps and security fixes must be repeated and verified in every repository. Review rules, approval gates, secret handling and deployment evidence also drift, making it hard to show that the same controls apply everywhere, while scarce platform and security expertise is spent reviewing near-duplicates instead of improving the shared path.

ALM4Dataverse keeps each application repository thin, holding `alm-config.psd1`, solution source under `solutions/`, its `assets/`, `data/` and `hooks/`, and small generated callers pinned by `repository` and `ref` to one shared implementation. Branch policies and provider controls remain explicit at each repository, while the shared implementation is upgraded deliberately once and rolled out by updating pinned versions. Ownership is deliberately split: platform and shared maintainers own the shared templates, scripts, actions and cross-repository security controls, while application teams own their configuration, solution source, data, assets, hooks and repository-level policies. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) explores this operating model in depth.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). ALM4Dataverse works alongside provider branch policies and environment controls rather than replacing them. EXPORT writes solution source and increments versions into an application branch; branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, and setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

Approvals use provider environment controls, Git tags and release records preserve deployment history, and optional Solution Checker analysis and deployment validation add checks before promotion. Review generated callers and shared-version updates in `alm-config.psd1` like application code. The manual gate-tag mode records order, not independent approval, required-reviewer approvals depend on your GitHub plan, and Azure DevOps setup expects the organisation and Dataverse environments to share an Entra tenant. See [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the book's primary enterprise implementation route. The custom routes below are compared on the review, approval and repository-control capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure DevOps provides branch policies for reviewers, linked work items, comment resolution and Build validation; automatically included reviewers with path filters; bypass-policy permissions; tag protection; environment approvals, Branch control checks and exclusive locks; variable groups and service connections; and reusable YAML templates. To match ALM4Dataverse, a custom pipeline would have to design and maintain least-privilege pipeline identities, pull-request validation that runs without deployment credentials, branch control checks on protected environments, path-scoped review for pipeline YAML and shared templates, tag and release permissions, and a way to record approval and deployment evidence that stays consistent across repositories.

### Custom GitHub Actions workflow

GitHub provides rulesets or protected branches with required pull requests, approving reviews, CODEOWNERS, required status checks, stale-approval dismissal and force-push or deletion blocks; deployment branch policies and required reviewers on environments; tag rulesets; secret scanning and push protection; and job-scoped `GITHUB_TOKEN` permissions. To match ALM4Dataverse, a custom workflow would have to design and maintain dedicated pull-request validation workflows without environment secrets, branch and tag protection for release environments, CODEOWNERS coverage for workflow and shared-workflow paths, least-privilege permissions, and approval and deployment evidence where the plan supports required reviewers; where it doesn't, a recorded gate must not be presented as independent approval, and the team still owns keeping these controls consistent across repositories.

## References and implementation resources

### GitHub controls and security

- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) - branch protection, required reviews, and status checks.
- [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) - CODEOWNERS syntax and review routing.
- [Secrets](https://docs.github.com/en/actions/concepts/security/secrets), [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect), and [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) - secret storage, federated credentials, and workflow hardening.
- [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - environment protection rules, required reviewers, and deployment policies.
- [Reusing workflow configurations](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations) - reusable workflows and composite actions for shared automation.
- [Actions limits](https://docs.github.com/en/actions/reference/limits) and [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) - runtime, storage, and billing constraints.
- [Secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) and [Push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection) - preventative controls for committed credentials.

### Azure DevOps controls and security

- [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) - reviewers, build validation, status checks, and merge policies.
- [Variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints?view=azure-devops), and [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops) - protected pipeline configuration.
- [Approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - environment approvals, branch control, and exclusive locks.
- [Pipeline security overview](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Secrets in pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) - threat model and secret handling.
- [Templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops) - reusable stages, jobs, and steps for shared automation.
- [Concurrent jobs and licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) - hosted and self-hosted parallel job limits.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) - current plan and usage prices.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider fit, free versus paid limits and their impact on ALM4Dataverse.
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and control problems, and how thin application repositories with one shared implementation scale.
- [Power Platform source control and repository structure](source-control.md) - source-control approaches, fit and operating cost.
- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git, solution source formats, and repository structures.
- [Power Platform ALM principles and assessment](principles.md) - source of truth, review, ownership, and release control principles.
- [Core principles for trustworthy delivery](core-principles.md) - the eleven principles, anti-patterns and ownership.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) - environment topology, solution segmentation, and branch models.
- [Branching strategies and environments](branching-strategies.md) - one branch per environment, branch models and merging changes.
- [Power Platform ALM approaches](approaches.md) - fit, trade-offs, hybrid patterns, and exit paths for ALM4Dataverse and custom alternatives.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) - how source becomes an immutable package.
- [Power Platform ALM security, governance, and operations](security-governance.md) - trust boundaries, supply-chain security and access governance.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) - supported branch and environment patterns in ALM4Dataverse.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - provider-specific credential and target configuration references.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - boundaries the framework leaves to the team.
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) - setup constraints by source-control provider.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on providers, branch policies, repositories, and licensing.
