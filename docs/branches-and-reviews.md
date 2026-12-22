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

## Who reviews the check itself?

A pull request changes both the notification plug-in and the workflow that tests it. The build is green. Did the tests pass, or did the change stop running them?

Have the platform team review the workflow diff, including filters, permissions and shared template references. Ask the application reviewer to confirm the expected test actually ran against this commit. Require fresh review after substantive changes. Keep the production credentials and the rules for using them outside the proposed workflow's control.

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

Review the exceptions as well as the standard. Sample a repository with a local workflow, one using a shared template and one still on an older version. Can each team show who may change the release logic and whether a rejected check actually prevents a merge? See [scaling across repositories](scaling-across-repositories.md).

![Release protection path from feature branch through pull-request checks and reviewers, protected branch, build once, then environment gate and deployment](assets/diagrams/review-and-protection-gates.svg)

*Figure 1. Source review protects merges; environment approvals and protection rules separately gate deployment. Privileged files need specialist review.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse keeps branch and review controls clear by generating the pipeline and workflow files that run your releases. After guided setup writes `alm-config.psd1` and those generated files, protect release branches, require reviews and build status checks, and attach approvals or locks to deployment environments in Azure DevOps or GitHub.

Review generated files, hooks and shared-reference changes like application code; where a plan cannot enforce reviewers, ordered manual gates record sequence without independent approval. The same applies to AI-assisted pull requests: review the source diff, and keep specialist owners on privileged files.

To configure this, set repository intent in `alm-config.psd1` through guided setup and apply protection in Azure DevOps or GitHub. For more information see [branching and promotion models](branching-and-promotion-models.md) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps, add required build validation to the Azure Repos branch and automatically include required reviewers for changes to pipeline paths. In GitHub, define owners for workflow files and the ownership file itself, then require code-owner review and status checks in the branch ruleset. Check bypass permissions. Test with a change that edits both the check and the code it covers.

See [Azure Repos pull-request triggers and branch policies](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines).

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

- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Securing the release supply chain](release-supply-chain.md)
- [Review and quality at agent speed](pro-code/review-and-quality.md)
