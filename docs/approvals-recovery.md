---
description: "Plan Power Platform deployment approvals and promotion, compare built-in and custom pipelines, and choose honest recovery options when a release fails."
---

# Power Platform deployment approvals, promotion, and recovery

A deployment changes an environment people depend on. Three questions shape its control: *Should this change reach this environment?* *Is the package that arrives the same package that was reviewed?* *If the result is wrong, what state can we restore, and how quickly?* Approval answers the first, promotion the second, and recovery planning the third.

Those questions often get bundled into one workflow, which hides how differently they fail. An approved version can be rebuilt after review, a pipeline can report success while the application is unusable, and an approval record can outlive the package and backup needed to recover. This hub page connects promotion, gates, execution and recovery, compares the common approaches, and points to dedicated pages for [promoting one build through ordered environments](approvals-and-promotion.md) and [recovering from a failed deployment](recovery.md).

## Why promotion and recovery belong together

**Promotion** is movement through a defined sequence of environments, such as development, test, acceptance, pre-production, and production. **Approval** is human authorisation at a gate. **Checks** are automated conditions that must pass before a stage runs, such as a passing build or an exclusive lock. **Technical success** means the deployment automation finished; it doesn't mean users can work with the result.

Recovery usually takes one of three forms: a **forward fix** with a new release, a **redeploy** of an earlier package where permitted, or a **restore or rebuild** of the environment. Dataverse makes the last two harder than replacing a file: solutions upgrade in place, removed components don't automatically return, unmanaged customisations can shadow managed layers, and hooks can migrate or delete data. A multi-solution release has many states between "failed partway" and "restored".

Design promotion and recovery together. Each gate should either keep the next step recoverable for the risk being accepted or make the forward-fix choice explicit.

![Promotion and recovery paths showing a numbered build passing through ordered approval gates, with recovery branching to a forward fix, a conditional redeploy, or an environment restore](assets/diagrams/promotion-and-recovery.svg)

*Figure 1. Promotion moves one numbered build through ordered gates. Recovery is not a reverse arrow: forward fixes, conditional redeploys, and environment restores reach different states and carry different risks.*

Promotion mechanics — build identity, ordered environments, gates, hotfixes and retry safety — are covered in [promoting one build through ordered environments](approvals-and-promotion.md). The practical options for backups, restoration, retention and communication live in [recovering from a failed deployment](recovery.md).

## How common approaches handle approvals and recovery

All approaches share Dataverse's import, backup, and restore constraints. They differ in where approval is enforced, how strongly the artefact is identified, and how much of promotion and recovery you must build.

### Manual export and import

Manual delivery exports from development and imports through a maker or administrator interface. Approvals live in tickets, change records, or conversations. The importer often prepared the package, which may be re-exported later unnoticed. Manual delivery is simple and exposes the import wizard's step-by-step options; it suits very small teams, prototypes, or an emergency when automation is unavailable. Its weaknesses are weak artefact identity, limited audit evidence, easy drift, and no enforceable order.

### Built-in Git integration

Built-in Git integration connects an environment to a repository for source control and collaboration. It improves review, but it isn't a deployment gate: merging a pull request doesn't deploy to another environment, and review approves source changes rather than a production change. It needs a separate release path and stores source history, not environment state.

### Power Platform Pipelines

Power Platform Pipelines is Microsoft's in-product, maker-facing deployment service. A deployment request exports the solution and stores artefacts in the pipelines host; later stages deploy the same stored artefact. Stages run in order, and targets must be managed environments. The platform blocks bypassing earlier stages.

- **Approvals.** Pipelines doesn't enforce a universal approval by default. Microsoft documents delegated deployments, where a service principal or stage owner deploys instead of the requesting maker, with approvals handled through Power Automate flows or gated extension patterns. Pre-approval and pre-deployment extension points are part of this model; newer extensions are rolling out gradually and are unavailable for personal pipelines.
- **Execution and visibility.** Run history is visible per pipeline, and the admin deployment page shows deployments across hosts and lets assigned approvers act on requests. Scheduling and preflight validation are built into the maker experience.
- **Limits.** Pipelines deploys one solution per deployment and not unmanaged solutions to targets. Import behaviour is fixed. It doesn't support multiple developers sharing one isolated development environment or cross-tenant deployment, and cross-region deployment needs a host setting.
- **Recovery.** If the pipeline setting allows it, users can redeploy previous solution versions from run history. Otherwise only higher versions can deploy, with manual version editing and import as the workaround. Pipelines doesn't restore backups or reverse data migrations.

Pipelines fits organisations wanting maker-led deployment from Power Apps with minimal pipeline engineering and managed environment licences. It fits poorly when releases need configuration data, custom packaging, PowerShell hooks, multiple solutions in one package, unmanaged target deploys, or cross-tenant delivery.

### Custom Azure DevOps and GitHub pipelines

