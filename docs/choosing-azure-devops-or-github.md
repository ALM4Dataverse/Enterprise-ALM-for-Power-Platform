---
description: "Compare the Azure DevOps and GitHub plan limits that change a Power Platform ALM design: approvals, job duration, capacity, storage and tenant boundaries."
---

# Azure DevOps or GitHub?

Both platforms offer mature Git workflows, pull requests, branch protections, CI runners, environments and secret stores. ALM4Dataverse runs the same core automation on either.

The choice should follow existing platform investment, licence position, tenant boundary and the practical limits of the plan you will pay for. It should not follow a feature checklist. Focus on the free versus paid limits that change an enterprise ALM design.

## What the platform decides

Azure DevOps and GitHub supply repository hosting, review controls, deployment environments, runners, secret stores, artefact storage and billing.

They do not supply the Power Platform ALM layer. Source layout, build-once numbering, dependency ordering, deployment settings, target connections, data, assets, hooks, checks and release evidence come from ALM4Dataverse or from extensions your team builds.

## What differs in practice

| Decision | Azure DevOps | GitHub | Impact on ALM4Dataverse |
| --- | --- | --- | --- |
| Private deployment approvals | Environment approvals and checks are available without a separate premium approval plan | Private environments are not available on Free; Pro and Team add private environments, but required-reviewer rules and wait timers generally need Enterprise Cloud | On a GitHub plan without enforced reviewers, manual stage ordering is used, which records stage order, not independent approval. Budget for an approver-capable plan or a separate gated process if separation of duties matters |
| Free hosted job duration | **60 minutes** per job on the free private-project hosted tier, even with unused monthly minutes | **6 hours** per hosted job on any plan, including public repositories | A long import, upgrade or BUILD validation that deploys a baseline and candidate can exceed Azure DevOps's free 60-minute ceiling. Buy a paid parallel job or use a self-hosted agent |
| Free monthly capacity | **1 concurrent hosted job** and **1,800 minutes/month** for private projects; the first **5 Basic users** are free | **2,000 minutes/month** of standard Linux minutes and **500 MB** shared Actions/Packages storage on Free; private repositories have a limited feature set | Allowances are shared across the organisation or billing account, not granted per repository or pipeline. Retries and failed runs consume minutes; retention settings control storage |
| Paid capacity and seats | Basic is about $6/user/month after the first five users; a paid hosted parallel job is about $40/month with unlimited monthly minutes and a 6-hour job cap | Team is about $4/user/month with 3,000 minutes and 2 GB storage; Enterprise Cloud starts around $21/user/month with 50,000 minutes and 50 GB; extra Linux minutes cost about $0.006/minute and storage about $0.25/GB/month | Price the whole organisation, not one pipeline: seats, parallel jobs or extra minutes, artefact storage and any self-hosted machines all count. Paid GitHub seats do not automatically give independent deployment approvals |
| Self-hosted runners | One free self-hosted parallel job with unlimited minutes; extra slots about $15/month each | Self-hosted jobs can run up to 5 days and runner execution is not charged | Both require you to patch, isolate and secure the machines. Self-hosting does not unlock GitHub's private approval features, and the supplied 360-minute job timeout still applies unless you change it |
| Public repositories | Azure DevOps no longer allows new public projects; existing public projects are due to become private in 2027 | Standard GitHub-hosted runners are free for public repositories; larger runners are billable | Do not make an application repository public just for free CI. Solution source, target configuration and exported records may contain confidential business information. Plan on private-project allowances |
| Tenant and setup boundary | ALM4Dataverse setup expects the setup account, Azure DevOps organisation and Dataverse environments in the same Entra tenant, with other clouds available through cloud selection | GitHub setup uses repositories, environments and Entra application credentials without the same Azure DevOps organisation coupling | Check [platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/) for cross-tenant or cross-cloud designs before choosing a platform. Neither platform changes your Power Platform licensing |
| Authentication in the generated workflow and pipeline files | The Azure DevOps extension supports workload identity federation (WIF) and client secret; Build Tools task mode supports client secret only | Generated workflows support OIDC or an application secret according to the setup choice; Microsoft's Power Platform Actions currently use `app-id` and `client-secret` | Review the generated authentication pattern and plan secret rotation or federation support with your security team. The platform choice affects which identity flow is practical |

Pricing and private-repository approval limits checked in December 2026. The figures above are indicative US prices. They are not a quote. Check the [platform pricing and runner limits](https://alm4dataverse.github.io/stable/setup/platform-pricing-and-limits/), [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) before committing a budget. Dataverse, Power Platform and service-account licences are separate from platform plans, and ALM4Dataverse does not require Managed Environments for target deployment.

## The two limits people miss

**Job duration is not the same as monthly minutes.** Azure DevOps's free private-project tier allows 1,800 minutes a month, but no single job may run longer than 60 minutes. A validation or deployment that waits on a long Dataverse import can therefore fail while plenty of monthly minutes remain.

**Approval evidence depends on the GitHub plan.** Azure DevOps includes environment approvals and checks without a separate premium approval plan. GitHub Free private repositories do not include private environments, and independent required-reviewer rules on private environments generally need Enterprise Cloud.

ALM4Dataverse supports `environment-approval` where the plan provides it and manual stage ordering otherwise. Manual ordering records promotion order, not an independent approval. If separation of duties is a requirement, price Enterprise Cloud or design an external approval gate. Do not treat a team plan as sufficient.

## Choosing between them

- Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor for boards, repos and pipelines. Watch the free 60-minute hosted-job limit if your imports or validation runs are long.
- Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and reusable workflows, or needs OIDC federation. Private repositories need a plan with environments, and independent required-reviewer approvals generally need Enterprise Cloud.
- **Do not migrate source control just to adopt a framework.** Migration carries cost in history, policies, integrations, identities and retraining. If a plan limit blocks the release process, compare a plan upgrade, a paid parallel job or a self-hosted runner with the cost of moving between Azure DevOps and GitHub.

Before you commit, time a representative upgrade on the agents you intend to use, and check the single-job limit as well as the monthly minutes. On GitHub, prove on the intended plan that a *different* person has to approve a production job.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Compare current prices, approvals and limits](https://alm4dataverse.github.io/stable/setup/platform-pricing-and-limits/). Solutions and configuration work on both, but values, identities, approvals and history don't move across for you.

## References and implementation resources

- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) - current official prices.
- [Concurrent jobs and licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) - hosted, self-hosted, minute and storage rules.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules, required reviewers, wait timers, branch or tag policies, and setup prerequisites.

## Related reading

- [Approaches compared](approach-comparison.md): a separate decision from the platform.
- [Approvals and promotion](approvals-and-promotion.md): what a real gate needs.
- [Identities and access](deployment-identities.md): authentication on each platform.
