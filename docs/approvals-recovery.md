---
description: "Plan Power Platform deployment gates and approvals, promote one immutable build through ordered environments, and recover safely when a release fails."
---

# Power Platform deployment approvals, promotion, and recovery

A deployment changes an environment people depend on. Three questions shape its control: *Should this change reach this environment?* *Is the package that arrives the same package that was reviewed?* *If the result is wrong, what state can we restore, and how quickly?* Approval answers the first, promotion the second, and recovery planning the third.

Those questions are often bundled into one workflow, which hides how differently they fail: an approved version can be rebuilt after review, a pipeline can report success while the application is unusable, and an approval record can outlive the package and backup needed to recover. This page connects promotion, gates, execution, and recovery for Power Platform and Dynamics 365 applications, compares common approaches, and describes ALM4Dataverse.

## Why promotion and recovery belong together

**Promotion** is movement through a defined sequence of environments, such as development, test, acceptance, pre-production, and production. **Approval** is human authorization at a gate. **Checks** are automated conditions that must pass before a stage runs, such as a passing build or an exclusive lock. **Technical success** means the deployment automation finished; it does not mean users can work with the result.

Recovery usually takes one of three forms: a **forward fix** with a new release, a **redeploy** of an earlier package where permitted, or a **restore or rebuild** of the environment. Dataverse makes the last two harder than replacing a file: solutions upgrade in place, removed components do not automatically return, unmanaged customizations can shadow managed layers, and hooks can migrate or delete data. A multi-solution release has many states between "failed partway" and "restored".

Design promotion and recovery together. Each gate should either keep the next step recoverable for the risk being accepted or make the forward-fix choice explicit.

## Promote one build through ordered environments

The central rule is **build once, deploy the same artifact to every target**. The build creates an immutable package from a specific commit. Each environment receives that package with target-specific values supplied at deployment time.

| Element | Carried by the artifact | Supplied per target at deployment |
| --- | --- | --- |
| Solutions and components | Managed or unmanaged solution files | Installed solution state determines import or upgrade behavior |
| Scripts, hooks, assets | Included in the package | Secrets and target values hooks read at runtime |
| Configuration data | Definitions packaged with the release | Connections, owners, and settings applied to the target |
| Connection references and variables | Schema names and solution defaults | Target connection IDs and environment-variable values |
| Build identity | Version, source commit, run ID, and provenance | Not changed after the build |

Rebuilding between environments breaks the link between an approval and its content. A fresh dependency, tool download, configuration file, or commit can change what reaches production. Promotion works best when the approver sees an exact build identity and the pipeline deploys only that identity, not "the latest build from the branch". Tags and pointers identify what was deployed but cannot reconstruct a deleted package, so retention is part of promotion.

![Promotion and recovery paths showing a numbered build passing through ordered approval gates, with recovery branching to a forward fix, a conditional redeploy, or an environment restore](assets/diagrams/promotion-and-recovery.svg)

*Figure 1. Promotion moves one numbered build through ordered gates. Recovery is not a reverse arrow: forward fixes, conditional redeploys, and environment restores reach different states and carry different risks.*

## Design gates that match the risk

A gate is useful when it blocks a specific failure and leaves evidence. Different gate types answer different questions.

| Control | Question it answers | What it does not prove |
| --- | --- | --- |
| Build and quality checks | Did the package build and pass configured checks? | Safety for a target or user acceptance |
| Environment checks | Are prerequisites present, such as access, app versions, or policy? | That configuration produces intended behavior |
| Manual approval | Does an accountable person accept this exact change in this target? | That the import will succeed |
| Exclusive lock | Could two deployments modify the environment at once? | That an earlier timed-out import stopped |
| Change freeze or window | Is this a permitted time to change the environment? | That the deployment is technically ready |

Keep **approval** and **technical success** distinct: approval records human judgement about risk; a technical result records what automation observed.

### Separate approval from deployment mechanics

**Separation of duties** means the approver is not also the only person able to alter the workflow, hooks, credentials, or promotion records. Small teams may hold both roles, but the control should be explicit:

- Approvers review the exact build identity, target, changes since the last deployment, and known limitations.
- The deployment identity can deploy without rewriting its own approval rules or workflow definition.
- Editing hooks, pipeline definitions, or environment settings requires review by someone other than the author where risk warrants it.
- Emergency access is documented, time-bound, and reviewed afterward.

