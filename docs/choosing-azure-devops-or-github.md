---
description: "How to choose Azure DevOps or GitHub for enterprise ALM4Dataverse delivery, including the free versus paid runner, approval and storage limits."
---

# Choosing Azure DevOps or GitHub for ALM4Dataverse

Both providers offer mature Git workflows, pull requests, branch protections, CI runners,
environments and secrets stores, and ALM4Dataverse runs the same core automation on either.
The choice should therefore follow existing provider investment, licence position, tenant
boundary and the practical limits of the plan you are prepared to pay for, not a feature
checklist. This page explains those differences, especially the free versus paid limits
that change an enterprise ALM design, and how they affect ALM4Dataverse.

## What the provider decides

Azure DevOps and GitHub supply repository hosting, review controls, deployment
environments, runners, secret stores, artefact storage and billing. They don't supply the
Power Platform ALM layer: source layout, build-once numbering, dependency ordering,
deployment settings, target connections, data, assets, hooks, checks and release
evidence all come from ALM4Dataverse or from extensions your team builds. That's why the
provider choice should not be mixed up with the choice of ALM approach. Choose the
provider that fits the organisation, then configure ALM4Dataverse for it.

The [ALM4Dataverse FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github)
and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
keep the current detailed allowances and advertised prices. The constraints below are the
ones that most often change an ALM4Dataverse design.

## What differs in practice

| Decision | Azure DevOps | GitHub | Impact on ALM4Dataverse |
| --- | --- | --- | --- |
| Private deployment approvals | Environment approvals and checks are available without a separate premium approval plan | Private environments are not available on Free; Pro and Team add private environments, but required-reviewer rules and wait timers generally need Enterprise Cloud | On a GitHub plan without enforced reviewers, ALM4Dataverse's `manual-gate-tag` mode records stage order, not independent approval. Budget for an approver-capable plan or a separate gated process if separation of duties matters |
| Free hosted job duration | **60 minutes** per job on the free private-project hosted tier, even with unused monthly minutes | **6 hours** per hosted job on any plan, including public repositories | A long import, upgrade or BUILD validation that deploys a baseline and candidate can exceed Azure DevOps's free 60-minute ceiling. Buy a paid parallel job or use a self-hosted agent |
| Free monthly capacity | **1 concurrent hosted job** and **1,800 minutes/month** for private projects; the first **5 Basic users** are free | **2,000 minutes/month** of standard Linux minutes and **500 MB** shared Actions/Packages storage on Free; private repositories have a limited feature set | Allowances are shared across the organisation or billing account, not granted per repository or pipeline. Retries and failed runs consume minutes; retention settings control storage |
| Paid capacity and seats | Basic is about $6/user/month after the first five users; a paid hosted parallel job is about $40/month with unlimited monthly minutes and a 6-hour job cap | Team is about $4/user/month with 3,000 minutes and 2 GB storage; Enterprise Cloud starts around $21/user/month with 50,000 minutes and 50 GB; extra Linux minutes cost about $0.006/minute and storage about $0.25/GB/month | Price the whole organisation, not one pipeline: seats, parallel jobs or extra minutes, artefact storage and any self-hosted machines all count. Paid GitHub seats do not automatically give independent deployment approvals |
| Self-hosted runners | One free self-hosted parallel job with unlimited minutes; extra slots about $15/month each | Self-hosted jobs can run up to 5 days and runner execution isn't charged | Both require you to patch, isolate and secure the machines. Self-hosting doesn't unlock GitHub's private approval features, and the supplied 360-minute job timeout still applies unless you change it |
| Public repositories | Azure DevOps no longer allows new public projects; existing public projects are due to become private in 2027 | Standard GitHub-hosted runners are free for public repositories; larger runners are billable | Don't make an application repository public just for free CI. Solution source, target configuration and exported records may contain confidential business information. Plan on private-project allowances |
| Tenant and setup boundary | ALM4Dataverse setup expects the setup account, Azure DevOps organisation and Dataverse environments in the same Entra tenant, with other clouds available through cloud selection | GitHub setup uses repositories, environments and Entra application credentials without the same Azure DevOps organisation coupling | Check [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) for cross-tenant or cross-cloud designs before choosing a provider. Neither provider changes your Power Platform licensing |
| Authentication in the generated callers | The Azure DevOps extension supports workload identity federation (WIF) and client secret; Build Tools task mode supports client secret only | Generated workflows support OIDC or an application secret according to the setup choice; Microsoft's Power Platform Actions currently use `app-id` and `client-secret` | Review the generated authentication pattern and plan secret rotation or federation support with your security team. The provider choice affects which identity flow is practical |

