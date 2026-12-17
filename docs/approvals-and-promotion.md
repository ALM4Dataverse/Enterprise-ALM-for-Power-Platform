---
description: "Promote one immutable Power Platform build through ordered environments, design approval gates for real risk, and handle hotfixes, timeouts and retries safely."
---

# Promoting one build through ordered environments in Power Platform

Every deployment changes an environment people depend on, so you need two clear answers before it runs: *Should this change reach this environment?* and *Is the package that arrives the same package that was reviewed?* Approval answers the first and promotion answers the second.

Get them right and every gate blocks a specific failure and leaves evidence behind. Get them wrong and you end up approving a branch, rebuilding after review, or treating a green pipeline as proof that the app works. This page covers build promotion, risk-based gates, release freezes and hotfixes, and what to do when deployment execution goes wrong. For how these controls fit with recovery, see [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md).

## Promote one build through ordered environments

The central rule is **build once, deploy the same artefact to every target**. The build creates an immutable package from a specific commit. Each environment receives that package with target-specific values supplied at deployment time.

| Element | Carried by the artefact | Supplied per target at deployment |
| --- | --- | --- |
| Solutions and components | Managed or unmanaged solution files | Installed solution state determines import or upgrade behaviour |
| Scripts, hooks, assets | Included in the package | Secrets and target values hooks read at runtime |
| Configuration data | Definitions packaged with the release | Connections, owners, and settings applied to the target |
| Connection references and variables | Schema names and solution defaults | Target connection IDs and environment-variable values |
| Build identity | Version, source commit, run ID, and provenance | Not changed after the build |

Rebuilding between environments breaks the link between an approval and its content. A fresh dependency, tool download, configuration file, or commit can change what reaches production. Promotion works best when the approver sees an exact build identity and the pipeline deploys only that identity, not "the latest build from the branch". Tags and pointers identify what was deployed but can't reconstruct a deleted package, so retention is part of promotion. For artefact design and identity, see [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) and [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md).

## Design gates that match the risk

A gate is useful when it blocks a specific failure and leaves evidence. Different gate types answer different questions.

| Control | Question it answers | What it does not prove |
| --- | --- | --- |
| Build and quality checks | Did the package build and pass configured checks? | Safety for a target or user acceptance |
| Environment checks | Are prerequisites present, such as access, app versions, or policy? | That configuration produces intended behaviour |
| Manual approval | Does an accountable person accept this exact change in this target? | That the import will succeed |
| Exclusive lock | Could two deployments modify the environment at once? | That an earlier timed-out import stopped |
| Change freeze or window | Is this a permitted time to change the environment? | That the deployment is technically ready |

Keep **approval** and **technical success** distinct: approval records human judgement about risk; a technical result records what automation observed.

> [!IMPORTANT]
> **Approval is human judgement; technical success is what automation observed.** Record
> both, with a reason or linked change item, and keep approval separate from the ability to
> rewrite workflows or promotion records.

### Separate approval from deployment mechanics

**Separation of duties** means the approver isn't also the only person able to alter the workflow, hooks, credentials, or promotion records. Small teams may hold both roles, but the control should be explicit:

- Approvers review the exact build identity, target, changes since the last deployment, and known limitations.
- The deployment identity can deploy without rewriting its own approval rules or workflow definition.
- Editing hooks, pipeline definitions, or environment settings requires review by someone other than the author where risk warrants it.
- Emergency access is documented, time-bound, and reviewed afterward.

Record a reason or linked change item with each approval; a history entry naming only an approver is weak evidence.

### Release freezes, change windows, and hotfixes

A **release freeze** or **change window** limits when changes may reach an environment, such as during a financial close. A calendar note doesn't enforce it. Enforce it through who may approve and deploy, scheduled controls, or a documented emergency process.

A **hotfix path** should be a faster version of the same controlled path. Fix on a short-lived branch, build one immutable package, run the minimum agreed checks, obtain expedited approval, promote that package through the compressed chain, and merge the fix back. Manual building or importing loses the identity, evidence, and repeatability of the normal path.

> [!WARNING]
> **A hotfix is a compressed path, not a bypass.** Branch from released source, build one
> immutable package, run the minimum agreed checks, obtain expedited approval, and merge the
> fix back to the main line.

![Sequence showing a reviewed change built once, tested, evaluated by a promotion gate, then deployed to production with outcome and evidence recorded](assets/diagrams/approval-sequence.svg)

*Figure 1. Approval releases a named build to a named environment. The deployment record captures what happened afterward, including failure.*

## Deployment execution is not deployment success

Power Platform imports are long-running server operations. A client timeout, runner cancellation, or closed browser doesn't establish that Dataverse stopped importing. That gap between the pipeline's view and the environment's state is where many retry incidents begin.

| Failure signal | Possible true state | Safe next step |
| --- | --- | --- |
| Import step times out | Import, upgrade, or hook may still be running | Inspect solution history and active operations before retrying |
| Pending upgrade or holding solution exists | Earlier staging or upgrade did not complete | Resolve the pending state deliberately; applying or removing it can affect data |
| Later solution fails after an earlier one succeeded | Environment is partway through the release | Identify completed solutions, hooks, and data changes first |
| Hook fails | Hook may have changed data first | Inspect its effects and make it safe to repeat |
| Runner cancelled while a newer run starts | Operations may overlap on one environment | Confirm the first operation ended and serialise deployments |
| Deployment succeeds, application fails | Automation completed but behaviour is wrong | Treat as a failed change; verify, then fix forward or restore |

