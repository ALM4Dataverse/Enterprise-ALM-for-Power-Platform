---
description: "How to protect Power Platform release branches with reviews, approvals and secrets hygiene, choose Azure DevOps or GitHub, and plan a repository."
---

# Power Platform branches, reviews, and repository hygiene

A repository only protects your releases if the path into production is guarded. That means deciding which branches can deploy, who can merge into them, who can approve a release, and where credentials live. Get those right and review becomes a routine part of delivery. Leave them to good intentions and someone will eventually push straight to the branch that feeds production.

Branch controls, approvals, secrets hygiene, choosing between Azure DevOps and GitHub, and a checklist for a new repository are the practical controls. They also scale across many repositories without copying and maintaining a separate pipeline in each one. For what belongs in Git, how to lay out unpacked solution source, and the source-control choices behind it, see [structuring a Power Platform source repository](repository-structure.md).

## Branches, reviews, and protecting the release path

Release branches need configured controls. Decide which branches may trigger deployment and who may merge into them. A common model uses feature branches for isolated work and a protected integration or production branch whose commits are reviewed and built.

Teams in shared environments often export to `develop` and merge to `main` through a pull request; teams with isolated environments can export feature branches and merge through PRs. The [solutions and branching](solutions-and-branching.md) page explains how each model pairs branches with development environments and how changes merge; the [branching strategies guide](https://alm4dataverse.github.io/stable/usage/branching-strategies/) describes the models supported by ALM4Dataverse.

| Control | GitHub | Azure DevOps |
| --- | --- | --- |
| Protect release branches | Rulesets or protected branches with required reviews and status checks | Branch policies for reviewers, linked work items, comment resolution, build validation |
| Require specialist review | CODEOWNERS with "Require review from Code Owners" | Automatic reviewers with path filters or required reviewer groups |
| Gate merges on validation | Required status checks; merge queue | Build validation and external status checks |
| Protect deployment credentials | Environment rules, reviewers where supported, branch/tag policies | Environment approvals and checks, exclusive locks, variable-group permissions |
| Restrict privileged automation | Rulesets, CODEOWNERS on workflows, explicit workflow permissions | Branch policies and path-scoped reviewers for pipelines and templates |
| Restrict tags and releases | Tag rulesets or protection where supported | Repository tag and pipeline permissions |

Workflow files and templates are privileged code because they execute hooks and use deployment identities. Require review for `.github/workflows`, shared actions, `pipelines/`, hooks and `alm-config.psd1` as strictly as for app code. Confirm who can approve deployments: approvals and required reviewers are plan-dependent. On private GitHub repositories, plans below Enterprise Cloud may provide environments without required-reviewer approvals; ALM4Dataverse's manual gate-tag mode records order, not independent approval. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations).

### Reviewing AI-assisted changes

AI coding agents raise the number of pull requests a small team can produce, not the number of hours its reviewers have. Keep review focused on the change's intent, the actual diff, its tests and its blast radius rather than an assistant's summary. Account for reviewer capacity: if every generated change needs line-by-line correction, the queue becomes the bottleneck or reviewers start rubber-stamping. Use fast automated checks to take routine mistakes off people, keep specialist ownership for hooks, pipeline definitions and configuration, and pair on high-risk changes, especially for contributors new to pro-code. [Review and quality at agent speed](pro-code/review-and-quality.md) and [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) cover the team practices.

> [!IMPORTANT]
> **Workflow files and hooks are privileged code.** Anyone able to change them can influence
> what runs with deployment credentials. Protect workflow, pipeline, hook and configuration
> paths as strictly as application code.

## Secrets and repository hygiene

Treat secrets hygiene as a design property: credentials should never enter Git history, artefacts or review comments. GitHub and Azure DevOps provide secret stores, variable groups and workload identity options. The [GitHub secrets reference](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable-group reference](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) and [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) document ALM4Dataverse configuration and the difference between application identities and process-owner accounts.

- **Prefer workload identity federation or OIDC.** Federated credentials remove stored client secrets; where a secret is required, scope and rotate it on a schedule.
- **Separate identities by environment.** Use distinct application identities and users for production and non-production; don't reuse maker credentials in automation.
- **Treat fork pull requests as untrusted.** Don't expose secrets or deployment identities to workflows an untrusted PR can modify. Review environment reachability and service-connection authorisation.
- **Use platform safeguards.** Enable secret scanning and push protection, restrict who can change workflows, pipelines and tags, and pin third-party actions or tasks to reviewed versions.
- **Inspect exported content and plan for leaks.** Exported data, logs, hook output and Terraform plans can contain sensitive values. If a secret is committed, revoke or rotate it, remove it from use, and assess whether history rewriting is needed.

The [release supply chain page](release-supply-chain.md) covers pipeline supply-chain security, the [governance and operations page](governance-and-operations.md) covers identities, environments, data and access governance, and [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) covers deployment-time role and team changes.

## Choosing Azure DevOps or GitHub

Both platforms offer mature Git workflows, pull requests, branch protections, CI runners,
environments with plan differences, and ALM4Dataverse support. The [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) compare details, and [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) covers the full comparison of runner limits, approval behaviour, storage, self-hosted runners and tenant constraints.

Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor. ALM4Dataverse setup expects a shared Entra tenant, and free hosted jobs have a 60-minute limit.

Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and reusable workflows, or needs OIDC federation. Private repositories need a plan with environments, and independent required-reviewer approvals generally need GitHub Enterprise Cloud.

Do not migrate source control just to adopt a framework. Both platforms are supported by ALM4Dataverse, and migration carries cost in history, policies, integrations and identities.

## A repository decision checklist

Before creating or restructuring a repository, answer these questions with its owners:

1. **What is the unit of release?** One solution, several dependent solutions, or an app with data and infrastructure assets? Match repository boundaries to independent release and ownership.
2. **Who edits what, and where?** Do makers work in shared or isolated environments? Will source be committed by Git integration, pipeline EXPORT, or developer pull requests? These choices drive branch design.
3. **Which unpacked format will be used?** XML or YAML, and does every tool support it? Record the decision so solutions don't mix layouts accidentally.
4. **What must never be committed?** Secrets, environment values, build output, Terraform state, customer data and generated reports; add ignore rules and review habits.
5. **Who reviews privileged changes?** Name owners for solution source, pipeline configuration, workflow or pipeline files, hooks and shared automation.
6. **Which platform controls exist on the current plan?** Check branch protection, required reviewers, environments, runner minutes, storage retention and private repository limits.
7. **How will the repository survive a tooling change?** Keep standard Git history, documented identities and exportable packages so the team can change platforms or approaches without losing source.

The [environment topology page](environment-topology.md) covers environment layout and solution segmentation, and the [build process page](build-process.md) explains how ALM4Dataverse packages, tracks lineage and promotes releases.

> [!TIP]
> **Keep the exit path open.** Document the unpacked format, identities and artefact retention
> so the team can change platforms or frameworks without losing source history or
> deployable packages.

## Scaling controls across many repositories

Protecting one repository is manageable by hand. Protecting dozens of application repositories, each with a copied or bespoke pipeline, is not. Copies of workflow or pipeline definitions diverge as teams adapt them, so platform and plugin upgrades, action or task version bumps and security fixes have to be repeated and verified in every repository.

Review rules, approval gates, secret handling and deployment evidence drift as well. It becomes hard to show that the same controls apply everywhere, and scarce platform and security expertise goes on reviewing near-duplicates instead of improving the shared path.

ALM4Dataverse keeps each application repository thin. It holds `alm-config.psd1`, solution source under `solutions/`, its `assets/`, `data/` and `hooks/`, and small generated workflow and pipeline files pinned by `repository` and `ref` to one shared implementation. Branch policies and platform controls remain explicit at each repository, while the shared implementation is upgraded deliberately once and rolled out by updating pinned versions.

Ownership is deliberately split. Platform maintainers own the shared templates, scripts, actions and cross-repository security controls. Application teams own their configuration, solution source, data, assets, hooks and repository-level policies. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) explores this operating model in depth.

