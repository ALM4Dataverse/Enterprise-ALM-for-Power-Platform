---
description: "How to choose Azure DevOps or GitHub for enterprise ALM4Dataverse delivery, including the free versus paid runner, approval and storage limits."
---

# Choosing Azure DevOps or GitHub for ALM4Dataverse

Both platforms offer mature Git workflows, pull requests, branch protections, CI runners, environments and secret stores. ALM4Dataverse runs the same core automation on either.

The choice should follow existing platform investment, licence position, tenant boundary and the practical limits of the plan you will pay for. It should not follow a feature checklist. Focus on the free versus paid limits that change an enterprise ALM design.

## What the platform decides

Azure DevOps and GitHub supply repository hosting, review controls, deployment environments, runners, secret stores, artefact storage and billing.

They do not supply the Power Platform ALM layer. Source layout, build-once numbering, dependency ordering, deployment settings, target connections, data, assets, hooks, checks and release evidence come from ALM4Dataverse or from extensions your team builds.

That is why platform choice should not be mixed up with the choice of ALM approach. Choose Azure DevOps or GitHub to fit the organisation, then configure ALM4Dataverse for it.

The [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) keep the current detailed allowances and advertised prices. The constraints below are the ones that most often change an ALM4Dataverse design.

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

The pricing figures above summarise advertised prices at the time of writing. They are not a quote. Check the [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/), [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) before committing a budget. Dataverse, Power Platform and service-account licences are separate from platform plans, and ALM4Dataverse does not require Managed Environments for target deployment.

## Free versus paid limits that change ALM designs

**Job duration is not the same as monthly minutes.** Azure DevOps's free private-project tier allows 1,800 minutes a month, but no single job may run longer than 60 minutes. A validation or deployment that waits on a long Dataverse import can therefore fail while plenty of monthly minutes remain.

Paying for one hosted parallel job lifts the per-job ceiling to 6 hours and removes the monthly cap; a secured self-hosted agent is the other option. Dataverse imports can continue after a job times out, so inspect solution history before retrying. GitHub's hosted ceiling is 6 hours on every plan, but its monthly minutes and storage allowances differ sharply by plan.

**Approval evidence depends on the GitHub plan.** Azure DevOps includes environment approvals and checks without a separate premium approval plan. GitHub Free private repositories do not include private environments, and independent required-reviewer rules on private environments generally need Enterprise Cloud.

ALM4Dataverse supports `environment-approval` where the plan provides it and manual stage ordering otherwise. Manual ordering records promotion order, not an independent approval. If separation of duties is a requirement, price Enterprise Cloud or design an external approval gate. Do not treat a team plan as sufficient.

**Allowances are shared and consumable.** Free minutes and storage are shared across the organisation or billing account, not granted per repository, pipeline or user. Failed runs and retries consume minutes, and build validation, tests and multiple solution imports add up.

GitHub storage is shared between Actions artefacts and Packages, so a short retention policy is both a cost and a security control. Azure DevOps Pipeline Artifacts do not incur Azure Artifacts package-feed storage charges, but retention policies still apply.

**Self-hosting moves cost to operations.** Self-hosted agents can solve the 60-minute Azure DevOps cap and long GitHub runs, and Azure includes one free self-hosted parallel job with unlimited minutes. They also bring patching, isolation, workspace cleanup, credential persistence and network-access responsibilities. The supplied ALM4Dataverse jobs request a 360-minute timeout, which still applies on self-hosted runners unless you change it.

**Public repositories are not a free tier for enterprise delivery.** Hosted GitHub runners are free for public repositories, but solution source, environment configuration, exported records, logs and hook output can contain confidential business information. Do not trade confidentiality for CI minutes. Budget for private-repository allowances.

**Tenant and licensing boundaries stay.** Azure DevOps setup expects the setup account, organisation and Dataverse environments to share an Entra tenant, with other clouds available through cloud selection. GitHub setup does not have that organisation coupling but still needs scoped Entra application identities and the right environment protection. Neither platform changes Power Platform, Dataverse or service-account licensing.

## Choosing between them

- Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor for boards, repos and pipelines. Watch the free 60-minute hosted-job limit if your imports or validation runs are long.
- Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and reusable workflows, or needs OIDC federation. Private repositories need a plan with environments, and independent required-reviewer approvals generally need Enterprise Cloud.
- **Do not migrate source control just to adopt a framework.** Migration carries cost in history, policies, integrations, identities and retraining. If a plan limit blocks the release process, compare a plan upgrade, a paid parallel job or a self-hosted runner with the cost of moving between Azure DevOps and GitHub.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports both Azure DevOps and GitHub with the same thin repository and shared implementation. Choose Azure DevOps or GitHub at the start of guided setup; the choice is recorded in `alm-config.psd1`, and after that every feature works the same way, with values stored in that platform's environments and variable groups.

To configure this, select the platform during guided setup or change the platform setting in `alm-config.psd1`. Decide on plan reality: hosted job limits, enforced reviewers, runner minutes and storage decide which approval mode is honest. Pin actions and tasks either way, and grant `id-token: write` only where federation is used. For more information see [platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/).

## Implementing this in your own Azure DevOps or GitHub pipelines

The pipelines differ less than the plans behind them. Both run the same build-and-deploy shape. What changes is which controls you can enforce without buying more plan.

```yaml
# GitHub Actions — environment protection decides deployability
jobs:
  deploy-prod:
    environment: PROD   # required reviewers and wait timers are plan-dependent settings
    runs-on: windows-latest
    steps:
      - uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
        with:
          environment-url: ${{ vars.DATAVERSE_URL }}
          solution-file: ./out/ContosoCore.zip
```

On Azure DevOps the same job is a `deployment` job whose `environment: PROD` carries the approvals and checks. Approvals are included in most plans, but the free hosted job cap of 60 minutes is the limit to watch: a long import or a validation build that deploys a baseline and a candidate can outgrow it.

On GitHub, hosted jobs run for hours on every plan, but enforced private-repository reviewers generally need a paid plan. Without them, manual dispatch ordering records sequence, not independent approval. Choose on those constraints and your existing investment, because the Power Platform steps are nearly identical either way.

## References and implementation resources

- [ALM4Dataverse platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) - advertised plan allowances, hosted-job time limits, paid capacity, seat and storage costs.
- [ALM4Dataverse FAQ: Should I use Azure DevOps or GitHub?](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) - platform-fit summary.
- [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/) - approval and setup constraints by platform.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) - current official prices.
- [Concurrent jobs and licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [Actions limits](https://docs.github.com/en/actions/reference/limits) and [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) - hosted, self-hosted, minute and storage rules.
- [Azure DevOps quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/) and [GitHub Actions quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/) - ALM4Dataverse setup for each platform.
- [ALM4Dataverse authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [usage limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - identity choices and boundaries.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - platform and community tools involved.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Tools and building blocks](tools-and-building-blocks.md)