Record a reason or linked change item with each approval; a history entry naming only an approver is weak evidence.

### Release freezes, change windows, and hotfixes

A **release freeze** or **change window** limits when changes may reach an environment, such as during a financial close. A calendar note does not enforce it. Enforce it through who may approve and deploy, scheduled controls, or a documented emergency process.

A **hotfix path** should be a faster version of the same controlled path. Fix on a short-lived branch, build one immutable package, run the minimum agreed checks, obtain expedited approval, promote that package through the compressed chain, and merge the fix back. Manual building or importing loses the identity, evidence, and repeatability of the normal path.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer and reviewer
    participant Repo as Source repository
    participant CI as Build and deployment pipeline
    participant Gate as Promotion gate
    participant Test as Test environment
    participant Prod as Production environment
    participant Record as Deployment record

    Dev->>Repo: Merge reviewed change
    Repo->>CI: Build and package once
    CI->>CI: Run checks and assign build identity
    CI->>Test: Deploy exact build with test settings
    Test-->>CI: Return technical result
    CI->>Gate: Request promotion to production
    Gate->>Gate: Review build, evidence, and risk
    alt Approved
        Gate-->>CI: Release the named build
        CI->>Prod: Deploy exact build with production settings
        Prod-->>CI: Return technical result
        CI->>Record: Record outcome, identity, and pointers
    else Rejected or expired
        Gate-->>Record: Record rejection or expiry
    end
```

*Figure 2. Approval releases a named build to a named environment. The deployment record captures what happened afterward, including failure.*

## Deployment execution is not deployment success

Power Platform imports are long-running server operations. A client timeout, runner cancellation, or closed browser does not establish that Dataverse stopped importing. That gap between the pipeline's view and the environment's state is where many retry incidents begin.

| Failure signal | Possible true state | Safe next step |
| --- | --- | --- |
| Import step times out | Import, upgrade, or hook may still be running | Inspect solution history and active operations before retrying |
| Pending upgrade or holding solution exists | Earlier staging or upgrade did not complete | Resolve the pending state deliberately; applying or removing it can affect data |
| Later solution fails after an earlier one succeeded | Environment is partway through the release | Identify completed solutions, hooks, and data changes first |
| Hook fails | Hook may have changed data first | Inspect its effects and make it safe to repeat |
| Runner cancelled while a newer run starts | Operations may overlap on one environment | Confirm the first operation ended and serialize deployments |
| Deployment succeeds, application fails | Automation completed but behavior is wrong | Treat as a failed change; verify, then fix forward or restore |

Two properties make retries safer. **Idempotency** means repeating an operation does not duplicate records or corrupt data. **Clear ownership** means one person or role decides whether to retry, fix forward, or restore. Hooks that notify or change external systems deserve care because retries rerun them.

After deployment, verify installed solution versions, connection references, environment values, process ownership and activation, data changes, integrations, and key user journeys. A successful tag records that automation finished, not that the release is acceptable.

## Recovery is a set of options, not a rollback button

"Roll back the deployment" suggests a symmetric undo. Dataverse deployments rarely are. An older package may be blocked over a newer solution, may not remove later components, or may restore old behavior while data stays in a new format. Unmanaged changes in a target can block or shadow an upgrade. Restoring an environment changes identities and connections and needs follow-up work.

| Recovery option | What it restores | Important limits |
| --- | --- | --- |
| Forward fix | Corrected application state while keeping newer data and platform changes | Needs a new build, checks, and approval; may be too slow if the environment is unusable |
| Redeploy earlier build | Solution files and hooks from a retained package | Not guaranteed to downgrade solutions, remove components, reverse data migrations, or reset settings |
| Restore Dataverse backup | Database and supported configuration at a recovery point | Restored to a sandbox, not directly over production; needs capacity, time, and repair |
| Recreate or reset environment | Known environment state from configuration | Destroys local state and data unless rebuilt or reimported |

```mermaid
flowchart TB
    A["Deployment failed or harmed production"] --> B{"Did the change<br/>complete?"}
    B -- "No, partially" --> C["Stop retries<br/>Inspect solution history"]
    B -- "Yes" --> D{"Is there a safe<br/>forward fix?"}
    C --> E{"Can a forward fix<br/>reach a good state?"}
    D -- "Yes" --> F["Prepare forward fix<br/>Review, test, approve"]
    D -- "No" --> G{"Do we need the previous<br/>build?"}
    G -- "Yes" --> H{"Can Dataverse accept<br/>that downgrade?"}
    H -- "Yes, tested" --> I["Redeploy known build<br/>Verify data and settings"]
    H -- "No or unknown" --> J["Restore backup or<br/>recreate environment"]
    G -- "No" --> J
    E -- "Yes" --> F
    E -- "No" --> J
    J --> K["Reconcile connections,<br/>flows, identities, data"]
    F --> L["Verify and record<br/>incident evidence"]
    I --> L
    K --> L
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class A,C warn
    class B,D,E,G,H accent
    class F,I,L core
    class J,K neutral
