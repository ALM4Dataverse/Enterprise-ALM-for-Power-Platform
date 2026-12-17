---
description: "The core principles behind trustworthy Power Platform delivery, the anti-patterns that break them, and who should own each control in practice."
---

# Core principles for trustworthy Power Platform delivery

In my experience, a Power Platform release rarely goes wrong because of a missing pipeline task. You'll find a decision nobody made explicit: packages rebuilt differently for each environment, a connection reference edited by hand after deployment, or discovering during an incident that restoring an environment loses a day of business data.

These principles are the control points that make a release trustworthy. They apply whether you use manual exports, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, or ALM4Dataverse. Use them to design a process, compare approaches fairly, or assess an existing one. For the overview, see [ALM principles and assessment](principles.md).

## Core principles for trustworthy delivery

Here are eleven practical principles. Each one needs an owner, a visible practice and evidence that it happened.

| Principle | What it means in practice | Failure when missing |
| --- | --- | --- |
| One source of truth | Reviewed Git source describes the intended solution state; environments are targets | The design lives in one environment and cannot be reviewed or rebuilt |
| Small, intentional deployment boundaries | Each release packages a coherent minimal set of components with explicit dependencies | Large risky imports and unrelated changes coupled together |
| Managed downstream by default | Non-development environments receive managed solutions built from source | Drift, uncontrolled unmanaged layers and difficult upgrades |
| Build once, deploy many | The same numbered package is promoted to every environment | Rebuilds never tested with their target settings |
| Immutable and reproducible artefacts | A build records inputs and tools and cannot change after success | The same version identifier means different content |
| Environment-specific settings outside source | Connections, values, secrets and process owners are applied per target | Credentials leak into Git, or wrong values reach production |
| Automate mechanics, keep judgement for risk | Pipelines repeat routine steps; people decide whether a risky change proceeds | Transcription errors and rubber-stamp approval |
| Least privilege | People and pipeline identities get only the access their role needs | A stolen token or careless branch change alters production |
| Approvals separated from deployment mechanics | An accountable person or group approves explicitly before deployment | Deployments happen without anyone accepting risk |
| Observability and evidence | Logs, deployment records, drift reports and checks are retained and reviewed | Nobody can say what runs where or who approved it |
| Honest recovery | Recovery is planned and tested, recognising that rollback is not always possible | The team expects an older package to undo an upgrade |

### Source, packaging and promotion

**One source of truth.** Source control holds the authoritative, reviewable description of solutions, configuration and deployment assets, giving every change a commit, branch, reviewer and history and letting you rebuild a development environment from a known state. Microsoft's [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) calls source control the single source of truth for solution assets. Uploading zip files after production edits gives you none of that; see [source control](source-control.md).

**Small, intentional deployment boundaries.** Scope a release to the components that change and depend on each other. Microsoft's [solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [organising solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance explains why unchanged components shouldn't be redeployed and why splitting everything creates publisher, dependency and layering problems. Match boundaries to ownership and release cadence; see [environments and solutions](environments-and-solutions.md) and [solutions and branching](solutions-and-branching.md).

**Managed downstream by default.** Development uses unmanaged solutions so makers can edit them. Test and production should receive managed solutions built from source, as Microsoft recommends in [moving from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm). That makes effects explicit but isn't harmless: imports can overwrite unmanaged customisations, upgrades can remove components, and uninstalling can delete data in custom tables or columns.

**Build once, deploy many.** A build turns one commit into a numbered package; promotion selects that package for the next environment, applies its settings and records the result. Rebuilding for test, UAT and production breaks the evidence chain because dependency versions, generated assets or hooks may differ. Power Platform Pipelines deploys one stored artefact sequentially; custom pipelines and ALM4Dataverse use an explicit build artefact. See [builds and release artefacts](build-and-artifacts.md).

