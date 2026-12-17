---
description: "How to protect Power Platform release branches with reviews, approvals and secrets hygiene, choose Azure DevOps or GitHub, and plan a repository."
---

# Power Platform branches, reviews, and repository hygiene

In my experience, a repository only protects your releases if the path into production is guarded. That means deciding which branches can deploy, who can merge into them, who can approve a release, and where credentials live. Get those right and review becomes a routine part of delivery. Leave them to good intentions and someone will eventually push straight to the branch that feeds production.

This page covers branch controls, approvals, secrets hygiene, choosing between Azure DevOps and GitHub, and a checklist for a new repository. For what belongs in Git and how to lay out unpacked solution source, see [structuring a Power Platform source repository](repository-structure.md); for the overview of approaches, see [source control and repository structure](source-control.md).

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

Both providers offer mature Git workflows, pull requests, branch protections, CI runners, environments with plan differences, and ALM4Dataverse support. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) compare details.

- Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor for boards, repos and pipelines. ALM4Dataverse setup expects the organisation and Dataverse environments to share an Entra tenant, and free private hosted jobs have a 60-minute limit.
- Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and reusable workflows, or uses public repositories where standard hosted runners are free. Private repositories need a plan with environments; independent required-reviewer approvals generally need GitHub Enterprise Cloud, and minutes and storage differ by plan.
- My advice: don't migrate source control just to adopt a framework. Both providers are supported by ALM4Dataverse and custom pipeline tools; migration carries cost in history, policies, integrations and identities. Current prices are at [Azure DevOps pricing](https://azure.microsoft.com/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing).

## A repository decision checklist

Before creating or restructuring a repository, answer these questions with its owners:

1. **What is the unit of release?** One solution, several dependent solutions, or an app with data and infrastructure assets? Match repository boundaries to independent release and ownership.
2. **Who edits what, and where?** Do makers work in shared or isolated environments? Will source be committed by Git integration, pipeline EXPORT, or developer pull requests? These choices drive branch design.
3. **Which unpacked format will be used?** XML or YAML, and does every tool support it? Record the decision so solutions don't mix layouts accidentally.
4. **What must never be committed?** Secrets, environment values, build output, Terraform state, customer data and generated reports; add ignore rules and review habits.
5. **Who reviews privileged changes?** Name owners for solution source, pipeline configuration, workflow or pipeline files, hooks and shared automation.
6. **Which platform controls exist on the current plan?** Check branch protection, required reviewers, environments, runner minutes, storage retention and private repository limits.
7. **How will the repository survive a tooling change?** Keep standard Git history, documented identities and exportable packages so the team can change providers or approaches without losing source.

The [environment and solutions page](environments-and-solutions.md) covers topology and solution segmentation, the [build and artefacts page](build-and-artifacts.md) explains packaging and lineage, and the [implementation tabs](build-process.md#implementation-by-approach) on the build chapter show the commands, tasks and actions for each route.

> [!TIP]
> **Keep the exit path open.** Document the unpacked format, identities and artefact retention
> so the team can change providers or frameworks without losing source history or
> deployable packages.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse works alongside the branch policies and environment controls of whichever provider you use, rather than replacing them. EXPORT writes solution source and increments versions into an application branch. Branches map to development targets by convention, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`, with credentials and target settings configured per branch in advance, and setup supports the main-only, main and develop, and feature-branch patterns in [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

    Approvals use provider environment controls; Git tags and release records preserve deployment history; optional Solution Checker analysis and deployment validation add checks before promotion. Setup and APPLY-CONFIG generate workflow or pipeline files from `alm-config.psd1`, and shared automation is pinned explicitly through `repository` and `ref`. GitHub can use the public shared repository directly or a fork; Azure DevOps setup imports a copy. Credentials, connection IDs, environment-variable values and process owners stay in GitHub environments and secrets or Azure DevOps service connections, variable groups and environments.

    ALM4Dataverse doesn't replace branch policies, testing or backups. Configure reviewers and status checks in Azure DevOps branch policies or GitHub rulesets, and remember that the manual gate-tag mode records order, not independent approval. Azure DevOps setup expects the organisation and Dataverse environments to share an Entra tenant, and required-reviewer approvals depend on your GitHub plan. See [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations), and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Configure **Branch policies** on `main`: require a minimum number of reviewers, optional **Check for linked work items**, comment resolution, and **Build validation** pointing at your pull-request validation pipeline. Set **Automatically included reviewers** for path owners, limit **Bypass policies** permissions, and protect tags with tag permissions. Give the pipeline identity read-only repository access except for the export job that pushes source.

    Use `trigger: none` and `pr: none` where a template is included by another pipeline, and define `pr:` triggers for validation. Service connections and variable groups should be authorised per pipeline rather than open to every pipeline in the project. Review changes to pipeline YAML and reusable templates with the same code-owner policy as application code.

=== "Custom GitHub Actions workflow"

    Use a **ruleset** or protected branch for `main` requiring pull requests, at least one approving review, CODEOWNERS review for pipeline and template paths, required status checks, stale-approval dismissal and no force pushes or deletions. Block direct pushes and don't give Actions or a personal account bypass.

    Validate pull requests with a dedicated workflow using `on: pull_request`, with read-only `contents` permission and no access to environment secrets. Put deployment secrets only on protected environments. Pin third-party actions to full commit SHAs and keep `GITHUB_TOKEN` permissions job-scoped. Configure tag protection or a release ruleset for release tags, and review changes to `.github/workflows` and shared workflow files through CODEOWNERS.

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

- [Power Platform source control and repository structure](source-control.md) - source-control approaches, fit and operating cost.
- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git, solution source formats, and repository structures.
- [Power Platform ALM principles and best practices](principles.md) - source of truth, review, ownership, and release control principles.
- [Core principles for trustworthy delivery](core-principles.md) - the eleven principles, anti-patterns and ownership.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) - environment topology, solution segmentation, and branch models.
- [Branching strategies and environments](branching-strategies.md) - one branch per environment, branch models and merging changes.
- [Power Platform ALM approaches compared](approaches.md) - fit, trade-offs, hybrid patterns, and exit paths across manual, built-in, custom, and framework approaches.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) - how source becomes an immutable package.
- [Power Platform ALM security, governance, and operations](security-governance.md) - trust boundaries, supply-chain security and access governance.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) - supported branch and environment patterns in ALM4Dataverse.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - provider-specific credential and target configuration references.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - boundaries the framework leaves to the team.
- [Provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) - setup constraints by source-control provider.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on providers, branch policies, repositories, and licensing.