```

*Figure 3. A recovery decision tree. Redeploy is considered only when the target can accept the older package and the data impact is understood; otherwise restore or rebuild is safer.*

### Backups, restore, and disaster recovery

Power Platform automatically backs up environments with a Dataverse database and allows manual backups of production, sandbox, and developer environments. Default retention is seven days; production managed environments can extend it to 28 days. Official guidance notes constraints for a recovery plan:

- Backups restore to sandbox environments. Restoring production means switching it to sandbox, restoring, and switching back, with retention and risk implications.
- A restore needs capacity, can take many hours, and may leave the environment in administration mode.
- After a restore, solution flows are off, connection references need connections re-created or reauthorized, and some app identities differ.
- Audit logs are excluded from manual restores unless included, and region and policy constraints apply.

**Disaster recovery** covers wider loss: region failure, accidental deletion, or late-discovered corruption. Agree recovery point and time objectives, rehearse a restore into a disposable environment, and record the credentials, connections, and manual steps needed afterward. A deployment artifact is not an environment backup.

### Retain and communicate what recovery needs

- Keep packages needed for redeployment or baselines, subject to cost and sensitivity. Provider artifacts expire or are cleaned up according to retention settings.
- Treat tags and pointers as evidence of identity and order, not copies of content; a pointer can outlive its package.
- Keep deployment logs and approval records for the audit or incident-review period, removing secrets and personal data.
- Record how to obtain and deploy a retained package during an incident, including who may deploy and approve outside normal hours.
- Tell users, service desk, and data owners what changed and what is unavailable. After recovery, verify the environment, remove temporary access, and record follow-up actions.

## How common approaches handle approvals and recovery

All approaches share Dataverse's import, backup, and restore constraints. They differ in where approval is enforced, how strongly the artifact is identified, and how much of promotion and recovery you must build.

### Manual export and import

Manual delivery exports from development and imports through a maker or administrator interface. Approvals live in tickets, change records, or conversations. The importer often prepared the package, which may be re-exported later unnoticed. Manual delivery is simple and exposes the import wizard's step-by-step options; it suits very small teams, prototypes, or an emergency when automation is unavailable. Its weaknesses are weak artifact identity, limited audit evidence, easy drift, and no enforceable order.

### Built-in Git integration

Built-in Git integration connects an environment to a repository for source control and collaboration. It improves review, but it is not a deployment gate: merging a pull request does not deploy to another environment, and review approves source changes rather than a production change. It needs a separate release path and stores source history, not environment state.

### Power Platform Pipelines

Power Platform Pipelines is Microsoft's in-product, maker-facing deployment service. A deployment request exports the solution and stores artifacts in the pipelines host; later stages deploy the same stored artifact. Stages run in order, and targets must be managed environments. The platform blocks bypassing earlier stages.

- **Approvals.** Pipelines does not enforce a universal approval by default. Microsoft documents delegated deployments, where a service principal or stage owner deploys instead of the requesting maker, with approvals handled through Power Automate flows or gated extension patterns. Pre-approval and pre-deployment extension points are part of this model; newer extensions are rolling out gradually and are unavailable for personal pipelines.
- **Execution and visibility.** Run history is visible per pipeline, and the admin deployment page shows deployments across hosts and lets assigned approvers act on requests. Scheduling and preflight validation are built into the maker experience.
- **Limits.** Pipelines deploys one solution per deployment and not unmanaged solutions to targets. Import behavior is fixed. It does not support multiple developers sharing one isolated development environment or cross-tenant deployment, and cross-region deployment needs a host setting.
- **Recovery.** If the pipeline setting allows it, users can redeploy previous solution versions from run history. Otherwise only higher versions can deploy, with manual version editing and import as the workaround. Pipelines does not restore backups or reverse data migrations.

Pipelines fits organizations wanting maker-led deployment from Power Apps with minimal pipeline engineering and managed environment licenses. It fits poorly when releases need configuration data, custom packaging, PowerShell hooks, multiple solutions in one package, unmanaged target deploys, or cross-tenant delivery.

### Custom Azure DevOps and GitHub pipelines

- **Azure DevOps** supports environments, deployment jobs, approvals and checks, exclusive locks, branch policies, and separately authorized service connections and variable groups. Approvals can require users or groups and combine with checks such as branch control or business hours.
- **GitHub Actions** supports environments, required reviewers, wait timers, deployment branch and tag policies, concurrency groups, and rulesets with required reviews and status checks. Private repositories on GitHub Free lack environments, and private repositories on Pro and Team lack required reviewers; those features need a public repository or the appropriate Enterprise offering.
- **Custom behavior is yours.** The provider waits for approval and runs your job. It does not ensure the job deploys the approved build rather than rebuilding, that retries are safe, that pointers are recorded, or that solutions are staged in dependency order.

Custom pipelines fit organizations with platform engineering capacity and specific validation, multi-solution, or integration needs. They fit poorly when no one owns pipeline code, secrets, retention, and runbooks.

## How ALM4Dataverse approaches this

ALM4Dataverse is a Git-based implementation of build-once, promote-many that uses the host platform's native approval controls and one configuration file for application settings. It does not create environments, test the application, or guarantee recovery.

### Promotion and approval behavior

- **Exact build promotion.** BUILD creates a numbered package from a commit and records its identity in `build-version.json` and a source build tag. DEPLOY deploys it without rebuilding. Azure DevOps uses the selected BUILD pipeline artifact; GitHub accepts an exact Release tag, BUILD name, or run ID, preferring the Release asset over the Actions artifact fallback. A blank selector chooses the latest successful build, so promotion should name the build.
- **Ordered environments.** Each branch lists its deployment environments in promotion order in `alm-config.psd1`, and deployment promotes the package through them in sequence.
- **Provider-native gates.** Azure DevOps stages wait for configured approvals and checks; setup creates an approvers team per target that you populate. GitHub uses environment protection in `environment-approval` mode. Without protection rules, stages can run automatically.
- **Gate-tag fallback.** For GitHub plans without private-repository approvals, setup can generate `manual-gate-tag` mode: each stage is dispatched manually with the same build identity, and the workflow checks the predecessor's success gate for that build. This enforces recorded order, not independent approval, and depends on restricting who edits workflows and moves tags. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [manual gate-tag promotion](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#manual-gate-tag-promotion).
- **Pre-deployment analysis.** Optional COMPARE runs read-only Environment Analysis, comparing the environment with the last deployed and proposed builds and reporting drift and deployment impact. It is a **PREVIEW** feature whose results may be incomplete or incorrect. It changes nothing and does not gate DEPLOY; runs fail on confirmed drift, while impact alone does not fail them. See the [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis).

After approval, deployment covers Dynamics 365 app minimum versions, organization and Power Platform settings, infrastructure modules, solutions in dependency order, staged upgrades, data migrations, process ownership and activation, publishing, data and SharePoint templates, security assignments, and post-deployment settings. Technical completion is recorded only then; the [DEPLOY guide](https://alm4dataverse.github.io/stable/usage/deploying/) documents the order and solution decision table.

### Recovery and evidence in ALM4Dataverse

ALM4Dataverse treats recovery as a forward-fix and restore decision, not automated undo. Its guidance states that deploying an older build is not guaranteed to reverse solution downgrades, removed components, unmanaged layers, or data migrations. Retry guidance is conservative: confirm the previous Dataverse operation finished, resolve pending upgrades or conflicts, and rerun the same build. Hooks are expected to be repeatable, and redeploying may skip a same-version solution import while still running hooks, activation, and publishing.

Records supporting audit and recovery are build versions and source tags, `deployed/<environment>` pointers, GitHub predecessor gate tags in manual mode, provider run logs, and Environment Analysis reports. They show what was deployed where and in what order; they are not backups and cannot reconstruct a deleted artifact. Retention settings and Release cleanup determine whether an older build remains available, which [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) treats as yours to own. The optional `alm4d` CLI exposes deployment, approval, environment setting, and comparison requests through the provider's authorization model; see [approval commands](https://alm4dataverse.github.io/stable/cli/approval/), [DEPLOY commands](https://alm4dataverse.github.io/stable/cli/deploy/), [COMPARE commands](https://alm4dataverse.github.io/stable/cli/compare/), and [environment commands](https://alm4dataverse.github.io/stable/cli/environment/).

## Fit boundaries and trade-offs

No approach removes the need for a release owner, backups, or a recovery runbook. The question is where to spend engineering effort and which platform controls you license.

| Approach | Strengths | Limitations and poor fit |
| --- | --- | --- |
| Manual export and import | Direct import wizard access; works when automation is down | Weak identity and audit trail; easy to bypass order; manual recovery; poor for repeatable delivery |
| Built-in Git integration | Good source review and history | Not a deployment mechanism or approval gate; needs a separate release path |
| Power Platform Pipelines | Maker-friendly staged deployment with stored artifact, run history, delegated approvals, and managed environment controls | Managed targets; one solution per deployment; no unmanaged target deploy; fixed import behavior; rolling-out extensions; no data or custom hooks |
| Custom Azure DevOps or GitHub pipelines | Flexible gates, environments, identity integration, and policy controls | You implement and maintain build identity, idempotency, retention, and runbooks; provider plan limits apply |
| ALM4Dataverse | Configuration-driven build-once deployment with provider-native gates, numbered packages, dependency order, hooks, data, and security assignments | Does not create environments, approve for you, test behavior, or guarantee recovery; requires operating a provider, identities, retention, and hooks |

A hybrid model can work: keep Power Platform Pipelines for simple maker-led apps and a Git-based pipeline for complex solutions, routing each solution through one primary path.

Before treating a promotion path as production-ready, confirm with its operators:

- Can the approver select an exact build, and is deployment prevented from rebuilding?
- Who edits workflows, hooks, configuration, and environment settings, and is that separate from who approves?
- Are deployments serialized per target, and what happens after timeout or cancellation?
- Does verification check configuration and behavior, not only pipeline status?
- Which retained artifacts, backups, and documented steps would recovery use, and has one been rehearsed?
- What are the audit retention, communication, and cleanup expectations after an incident?

## References and custom-pipeline building blocks

### Promotion, approvals, and environment controls

- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — staged deployment, preflight validation, scheduling, and maker run history.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extension points and the unbound actions that complete or reject them.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployments and approval flow patterns.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant-wide deployment history, approvals, and managed environment settings.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, managed environment requirements, rollback behavior, and limits.
- [Define approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — approvals, checks, and gates for environments and resources.
- [Azure Pipelines environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) — deployment targets, checks, and permissions.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules, required reviewers, wait timers, and branch or tag policies.
- [Managing environments for deployment (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — setup workflow and plan prerequisites.
- [Control deployments with deployment protection rules (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments) — environment protection and deployment controls.
- [Managing releases in a repository (GitHub)](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) — release tags and assets used for promotion.
- [Retention policies for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) — how long runs, artifacts, and retained builds remain available.
- [Removing workflow artifacts (GitHub)](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts) — artifact retention and cleanup behavior.

### Dataverse solution execution, backups, and recovery

- [Power Platform CLI solution reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, pack, import, upgrade, staging, and related commands for custom pipelines.
- [Power Platform CLI admin reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) — environment lifecycle, backup, restore, and administrative commands.
- [ImportSolution action (Dataverse Web API)](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/importsolution?view=dataverse-sdk-latest) — import parameters, asynchronous behavior, and status handling.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, dependencies, and lifecycle.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) — managed and unmanaged layers and their effect on upgrades and recovery.
- [Back up and restore environments](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) — backup types, retention, restore restrictions, and post-restore behavior.
- [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — copies for validation, recovery rehearsal, or migration.
- [Reset an environment](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment) — returning an environment to a baseline and its consequences.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and pipeline targets.

### ALM4Dataverse deployment and recovery references

- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalog](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
