---
description: "Plan Power Platform deployment approvals, promotion and recovery with ALM4Dataverse, and compare what custom Azure DevOps and GitHub routes must build."
---

# Power Platform deployment approvals, promotion, and recovery

A deployment changes an environment people depend on. Three questions shape its control: *Should this change reach this environment?* *Is the package that arrives the same package that was reviewed?* *If the result is wrong, what state can we restore, and how quickly?* Approval answers the first, promotion the second, and recovery planning the third.

Those questions often get bundled into one workflow, which hides how differently they fail. An approved version can be rebuilt after review, a pipeline can report success while the application is unusable, and an approval record can outlive the package and backup needed to recover. This hub page connects promotion, gates, execution and recovery, opens ALM4Dataverse implementation guidance as the primary enterprise route this book uses, compares the native capability of custom Azure DevOps pipelines and custom GitHub Actions workflows with what you would have to extend to match, and points to dedicated pages for [promoting one build through ordered environments](approvals-and-promotion.md) and [recovering from a failed deployment](recovery.md).

## Why promotion and recovery belong together

**Promotion** is movement through a defined sequence of environments, such as development, test, acceptance, pre-production, and production. **Approval** is human authorisation at a gate. **Checks** are automated conditions that must pass before a stage runs, such as a passing build or an exclusive lock. **Technical success** means the deployment automation finished; it doesn't mean users can work with the result.

Recovery usually takes one of three forms: a **forward fix** with a new release, a **redeploy** of an earlier package where permitted, or a **restore or rebuild** of the environment. Dataverse makes the last two harder than replacing a file: solutions upgrade in place, removed components don't automatically return, unmanaged customisations can shadow managed layers, and hooks can migrate or delete data. A multi-solution release has many states between "failed partway" and "restored".

Design promotion and recovery together. Each gate should either keep the next step recoverable for the risk being accepted or make the forward-fix choice explicit.

![Promotion and recovery paths showing a numbered build passing through ordered approval gates, with recovery branching to a forward fix, a conditional redeploy, or an environment restore](assets/diagrams/promotion-and-recovery.svg)

*Figure 1. Promotion moves one numbered build through ordered gates. Recovery is not a reverse arrow: forward fixes, conditional redeploys, and environment restores reach different states and carry different risks.*