Two properties make retries safer. **Idempotency** means repeating an operation doesn't duplicate records or corrupt data. **Clear ownership** means one person or role decides whether to retry, fix forward, or restore. Hooks that notify or change external systems deserve care because retries rerun them.

After deployment, verify installed solution versions, connection references, environment values, process ownership and activation, data changes, integrations, and key user journeys. A successful tag records that automation finished, not that the release is acceptable. When the state is wrong, [Recovering from a failed Power Platform deployment](recovery.md) sets out the options.

## Comparing approaches for promotion and approval

The approaches differ in how strongly they identify the artefact, where approval is enforced, and what you have to build yourself.

| Approach | Artefact identity and order | Approval controls | Fit and limits |
| --- | --- | --- | --- |
| Manual export and import | The importer often prepared the package, which may be re-exported later unnoticed | Approvals live in tickets, change records, or conversations | Simple and works when automation is down; weak identity and audit trail, easy drift, no enforceable order |
| Built-in Git integration | Reviews source changes and stores history; merging a pull request doesn't deploy to another environment | Review approves source changes, not a production change | Good source review and history; not a deployment mechanism or approval gate, needs a separate release path |
| Power Platform Pipelines | A deployment request exports the solution and stores artefacts in the pipelines host; later stages deploy the same stored artefact in order | Stages run in order; delegated deployments and gated extensions handle approvals | Maker-friendly staged deployment; managed targets, one solution per deployment, no unmanaged target deploy, fixed import behaviour, rolling-out extensions |
| Custom Azure DevOps or GitHub pipelines | Provider waits for approval and runs your job, but doesn't ensure it deploys the approved build rather than rebuilding | Azure DevOps approvals and checks; GitHub environments, required reviewers and rulesets, subject to plan limits | Flexible gates and identity integration; you implement and maintain build identity, idempotency, retention and runbooks |
| ALM4Dataverse | Numbered package recorded in `build-version.json` and a source build tag; DEPLOY deploys it without rebuilding | Provider-native gates: Azure DevOps approvals and checks, GitHub environment protection or the `manual-gate-tag` fallback | Build-once deployment with dependency order, hooks and data; doesn't create environments, approve for you, test behaviour or guarantee recovery |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is a Git-based implementation of build-once, promote-many that uses the host platform's native approval controls and one configuration file for application settings. It doesn't create environments, test the application, or guarantee recovery.

**Promotion and approval behaviour**

- **Exact build promotion.** BUILD creates a numbered package from a commit and records its identity in `build-version.json` and a source build tag. DEPLOY deploys it without rebuilding. Azure DevOps uses the selected BUILD pipeline artefact; GitHub accepts an exact Release tag, BUILD name, or run ID, preferring the Release asset over the Actions artefact fallback. A blank selector chooses the latest successful build, so promotion should name the build.
- **Ordered environments.** Each branch lists its deployment environments in promotion order in `alm-config.psd1`, and deployment promotes the package through them in sequence.
- **Provider-native gates.** Azure DevOps stages wait for configured approvals and checks; setup creates an approvers team per target that you populate. GitHub uses environment protection in `environment-approval` mode. Without protection rules, stages can run automatically.
- **Gate-tag fallback.** For GitHub plans without private-repository approvals, setup can generate `manual-gate-tag` mode: each stage is dispatched manually with the same build identity, and the workflow checks the predecessor's success gate for that build. This enforces recorded order, not independent approval, and depends on restricting who edits workflows and moves tags. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [manual gate-tag promotion](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#manual-gate-tag-promotion).
- **Pre-deployment analysis.** Optional COMPARE runs read-only Environment Analysis, comparing the environment with the last deployed and proposed builds and reporting drift and deployment impact. It's a **PREVIEW** feature whose results may be incomplete or incorrect. It changes nothing and doesn't gate DEPLOY; runs fail on confirmed drift, while impact alone doesn't fail them. See the [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis).

After approval, deployment covers Dynamics 365 app minimum versions, organisation and Power Platform settings, infrastructure modules, solutions in dependency order, staged upgrades, data migrations, process ownership and activation, publishing, data and SharePoint templates, security assignments, and post-deployment settings. Technical completion is recorded only then; the [DEPLOY guide](https://alm4dataverse.github.io/stable/usage/deploying/) documents the order and solution decision table.

</aside>

## References and custom-pipeline building blocks

- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — staged deployment, preflight validation, scheduling, and maker run history.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extension points and the unbound actions that complete or reject them.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployments and approval flow patterns.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant-wide deployment history, approvals, and managed environment settings.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, managed environment requirements, rollback behaviour, and limits.
- [Define approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Azure Pipelines environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) — approvals, checks, gates, deployment targets, and permissions.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [Managing environments for deployment (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), and [Control deployments with deployment protection rules (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments) — protection rules, required reviewers, wait timers, branch or tag policies, and setup prerequisites.
- [Managing releases in a repository (GitHub)](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) — release tags and assets used for promotion.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) and [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — artefact retention and cleanup behaviour.
- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behaviour, and status handling.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged solutions, dependencies, lifecycle, and layers.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) and [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build selection, deployment sequence, tags, retry, redeploy, and gate metadata.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — package identity, validation, cleanup, report scope, and unassessed surfaces.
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
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