The pricing figures above are a summary of advertised prices at the time of writing, not a
quote. Check the [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/),
[Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/)
and [GitHub pricing](https://github.com/pricing) before committing a budget. Dataverse,
Power Platform and service-account licences are separate from provider plans, and
ALM4Dataverse doesn't require Managed Environments for target deployment.

## Free versus paid limits that change ALM designs

**Job duration is not the same as monthly minutes.** This is the trap that catches teams
first. Azure DevOps's free private-project hosted tier allows 1,800 minutes a month but no
single job can run longer than 60 minutes, even if that run is your only one that month.
A validation or deployment that waits on a long Dataverse import can therefore fail on the
free tier while plenty of monthly minutes remain. Paying for one hosted parallel job lifts
the per-job ceiling to 6 hours and removes the monthly minute cap; a suitably secured
self-hosted agent is the other option. Dataverse imports can continue after a job times
out, so inspect solution history before retrying. GitHub's hosted ceiling is 6 hours on
every plan, but its monthly minutes and storage allowances differ sharply by plan.

**Approval evidence depends on the GitHub plan.** Azure DevOps includes environment
approvals and checks without a separate premium approval plan. GitHub Free private
repositories don't include private environments, and independent required-reviewer rules
on private environments generally need GitHub Enterprise Cloud. Pro and Team include
private environments but not the independent required-reviewer approval behaviour many
enterprise audit trails expect. ALM4Dataverse supports `environment-approval` where the
plan provides it and `manual-gate-tag` otherwise; the latter records promotion order, not
an independent approval, so label it honestly. If separation of duties is a requirement,
price Enterprise Cloud or design an external approval gate instead of treating a team
plan as sufficient.

**Allowances are shared and consumable.** The free minutes and storage are shared across
the organisation or billing account, not granted separately to each repository, pipeline
or user. Failed runs and retries consume minutes; build validation, tests and multiple
solution imports all add up. GitHub storage is shared between Actions artefacts and
Packages, so a short retention policy is a cost and security control. Azure DevOps
Pipeline Artifacts don't incur Azure Artifacts package-feed storage charges, but retention
policies still apply. Seat costs and paid parallel jobs are separate from runner and
storage usage.

**Self-hosting moves cost to operations.** Self-hosted agents can solve the 60-minute
Azure DevOps cap and long GitHub runs, and Azure includes one free self-hosted parallel
job with unlimited minutes. They also bring patching, isolation, workspace cleanup,
credential persistence and network-access responsibilities. Self-hosting on GitHub doesn't
unlock private approval features or environments. The supplied ALM4Dataverse jobs request
a 360-minute timeout, which still applies on self-hosted runners unless you change it, and
the Dataverse import timeout must also allow for the expected operation duration.

**Public repositories are not a free tier for enterprise delivery.** Standard hosted
GitHub runners are free for public repositories, but solution source, environment
configuration, exported records, logs and hook output can contain confidential business
information. Azure DevOps no longer allows new public projects and existing public
projects are due to become private in 2027. Don't trade confidentiality for CI minutes;
budget for private-repository allowances.

**Tenant and licensing boundaries stay.** ALM4Dataverse setup on Azure DevOps expects the
setup account, organisation and Dataverse environments to share an Entra tenant, with
other clouds available through cloud selection. GitHub setup doesn't have that same
organisation coupling but still needs scoped Entra application identities and the right
environment protection. Neither provider changes Power Platform, Dataverse or
service-account licensing, and Managed Environments aren't required by ALM4Dataverse for
target deployment. Check the provider and GitHub plan limitation references before
committing to cross-tenant or free-tier designs.

## Choosing between them

- Choose **Azure DevOps** when the organisation already uses Azure Boards or Azure Repos,
  needs inexpensive environment approval checks on private repositories, or prefers one
  vendor for boards, repos and pipelines. Watch the free 60-minute hosted-job limit if
  your imports or validation runs are long, and confirm the organisation and Dataverse
  environments share an Entra tenant.
- Choose **GitHub** when the organisation already uses GitHub, wants its marketplace and
  reusable workflows, or needs OIDC federation. Private repositories need a plan with
  environments; independent required-reviewer approvals generally need GitHub Enterprise
  Cloud, and minutes and storage differ by plan. Prefer private repositories and plan the
  cost rather than relying on public-repository minutes.
- **Don't migrate source control just to adopt a framework.** Both providers are supported
  by ALM4Dataverse; migration carries cost in history, policies, integrations, identities
  and retraining. Pick the provider that fits the organisation, then configure
  ALM4Dataverse for it. If a plan limit blocks the release process, compare the cost of a
  plan upgrade, a paid parallel job or a self-hosted runner with the cost of moving
  providers.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

Choose the provider during setup: run `setup-azdo.ps1` or `setup-github.ps1` in the
application repository, or follow manual setup, and record `provider = 'azDO'` or
`provider = 'GitHub'` in `alm-config.psd1`. In both cases the application repository keeps
configuration, solutions, data, assets and hooks plus small generated callers pinned by
`repository` and `ref` to the shared implementation; target values stay in provider
variables and secrets, and provider environments supply approvals and locks.

For **Azure DevOps**, confirm the setup account, organisation and Dataverse environments
share an Entra tenant; configure one Power Platform service connection per target, a
variable group per environment and environment approvals or checks; choose WIF or client
secret according to the extension mode; and check whether your longest import or
validation job fits the free 60-minute hosted limit before relying on it. Use a paid
parallel job or a hardened self-hosted agent where it doesn't. Keep branch policies and
path-scoped reviewers on generated pipelines, hooks and `alm-config.psd1`.

For **GitHub**, use a private repository plan that includes environments and decide
whether the plan provides enforced required reviewers or whether you'll use
`manual-gate-tag` and describe it honestly as stage ordering. Store target values and
secrets in GitHub environments and pass only the needed secrets through the generated
`secrets-json` mappings; choose OIDC or an application secret according to the plan and
security review. Pin actions to full commit SHAs, keep workflow permissions read-only by
default, and check runner minutes, job duration and artefact storage against your expected
release frequency.

In both providers, treat a provider plan change, runner change, action or task pin update,
and shared ALM4Dataverse version change as reviewed delivery changes. See
[provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/),
[GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations)
and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
for the current boundaries.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route this book uses and
recommends. The plan, runner, approval and storage limits described above apply to custom
Azure DevOps pipelines and custom GitHub Actions workflows too; the difference is how much
of the ALM layer you get for free from ALM4Dataverse and how much you have to extend.

### Custom Azure DevOps pipeline

Azure DevOps natively supplies Azure Repos, branch policies and path-scoped automatic
reviewers, environment approvals, checks and exclusive locks, variable groups, service
connections, hosted and self-hosted runners, pipeline artefacts and retention. Those
capabilities are real and work well within the plan limits. To match ALM4Dataverse you
would still build and maintain the Power Platform layer: generated caller design and
shared template versioning, branch and environment mapping, build-once packaging and
dependency ordering, deployment-settings rendering, connection and environment value
handling, data, Fabric, infrastructure, SharePoint and hook steps, test reporting, drift
comparison and a setup/upgrade process. The 60-minute free hosted job limit and paid
parallel-job cost apply to that custom code as much as to ALM4Dataverse.

### Custom GitHub Actions workflow

GitHub natively supplies rulesets, protected branches, CODEOWNERS, required status
checks, environments with protection and reviewers on supported plans, environment-scoped
secrets and variables, OIDC, hosted or self-hosted runners, workflow artefacts, Releases
and run history. To match ALM4Dataverse you would build and maintain the reusable
workflows, composite actions, packaging and dependency logic, target-settings rendering,
ordered asset and hook steps, evidence reporting and a plan-aware approval strategy,
including an honest fallback where required reviewers aren't enforced. The free-tier
runner minutes, storage, private-environment and required-reviewer limits affect that
custom implementation in exactly the same way.

## References and implementation resources

- [ALM4Dataverse platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) - advertised plan allowances, hosted-job time limits, paid capacity, seat and storage costs.
- [ALM4Dataverse FAQ: Should I use Azure DevOps or GitHub?](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) - provider-fit summary.
- [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) - approval and setup constraints by provider.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) - current official prices.
- [Concurrent jobs and licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [Actions limits](https://docs.github.com/en/actions/reference/limits) and [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) - hosted, self-hosted, minute and storage rules.
- [Azure DevOps quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/) and [GitHub Actions quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/) - ALM4Dataverse setup for each provider.
- [ALM4Dataverse authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [usage limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - identity choices and boundaries.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - provider and community tools involved.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Power Platform source control and repository structure](source-control.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [ALM4Dataverse implementation setup](implementation-setup.md)
- [Approaches compared](approach-comparison.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Tools and building blocks](tools-and-building-blocks.md)