Promotion mechanics — build identity, ordered environments, gates, hotfixes and retry safety — are covered in [promoting one build through ordered environments](approvals-and-promotion.md). The practical options for backups, restoration, retention and communication live in [recovering from a failed deployment](recovery.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse is a Git-based implementation of build-once, promote-many that doesn't create environments, test the application or guarantee recovery. BUILD creates a numbered package from a commit and records its identity in `build-version.json` and a source build tag; DEPLOY deploys it without rebuilding and promotes the package through the environments listed in promotion order. Azure DevOps stages use configured approvals and checks; GitHub uses `environment-approval` protection, or `manual-gate-tag` mode for plans without private-repository approvals, which records stage order rather than independent approval. Optional COMPARE runs read-only Environment Analysis as a **PREVIEW** feature; it changes nothing and doesn't gate DEPLOY. Recovery is a forward-fix and restore decision, not automated undo: the deployment pointers, tags, run logs and reports ALM4Dataverse leaves are not backups.

For the exact behaviour, configuration details and links, see [promoting one build through ordered environments](approvals-and-promotion.md#how-alm4dataverse-approaches-this) and [recovering from a failed deployment](recovery.md#how-alm4dataverse-approaches-this).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for promotion, approvals, backups and recovery, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a gate or recovery control ALM4Dataverse doesn't provide, but the release mechanics and their evidence become your team's engineering product.

### Custom Azure DevOps pipeline

Azure Pipelines natively provides environments, deployment jobs, approvals and checks, branch policies, deployment history, service connections with workload identity federation, pipeline artefacts, retention policies and run logs. Power Platform Build Tools adds `PowerPlatformBackupEnvironment@2` and `PowerPlatformRestoreEnvironment@2` alongside solution import, upgrade and publish tasks, and the Power Platform CLI's `pac admin backup` and `pac admin restore` commands cover the same backup and restore operations, so the provider primitives for promotion, gating and recovery exist.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform promotion and recovery layer: a consistent way to bind approval to the exact build identity and verify the downloaded artefact belongs to the approved build before importing; build-once packaging, dependency order and idempotent deployment behaviour; retention of run logs, deployment history and artefacts longer than the audit and recovery window; recording backup labels and recovery evidence in deployment summaries; and a rehearsed runbook for restoring backups, preferring a non-production target for diagnosis after review, while being clear that restoring a backup is not the same as redeploying an older package. You would also need a drift-comparison equivalent to Environment Analysis and honest approval behaviour where provider controls fall short.

### Custom GitHub Actions workflow

GitHub Actions natively provides workflows, reusable workflows and composite actions, environments with protection rules and required reviewers where the plan allows, OIDC federation, Releases, workflow artefacts with retention controls, deployment history and run logs. Power Platform Actions such as `backup-environment@v1`, `restore-environment@v1`, `import-solution@v1` and `upgrade-solution@v1`, plus the Power Platform CLI's `pac admin backup` and `pac admin restore` commands, cover the underlying deployment, backup and restore operations.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform promotion and recovery layer: downloading the exact artefact or Release attached to the approved commit, verifying checksums and running a pre-deployment verification step before importing; build-once packaging and retry-safe ordering; retaining run logs, deployment history and release assets long enough to investigate and redeploy; recording the backup label, commit and run ID as evidence; and a rehearsed restore runbook that prefers a non-production target for diagnosis after review and treats backup restore as distinct from redeploying an older package. You would also need a drift-comparison equivalent to Environment Analysis and plan-aware approval gates that record stage order honestly where independent approval cannot be enforced.

## Fit boundaries and trade-offs

No approach removes the need for a release owner, backups, or a recovery runbook. The question is where to spend engineering effort and which platform controls you license. ALM4Dataverse is the primary enterprise implementation route this book uses; the table sets out what it supplies and compares the native capability of custom Azure DevOps pipelines and custom GitHub Actions workflows with what you would extend to match. See [approaches compared](approach-comparison.md) for the wider landscape.

| Route | What it supplies | Limits and what you extend or own |
| --- | --- | --- |
| ALM4Dataverse (primary) | Configuration-driven build-once deployment with provider-native gates, numbered packages, dependency order, hooks, data, and security assignments | Does not create environments, approve for you, test behaviour, or guarantee recovery; requires operating a provider, identities, retention, and hooks. Backups, runbooks and recovery rehearsals remain yours |
| Custom Azure DevOps pipeline (alternative) | Azure Pipelines environments, approvals and checks, branch policies, deployment history, identity integration; Build Tools backup, restore and solution tasks; PAC CLI admin commands | You build and maintain build identity verification, idempotency, artefact retention, promotion gates, recovery runbooks and evidence; provider plan limits apply |
| Custom GitHub Actions workflow (alternative) | Workflows, environments with protection rules where the plan allows, OIDC, Releases, rulesets, deployment history; Power Platform Actions and PAC CLI backup, restore and solution commands | You build and maintain approval-to-artefact binding, plan-aware gates, retention, retry safety, recovery runbooks and evidence; provider plan limits apply |

Hybrid models can work when each solution follows one primary path: for most Dataverse solutions that means ALM4Dataverse, while a custom Azure DevOps pipeline or custom GitHub Actions workflow can own assets with an independent lifecycle or a control ALM4Dataverse doesn't provide. The controls and evidence above still apply, whichever route a solution takes.

Before treating a promotion path as production-ready, confirm with its operators:

- Can the approver select an exact build, and is deployment prevented from rebuilding?
- Who edits workflows, hooks, configuration, and environment settings, and is that separate from who approves?
- Are deployments serialised per target, and what happens after timeout or cancellation?
- Does verification check configuration and behaviour, not only pipeline status?
- Which retained artefacts, backups, and documented steps would recovery use, and has one been rehearsed?
- What are the audit retention, communication, and cleanup expectations after an incident?

## References and implementation resources

### Promotion, approvals, and environment controls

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
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — capabilities affecting retention, policies, and deployment targets.

### ALM4Dataverse deployment and recovery references

- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build selection, deployment sequence, tags, retry, redeploy, and recovery guidance.
- [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) — build identities, deployment pointers, gates, and retention metadata.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — report contents, scope, and unassessed surfaces.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — package identity, validation, and GitHub Release cleanup.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse does and what remains yours.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
