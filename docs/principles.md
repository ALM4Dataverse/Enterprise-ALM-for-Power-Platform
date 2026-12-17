---
description: "How to use Power Platform ALM principles to assess an existing release process, compare common approaches fairly, and put controls into practice."
---

# Power Platform ALM principles and assessment

Most ALM failures in Power Platform and Dynamics 365 aren't caused by a missing pipeline step. They come from decisions nobody made explicit: who may change production, packages rebuilt differently per environment, connection references edited by hand after deployment. I've seen each of these end in the same place—an incident call where restoring an environment loses a day of business data.

The principles behind this page are the control points that make a release trustworthy. They apply whether your team uses manual exports, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, or ALM4Dataverse. Use them to design a process, compare approaches fairly, or assess an existing one without starting over. This page gives you the overview, a way to assess where you are, and a practical route forward. The eleven principles themselves and who should own each control are on [core principles for trustworthy delivery](core-principles.md); the common shortcuts that undermine them each have their own page in the [anti-patterns section](anti-patterns.md).

![Numbered control points for a trustworthy release, from source of truth through build, approval, deployment, evidence and recovery](assets/diagrams/alm-principles.svg)

*Figure 1. Control points of a trustworthy release: intent is recorded, packages are built once, risk is reviewed, and outcomes are observable and recoverable.*

Figure 1 groups the control points into eight rules along a numbered path from reviewed intent to recovery, not a waterfall. Teams adopt the rules in any order and revisit them as the application and the platform change. The [core principles](core-principles.md) page separates the same ideas into eleven practical principles, each needing an owner, a visible practice and evidence.

## How common approaches meet these principles

No approach satisfies every principle automatically. This table shows what each one supplies and what it leaves to you; the [core principles comparison](core-principles.md#how-common-approaches-meet-these-principles) looks at the same question from the other direction, approach by approach.

| Approach | What it provides | Limits and obligations |
| --- | --- | --- |
| Manual export and import | Any topology or solution set an operator can reach by hand | No enforced record or review; manual target values; recovery depends on backups and memory |
| Dataverse Git integration | Maker-friendly syncing of solutions with Azure DevOps or GitHub, branches and pull requests | Not a deployment engine; recommended for developer environments, with managed builds and deployment handled by pipelines |
| Power Platform Pipelines | Export once, sequential managed deployment, prevalidation of connections and variables, stored artefacts, optional delegated approvals | Managed targets required, one development environment per solution, one solution per deployment, no data, limited import control |
| Custom Azure DevOps or GitHub pipelines | Full control of review, packaging, target settings, identities, approvals and evidence using PAC CLI, Build Tools or GitHub Actions | Team owns pipeline code, pinning, token scopes, retries, error handling, platform changes and maintenance |
| Other accelerators and scripts | May package useful conventions and provider integration | Support varies; the ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

### Manual export and import

Manual deployment can follow these principles when a team is disciplined about publisher, checklist and approver, but nothing enforces that discipline. It can't easily prove which source produced a package, it depends on someone remembering target values, and it collapses export, import and verification into one step. It can still be a deliberate interim stage for a small, low-change app.

### Dataverse Git integration

Built-in Git integration brings source control into Power Apps, letting makers commit, branch and sync with Azure DevOps or GitHub. It's a useful on-ramp for citizen developers and fusion teams and supports short-lived environments rehydrated from source. Its boundary is deployment: Microsoft recommends pairing it with managed builds and Power Platform Pipelines or provider pipelines. File format and code-first considerations are covered in the [Git integration overview](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview).

### Power Platform Pipelines

Power Platform Pipelines exports the solution when a maker requests deployment, stores the artefact in the pipelines host, validates connections and environment variables and deploys the same managed artefact through sequential stages. Delegated deployments let an approver deploy under a service principal instead of the maker's identity. Targets must be managed environments with enforcement rolling out from October 2026, a solution uses one development environment, deployments cover one solution without table data, and cross-tenant deployment isn't supported. See [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines).

### Custom Azure DevOps or GitHub pipelines

A custom pipeline can implement every principle here or violate every one. It can run on pull requests, build immutable packages, resolve target settings from a secret store, require approval and publish evidence. It also makes the team responsible for dependency pinning, token scopes, retries, partial imports and platform changes. Power Platform Build Tools and Microsoft's GitHub Actions provide building blocks; the [custom pipeline reference map](custom-pipeline-reference.md) lists them by stage.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse encodes several principles in shared Azure DevOps and GitHub automation. EXPORT writes solution source and increments versions into an application branch, BUILD creates a numbered immutable package, DEPLOY promotes that build using target-specific connection references, environment values and process owners and installs managed solutions by default, and IMPORT synchronises a development environment from source. Approvals use provider environment controls; Git tags and release records preserve deployment history; optional Solution Checker analysis and deployment validation add checks before promotion.

The framework doesn't supply judgement or your whole operating model. Branch policies, functional testing, backups and recovery, identity scoping, secret rotation, retention and hook safety remain your team's responsibility, as listed in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). For branch mapping see [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); for deployment mechanics see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

