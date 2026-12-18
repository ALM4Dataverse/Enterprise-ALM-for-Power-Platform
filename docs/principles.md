---
description: "How to use Power Platform ALM principles to assess an existing release process, implement controls with ALM4Dataverse and compare custom routes."
---

# Power Platform ALM principles and assessment

Most ALM failures in Power Platform and Dynamics 365 aren't caused by a missing pipeline step. They come from decisions nobody made explicit: who may change production, packages rebuilt differently per environment, connection references edited by hand after deployment. I've seen each of these end in the same place—an incident call where restoring an environment loses a day of business data.

The principles behind this page are the control points that make a release trustworthy. They apply throughout the book: ALM4Dataverse is the primary enterprise route and the shared implementation this book uses, and custom Azure DevOps pipelines and custom GitHub Actions workflows are compared on how they meet the same controls and what you would have to extend to match. Use them to design a process, compare the routes fairly, or assess an existing one without starting over. This page gives you the overview, a way to assess where you are, and a practical route forward. The eleven principles themselves and who should own each control are on [core principles for trustworthy delivery](core-principles.md); the common shortcuts that undermine them each have their own page in the [anti-patterns section](anti-patterns.md).

![Numbered control points for a trustworthy release, from source of truth through build, approval, deployment, evidence and recovery](assets/diagrams/alm-principles.svg)

*Figure 1. Control points of a trustworthy release: intent is recorded, packages are built once, risk is reviewed, and outcomes are observable and recoverable.*

Figure 1 groups the control points into eight rules along a numbered path from reviewed intent to recovery, not a waterfall. Teams adopt the rules in any order and revisit them as the application and the platform change. The [core principles](core-principles.md) page separates the same ideas into eleven practical principles, each needing an owner, a visible practice and evidence.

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

The order can change with risk and licensing; focus first on the control that addresses your biggest risk and extend the plan as the team's practices mature.

![Release learning loop from change request and reviewed source commit through a numbered build, checks and approval, deployment, verification, evidence and improvement](assets/diagrams/release-learning-loop.svg)

*Figure 2. The release learning loop: evidence from each release should improve the controls for the next one.*

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. ALM4Dataverse encodes these principles in shared configuration and generated callers: EXPORT keeps reviewed source in the branch and owns `solutions/`; BUILD produces one immutable numbered package from the reviewed commit and can run Solution Checker and optional deployment validation; DEPLOY promotes that exact build with target-specific settings, connection references, environment variables, process ownership and identities, installing managed packages by default in dependency order and applying configuration data, assets, hooks, Fabric and Power BI workspaces, infrastructure modules, SharePoint templates and post-deployment verification; IMPORT synchronises a development environment from source and stays off production paths. Provider environment approvals and exclusive locks, Git tags, release records, deployment pointers and reports, Solution Checker analysis and **PREVIEW** Environment Analysis comparison (read-only and possibly incomplete or incorrect) supply the evidence trail, while the `alm4d` CLI covers configuration validation, values, plans and operations. [Tools and building blocks](tools-and-building-blocks.md) lists the underlying tasks, actions, CLIs and community tools.

Each application repository stays thin — configuration, unpacked solutions, optional assets, data and hooks, and small generated callers pinned to a shared repository and `ref` — so one shared implementation can be upgraded deliberately across applications, with platform owners maintaining the shared code and application teams owning their repositories and values; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that ownership split. The framework doesn't supply judgement or your whole operating model. Branch policies, functional testing, backups and recovery, identity scoping, retention, role ownership and hook safety stay with your team; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for making these principles auditable, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides branch policies and build validation for review, environments with approvals, checks and exclusive locks for separation of duties, protected service connections and variable groups or Key Vault-backed groups, pipeline artefacts and retention for build-once delivery, and deployment history and logs. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To make these principles consistently auditable with a custom pipeline you would build and maintain generated callers, configuration validation and branch mapping, numbered build-once packaging with dependency ordering and manifests, target settings and connection and identity handling, ordered data, Fabric, Azure infrastructure, SharePoint and hook steps, drift comparison and retained evidence, and a setup and upgrade process for shared templates and pinned tools. Your team still defines who can bypass protections, owns role design, smoke checks, retention decisions and recovery drills.

### Custom GitHub Actions workflow

GitHub Actions provides rulesets and CODEOWNERS for review, environment protection rules and deployment policies with reviewers where the plan supports them, OpenID Connect federation, least-privilege workflow permissions and concurrency controls, immutable artefacts or Releases, and run logs and deployment history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To make these principles consistently auditable you would build and maintain generated workflows, configuration validation and branch mapping, immutable build numbering and dependency ordering, deployment settings and connection and identity handling, ordered data, Fabric, infrastructure, SharePoint and hook steps, evidence reports and drift comparison, plan-aware approval handling where GitHub can't enforce required reviewers, and a setup and upgrade process for your workflows and pinned actions. Your team still defines protected-branch bypasses, role ownership, smoke checks, retention and recovery drills.

## References and implementation resources

### Provider automation and Git integration

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - native solution syncing with Azure DevOps and GitHub.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for export, build, deployment and checks.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - the underlying `pac` interfaces for ALM4Dataverse and custom provider routes.
- [Power Platform Build Tools repository](https://github.com/microsoft/powerplatform-build-tools) and [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) - source and issue tracking for Microsoft's tasks and actions.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - official deprecation status.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, setup and boundaries of the primary route.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, used as building blocks across the book.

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
- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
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
