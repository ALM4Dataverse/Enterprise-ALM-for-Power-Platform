---
description: "The core principles behind trustworthy enterprise Power Platform delivery with ALM4Dataverse, the anti-patterns that break them and who owns each control."
---

# Core principles for trustworthy Power Platform delivery

In my experience, a Power Platform release rarely goes wrong because of a missing pipeline task. You'll find a decision nobody made explicit: packages rebuilt differently for each environment, a connection reference edited by hand after deployment, or discovering during an incident that restoring an environment loses a day of business data.

These principles are the control points that make a release trustworthy. They apply throughout the book: ALM4Dataverse is the primary enterprise route and the shared implementation this book uses, and custom Azure DevOps pipelines and custom GitHub Actions workflows are compared on how they meet the same controls and what you would have to extend to match. Use them to design a process, compare the routes fairly, or assess an existing one. For the overview, see [ALM principles and assessment](principles.md).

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
| Automate mechanics, keep judgement for risk | Automation repeats routine steps; people decide whether a risky change proceeds | Transcription errors and rubber-stamp approval |
| Least privilege | People and pipeline identities get only the access their role needs | A stolen token or careless branch change alters production |
| Approvals separated from deployment mechanics | An accountable person or group approves explicitly before deployment | Deployments happen without anyone accepting risk |
| Observability and evidence | Logs, deployment records, drift reports and checks are retained and reviewed | Nobody can say what runs where or who approved it |
| Honest recovery | Recovery is planned and tested, recognising that rollback is not always possible | The team expects an older package to undo an upgrade |

### Source, packaging and promotion

**One source of truth.** Source control holds the authoritative, reviewable description of solutions, configuration and deployment assets, giving every change a commit, branch, reviewer and history and letting you rebuild a development environment from a known state. Microsoft's [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) calls source control the single source of truth for solution assets. Uploading zip files after production edits gives you none of that; see [source control](source-control.md).

**Small, intentional deployment boundaries.** Scope a release to the components that change and depend on each other. Microsoft's [solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [organising solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance explains why unchanged components shouldn't be redeployed and why splitting everything creates publisher, dependency and layering problems. Match boundaries to ownership and release cadence; see [environments and solutions](environments-and-solutions.md) and [solutions and branching](solutions-and-branching.md).

**Managed downstream by default.** Development uses unmanaged solutions so makers can edit them. Test and production should receive managed solutions built from source, as Microsoft recommends in [moving from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm). That makes effects explicit but isn't harmless: imports can overwrite unmanaged customisations, upgrades can remove components, and uninstalling can delete data in custom tables or columns.

**Build once, deploy many.** A build turns one commit into a numbered package; promotion selects that package for the next environment, applies its settings and records the result. Rebuilding for test, UAT and production breaks the evidence chain because dependency versions, generated assets or hooks may differ. See [builds and release artefacts](build-and-artifacts.md).

**Immutable and reproducible artefacts.** Build-once works only if the package can't be rewritten after success and is identified by more than a moving branch. Record source commit, tool versions and inputs, pin what you control, and retain the promoted package so deployment never rebuilds. Hosted runner updates and floating CLI or dependency versions cause silent differences.

**Environment-specific settings outside source.** The same package must work with test connections in test and production connections in production. Connection references, variable values, process owners and secrets belong with the target or CI platform. A default template may live in source, but live credentials and tenant identifiers mustn't. Secrets committed to Git stay in history. See [deployment settings](deployment-settings.md).

### Automation, access and evidence

**Automate mechanics, keep judgement for risk.** Automation reliably exports, packs, applies settings, imports in order and records results. People judge business risk, test evidence and release timing. A gate that asks a busy approver to approve routine deployments with no risk summary teaches everyone to click without reading; good gates show the change, evidence and target.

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

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) as the starting point. ALM4Dataverse implements several of these principles as shared automation: EXPORT captures reviewed source in the branch; BUILD creates a numbered immutable package from the reviewed commit and can run Solution Checker and optional deployment validation; DEPLOY promotes that exact build with target-specific connection references, environment values, process owners and identities, installs managed solutions by default in dependency order and applies configured configuration data, assets, hooks, Fabric and Power BI workspaces, Bicep or Terraform modules, SharePoint PnP templates and post-deployment verification; IMPORT synchronises development from source and stays off production paths. Provider environment approvals and exclusive locks, tags, release records, deployment pointers and reports, and **PREVIEW** Environment Analysis comparison (read-only and possibly incomplete or incorrect) provide the audit trail, while guided setup, `alm-config.psd1` and the `alm4d` CLI keep configuration, values, callers and shared `repository` and `ref` pins reviewable.

Each application repository stays thin — configuration, unpacked solutions, optional assets, data and hooks, and small generated callers pinned to the shared repository — so one shared implementation can be upgraded deliberately across applications, with platform and shared owners maintaining the framework and application teams owning their repositories, values and hooks; [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split. The framework doesn't enforce ownership, judgement or every control. Branch policies, functional testing, backups and recovery, role assignments, identity scoping, retention and hook safety stay with your team; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/). [Tools and building blocks](tools-and-building-blocks.md) lists the underlying tasks, actions, CLIs and community tools.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for mapping these principles to controls, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides branch policies and build validation for review, environments with approvals, checks and exclusive locks for separation of duties, protected service connections and variable groups or Key Vault-backed groups, pipeline artefacts and retention for build-once delivery, and deployment history and logs. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To map each principle to an inspectable control you would build and maintain generated callers, configuration validation and branch mapping, numbered build-once packaging with dependency ordering and manifests, target settings and connection and identity handling, ordered data, Fabric, Azure infrastructure, SharePoint and hook steps, drift comparison and retained evidence, and a setup and upgrade process for shared templates and pinned tools. Your team still restricts bypass permissions and secret access, owns role design, smoke checks, retention decisions and recovery drills.

### Custom GitHub Actions workflow

GitHub Actions provides rulesets and CODEOWNERS for review, environment protection rules and deployment policies with reviewers where the plan supports them, OpenID Connect federation, least-privilege workflow permissions and concurrency controls, immutable artefacts or Releases, and run logs and deployment history. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To map each principle to an inspectable control you would build and maintain generated workflows, configuration validation and branch mapping, immutable build numbering and dependency ordering, deployment settings and connection and identity handling, ordered data, Fabric, infrastructure, SharePoint and hook steps, evidence reports and drift comparison, plan-aware approval handling unless your plan enforces reviewers, and a setup and upgrade process for your workflows and pinned actions. Your team still defines protected-branch bypasses, role ownership, smoke checks, retention and recovery drills.

## References and implementation resources

### Microsoft ALM and deployment guidance

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) and [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - environments, solutions, source control, branching, publisher ownership, dependencies, lifecycle actions and licensing context.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - recommended path to managed deployment layers outside development.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.

### Git integration and provider automation

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - native solution syncing with Azure DevOps and GitHub.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - supported provider tasks and actions for export, build, deployment and checker analysis.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - official deprecation status.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, setup and boundaries of the primary route.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - provider tasks, actions, CLIs and community tools, including Fabric CLI, fabric-cicd, Bicep and PnP PowerShell, used to implement these controls.

### Security, approvals and source protections

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - pipeline security model, protected resources, environments and approvals.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - least-privilege tokens, pinning, required reviewers and environment protection rules.

## Related reading

- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