- **Azure DevOps** supports environments, deployment jobs, approvals and checks, exclusive locks, branch policies, and separately authorised service connections and variable groups. Approvals can require users or groups and combine with checks such as branch control or business hours.
- **GitHub Actions** supports environments, required reviewers, wait timers, deployment branch and tag policies, concurrency groups, and rulesets with required reviews and status checks. Private repositories on GitHub Free lack environments, and private repositories on Pro and Team lack required reviewers; those features need a public repository or the appropriate Enterprise offering.
- **Custom behaviour is yours.** The provider waits for approval and runs your job. It doesn't ensure the job deploys the approved build rather than rebuilding, that retries are safe, that pointers are recorded, or that solutions are staged in dependency order.

Custom pipelines fit organisations with platform engineering capacity and specific validation, multi-solution, or integration needs. They fit poorly when no one owns pipeline code, secrets, retention, and runbooks.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is a Git-based implementation of build-once, promote-many that uses the host platform's native approval controls and one configuration file for application settings. It doesn't create environments, test the application, or guarantee recovery.

BUILD creates a numbered package from a commit and records its identity in `build-version.json` and a source build tag; DEPLOY deploys it without rebuilding and promotes the package through the environments listed in promotion order. Azure DevOps stages wait for configured approvals and checks, while GitHub uses environment protection in `environment-approval` mode or a `manual-gate-tag` fallback for plans without private-repository approvals. Optional COMPARE runs read-only Environment Analysis as a **PREVIEW** feature; it changes nothing and doesn't gate DEPLOY. Recovery is treated as a forward-fix and restore decision, not automated undo, and the records ALM4Dataverse leaves are deployment pointers, tags, run logs and reports rather than backups.

For the exact behaviour, configuration details and links, see [promoting one build through ordered environments](approvals-and-promotion.md#how-alm4dataverse-approaches-this) and [recovering from a failed deployment](recovery.md#how-alm4dataverse-approaches-this).

</aside>

## Fit boundaries and trade-offs

No approach removes the need for a release owner, backups, or a recovery runbook. The question is where to spend engineering effort and which platform controls you license.

| Approach | Strengths | Limitations and poor fit |
| --- | --- | --- |
| Manual export and import | Direct import wizard access; works when automation is down | Weak identity and audit trail; easy to bypass order; manual recovery; poor for repeatable delivery |
| Built-in Git integration | Good source review and history | Not a deployment mechanism or approval gate; needs a separate release path |
| Power Platform Pipelines | Maker-friendly staged deployment with stored artefact, run history, delegated approvals, and managed environment controls | Managed targets; one solution per deployment; no unmanaged target deploy; fixed import behaviour; rolling-out extensions; no data or custom hooks |
| Custom Azure DevOps or GitHub pipelines | Flexible gates, environments, identity integration, and policy controls | You implement and maintain build identity, idempotency, retention, and runbooks; provider plan limits apply |
| ALM4Dataverse | Configuration-driven build-once deployment with provider-native gates, numbered packages, dependency order, hooks, data, and security assignments | Does not create environments, approve for you, test behaviour, or guarantee recovery; requires operating a provider, identities, retention, and hooks |

A hybrid model can work: keep Power Platform Pipelines for simple maker-led apps and a Git-based pipeline for complex solutions, routing each solution through one primary path.

Before treating a promotion path as production-ready, confirm with its operators:

- Can the approver select an exact build, and is deployment prevented from rebuilding?
- Who edits workflows, hooks, configuration, and environment settings, and is that separate from who approves?
- Are deployments serialised per target, and what happens after timeout or cancellation?
- Does verification check configuration and behaviour, not only pipeline status?
- Which retained artefacts, backups, and documented steps would recovery use, and has one been rehearsed?
- What are the audit retention, communication, and cleanup expectations after an incident?

## References and custom-pipeline building blocks

### Promotion, approvals, and environment controls

- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — staged deployment, preflight validation, scheduling, and maker run history.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extension points and the unbound actions that complete or reject them.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployments and approval flow patterns.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant-wide deployment history, approvals, and managed environment settings.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, managed environment requirements, rollback behaviour, and limits.
- [Define approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — approvals, checks, and gates for environments and resources.
- [Azure Pipelines environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) — deployment targets, checks, and permissions.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules, required reviewers, wait timers, and branch or tag policies.
- [Managing environments for deployment (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — setup workflow and plan prerequisites.
- [Control deployments with deployment protection rules (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments) — environment protection and deployment controls.
- [Managing releases in a repository (GitHub)](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) — release tags and assets used for promotion.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) — how long runs, artefacts, and retained builds remain available.
- [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — artefact retention and cleanup behaviour.

### Dataverse solution execution, backups, and recovery

- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, dependencies, and lifecycle.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged layers and their effect on upgrades and recovery.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behaviour.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and pipeline targets.

### ALM4Dataverse deployment and recovery references

- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