</aside>

## Assessing an existing process

I'd start by picking one application that matters and tracing one recent change from request to production. Record who performed each stage, what evidence it left and how the team would know if it went wrong, then place the process on a simple maturity scale.

| Level | Characteristics | Typical risk | Next step |
| --- | --- | --- | --- |
| Ad hoc | Changes go straight to environments; steps live in people's heads | High; surprises are normal | Separate development from production and share solution source |
| Repeatable | A documented path exists, but checks, settings and evidence are partly manual | Medium; outcomes vary under pressure | Automate packaging and target settings; require pull requests |
| Controlled | Builds are immutable, promotions use approvals, identities are scoped and validation is required | Lower; failures are usually caught before production | Add post-deployment verification, drift comparison and recovery tests |
| Measured and improving | Lead time, failure rate, recovery tests and drift are tracked and reviewed | Managed; risk is understood and reduced | Use metrics to simplify gates and fix root causes |

Questions that reveal the real state of a process:

- Can you name the exact source commit behind the production build without relying on memory or a solution version number?
- Could you rebuild a development environment from source today?
- Where do production connection IDs and secrets live, and who can read them?
- Who can deploy to production, who can approve, and are those different people?
- If deployment fails halfway, is there an idempotent retry path and a tested recovery decision, or a plan to import the previous zip?
- How do you know production matches the approved build, and who owns retention?

Focus the first improvement on the weakest control point that carries real risk: source control before approval matrices, and immutable builds and target settings before more documentation.

## Trade-offs and limits of these principles

My view is that these principles are a direction, not a free lunch. Smaller boundaries can increase dependency coordination; managed-only downstream environments can feel slower than direct production edits, which is why an urgent-fix path matters; mandatory reviewers can become a ritual when review information is poor. Reproducibility has limits because hosted runners, platform releases and external services change independently, and logs or artefacts may contain sensitive details needing access control and cleanup. These principles also don't replace testing: a managed solution can be deployed perfectly and still break a business process because nobody verified its behaviour. The [testing and validation page](testing-validation.md) turns these control points into concrete checks.

> [!TIP]
> **Adopt in small steps.** Fix the weakest high-risk control first, add automation and gates only as the team can operate them, and review the release loop after each significant incident.

## Putting the principles into practice

A staged adoption plan is usually more durable than a redesign.

| Horizon | Focus | Evidence of progress |
| --- | --- | --- |
| First 30 days | Separate development from production, create a custom publisher, put source in a shared repository, limit production write access | One reviewed change reached test from source; production changes only through deployment |
| Days 31 to 60 | Build a numbered package from a commit, move target settings and secrets to CI, add static checks, require validation before merge | The same build identity reached test and production; a target value changed without editing source |
| Days 61 to 90 | Add human approval on a protected production environment, post-deployment checks, drift comparison, recovery tests and retention | A simulated failure was recovered or forward-fixed; the team can show who approved what |

The order can change with risk and licensing; a maker-led app may begin with Power Platform Pipelines and add controls as it grows.

![Release learning loop from change request and reviewed source commit through a numbered build, checks and approval, deployment, verification, evidence and improvement](assets/diagrams/release-learning-loop.svg)

*Figure 2. The release learning loop: evidence from each release should improve the controls for the next one.*

## References and custom-pipeline building blocks

### Pipelines, Git integration and provider automation

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - stored-artefact promotion, managed target requirements and maker source sync.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [pipeline commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) - the underlying `pac` interfaces.
- [Power Platform Build Tools repository](https://github.com/microsoft/powerplatform-build-tools) and [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) - source and issue tracking for Microsoft's tasks and actions.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - official deprecation status.

### Microsoft ALM principles and governance

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - governance, development and maintenance disciplines that define ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control, branching, automation and licensing context.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - unmanaged versus managed solutions, publisher ownership, dependencies and lifecycle actions.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - recommended path to managed deployment layers outside development.
- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) - developer isolation, branching and component conflict considerations.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - separation of development, test and production and service update station effects.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.
- [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) - organisational adoption guidance.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) - environment types, groups, default environment routing and managed environments.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - feature and licence conditions that affect governance designs.
- [Center of Excellence Starter Kit](https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit) - tenant-level inventory, policy and ALM visibility tooling.
- [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) - dated deprecations including unmanaged developer environments and Dataverse for Teams environments.

### Security, approvals and source protections

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - security model, protected resources and pipeline permissions.
- [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - environments, approvals and checks in Azure Pipelines.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) - reviewers, build validation and branch controls in Azure Repos.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - least-privilege tokens, pinning, script injection and runner hardening.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - required reviewers, wait timers and environment protection rules.
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branch protection models in GitHub.

## Related reading

- [Core principles for trustworthy delivery](core-principles.md) - the eleven principles and ownership.
- [Power Platform ALM anti-patterns](anti-patterns.md) - the common shortcuts that break these principles and how to spot them.
- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Glossary](glossary.md)