![Release protection path from feature branch through pull-request checks and reviewers, protected branch, build once, then environment gate and deployment](assets/diagrams/review-and-protection-gates.svg)

*Figure 1. Source review protects merges; environment approvals and protection rules separately gate deployment. Privileged files need specialist review.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse keeps branch and review controls clear by generating the pipeline and workflow files that run your releases. After guided setup writes `alm-config.psd1` and those generated files, protect release branches, require reviews and build status checks, and attach approvals or locks to deployment environments in Azure DevOps or GitHub.

Review generated files, hooks and shared-reference changes like application code; where a plan cannot enforce reviewers, ordered manual gates record sequence without independent approval. The same applies to AI-assisted pull requests: review the source diff, and keep specialist owners on privileged files.

To configure this, set repository intent in `alm-config.psd1` through guided setup and apply protection in Azure DevOps or GitHub. For more information see [branching and promotion models](branching-and-promotion-models.md) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Reviews and protection are platform configuration first, pipeline second. In your own pipelines, make the build a required check and protect the files that can change code execution.

```yaml
# GitHub Actions — a pull-request check that packs and checks the solution
on: [pull_request]
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - run: pac solution check --path ./out/ContosoCore.zip --outputDirectory ./reports
```

Mark that job as a required check in the branch ruleset. Azure DevOps uses a branch policy whose build validation runs the same pack and check steps.

Neither file creates the protection itself. Branch policies, CODEOWNERS coverage for workflows, hooks and configuration, and required reviewers are settings you apply and audit. On GitHub, push-triggered builds validate the pushed commit, not the pull-request merge result; add a separate pull-request workflow if you need merge-result validation.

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
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - platform fit, free versus paid limits and their impact on ALM4Dataverse.
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and control problems, and how thin application repositories with one shared implementation scale.
- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git, solution source formats, source-control choices, and repository structures.
- [Power Platform ALM principles and assessment](principles.md) - source of truth, review, ownership, and release control principles.
- [Power Platform environment roles and topology](environment-topology.md) - environment layout, solution segmentation, and separation of duties.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) - solution design, one branch per environment, branch models and merging changes.
- [Power Platform ALM approaches compared](approach-comparison.md) - fit, trade-offs, hybrid patterns, and exit paths for ALM4Dataverse and custom alternatives.
- [Building and validating a Power Platform release](build-process.md) - how source becomes an immutable package and how ALM4Dataverse builds and promotes releases.
- [Power Platform release supply chain security](release-supply-chain.md) - trust boundaries, supply-chain security and least-privilege deployment identities.
- [Power Platform ALM governance and operations](governance-and-operations.md) - identities, environments, data governance and operating models.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) - supported branch and environment patterns in ALM4Dataverse.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - platform-specific credential and target configuration references.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - boundaries the framework leaves to the team.
- [Platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/) - setup constraints by source-control platform.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on platforms, branch policies, repositories, and licensing.