**Immutable and reproducible artefacts.** Build-once works only if the package can't be rewritten after success and is identified by more than a moving branch. Record source commit, tool versions and inputs, pin what you control, and retain the promoted package so deployment never rebuilds. Hosted runner updates and floating CLI or dependency versions cause silent differences.

**Environment-specific settings outside source.** The same package must work with test connections in test and production connections in production. Connection references, variable values, process owners and secrets belong with the target or CI platform. A default template may live in source, but live credentials and tenant identifiers mustn't. Secrets committed to Git stay in history. See [deployment settings](deployment-settings.md).

### Automation, access and evidence

**Automate mechanics, keep judgement for risk.** Pipelines reliably export, pack, apply settings, import in order and record results. People judge business risk, test evidence and release timing. A gate that asks a busy approver to approve routine deployments with no risk summary teaches everyone to click without reading; good gates show the change, evidence and target.

**Least privilege.** Makers need development access, not production System Administrator rights. A deployment identity needs permission to import into its targets, not tenant-wide administration. Approvers need authority to approve, not the ability to rewrite the package. Least privilege limits what accidents, scripts or stolen tokens can affect; see [security and governance](security-governance.md).

**Approvals separated from deployment mechanics.** Technical success, validation and approval answer different questions: the pipeline ran, checks met criteria, and an accountable person accepted the remaining risk. Approval lives on a protected environment or stage control, not a notification, and ordinary contributors mustn't bypass it. Define who approves, what they see and how urgent fixes work before an incident tests the process.

**Observability and evidence.** A trustworthy process records the source commit, build identity, validation results, approver, target, previous and new state, outcome and post-deployment health signals automatically, which shortens incident diagnosis and supports improvement. Microsoft's [Well-Architected guidance on safe deployments](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) connects validation, progressive exposure and observable recovery.

**Honest recovery.** Redeploying an older package isn't a backup. An older solution may not install over a newer one, can't restore data deleted by an upgrade or migration, and may not remove components the failed release created; unmanaged layers, connection changes and hooks add further state. A recovery plan states what can be reversed, what needs a forward fix, what requires environment restore, the acceptable data loss, who authorises a restore and how the plan was tested. See [approvals and recovery](approvals-recovery.md).

## Common anti-patterns and what they cost

Anti-patterns stick around because they feel faster under pressure. You pay for them later, in a failed import, an audit question or an incident. Each of the ten common ones has its own page in the [anti-patterns section](anti-patterns.md), covering what it looks like, why it's tempting, what it costs, how to spot it and where to start fixing it:

- [Editing production directly](anti-patterns/editing-production-directly.md)
- [Desktop zip releases](anti-patterns/desktop-zip-releases.md)
- [Rebuilding for every environment](anti-patterns/rebuilding-for-every-environment.md)
- [Target values in source or secrets in Git](anti-patterns/target-values-and-secrets-in-git.md)
- [One giant solution or uncontrolled splitting](anti-patterns/giant-or-uncontrolled-solutions.md)
- [Unmanaged customisations downstream](anti-patterns/unmanaged-customizations-downstream.md)
- [Broad, long-lived pipeline credentials](anti-patterns/broad-long-lived-credentials.md)
- [Approval after deployment or automatic approval](anti-patterns/approval-after-deployment.md)
- [Treating a successful import as a working release](anti-patterns/successful-import-as-working-release.md)
- [Solutions-only thinking](anti-patterns/solutions-only-thinking.md)

The pattern behind all ten is the same: a missing control gets traded for a short-term convenience.

> [!WARNING]
> **Look for the missing control, not just the tool.** A manual hotfix, an old zip or a
> successful import becomes dangerous when nothing records the source, the exact build,
> or who accepted the risk.

## Who owns what

Principles without owners are wishes. Ownership means someone is accountable for the decision and its outcome, even when many people do the work. Small teams may combine roles; every row should still have a named accountable owner.

| Activity | Accountable role | Contributes | What good looks like |
| --- | --- | --- | --- |
| Publisher, prefix and solution boundaries | Solution architect or technical lead | Developers, makers, administrators | One publisher per application; boundaries aligned to ownership and lifecycle |
| Branching policy and repository protection | Development lead | Release manager, platform team | Protected release branches, required reviews and documented branch purpose |
| Maker and developer changes | Makers and developers | Reviewers | Changes in the right environment and branch, reviewed before integration |
| Shared automation, templates and hooks | Platform or release engineering | Application teams, security | Versioned shared code, owned hooks, reviewed changes, pinned dependencies |
| Environments, access and capacity | Power Platform administrator | Architecture, security, finance | Topology documented, types and groups consistent, access reviewed, capacity monitored |
| Identities, secrets and target settings | Platform administrator with security | Release manager, application owner | Per-environment identities, scoped roles, federated credentials where possible, values validated per target |
| Validation and approvals | Quality lead and release manager | Makers, developers, business testers, business owner | Checks mapped to risk, results visible at the gate, named approvers, failures block promotion |
| Backup, restore drills, incident response and audit | Platform administrator with governance | Application owner, security, communications | Retention understood, restore steps tested, escalation documented, evidence searchable |

> [!IMPORTANT]
> **Name one accountable owner per control.** Ownership covers branch protection, build definitions, environment settings, approvals, secrets and recovery testing. Shared responsibility without a named owner is where controls lapse.

## How common approaches meet these principles

None of these approaches satisfies every principle automatically. The [principles overview](principles.md) looks at the same question approach by approach, and [approaches compared](approaches.md) covers fit and operating cost.

| Approach | Principles it supports | Where it leaves gaps |
| --- | --- | --- |
| Manual export and import | Any topology an operator can reach; disciplined publishing, checklists and approval can follow the principles | No enforced record or review; manual target values; recovery depends on backups and memory |
| Dataverse Git integration | Maker-friendly syncing with Azure DevOps or GitHub, branches and pull requests; a useful on-ramp for fusion teams | Not a deployment engine; recommended for developer environments, with managed builds and deployment handled by pipelines |
| Power Platform Pipelines | Export once, sequential managed deployment, prevalidation of connections and variables, stored artefacts and optional delegated approvals | Managed targets required with enforcement rolling out from October 2026, one development environment per solution, one solution per deployment, no data, limited import control, no cross-tenant deployment |
| Custom Azure DevOps or GitHub pipelines | Full control of review, packaging, target settings, identities, approvals and evidence using PAC CLI, Build Tools or GitHub Actions | Team owns pipeline code, pinning, token scopes, retries, error handling, platform changes and maintenance |
| Other accelerators and scripts | May package useful conventions and provider integration | Support varies; the ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse encodes several principles in shared Azure DevOps and GitHub automation. EXPORT writes solution source and increments versions into an application branch, BUILD creates a numbered immutable package, DEPLOY promotes that build using target-specific connection references, environment values and process owners and installs managed solutions by default, and IMPORT synchronises a development environment from source. Approvals use provider environment controls; Git tags and release records preserve deployment history; optional Solution Checker analysis and deployment validation add checks before promotion.

The framework doesn't supply judgement or your whole operating model. Branch policies, functional testing, backups and recovery, identity scoping, secret rotation, retention and hook safety stay with your team, as listed in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). For branch mapping see [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); for deployment mechanics see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

</aside>

## References and custom-pipeline building blocks

### Microsoft ALM and deployment guidance

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) and [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - environments, solutions, source control, branching, publisher ownership, dependencies, lifecycle actions and licensing context.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - recommended path to managed deployment layers outside development.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.

### Pipelines, Git integration and provider automation

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - artefact export and sequential promotion, managed target requirements and current limitations.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - native solution syncing with Azure DevOps and GitHub.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - supported provider tasks and actions for export, build, deployment and checker analysis.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - official deprecation status.

### Security, approvals and source protections

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - pipeline security model, protected resources, environments and approvals.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - least-privilege tokens, pinning, required reviewers and environment protection rules.

## Related reading

- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
