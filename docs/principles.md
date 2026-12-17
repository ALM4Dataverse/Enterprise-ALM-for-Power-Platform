---
description: "The principles behind trustworthy Power Platform releases: one source of truth, managed deployment, clear ownership, evidence, and recovery."
---

# Power Platform ALM principles and best practices

Most ALM failures in Power Platform and Dynamics 365 are not caused by a missing pipeline
step. They come from decisions nobody made explicit: who may change production, packages
rebuilt differently per environment, connection references edited by hand after
deployment, or discovering during an incident that restoring an environment loses a day
of business data.

The principles below are the control points that make a release trustworthy. They apply
whether a team uses manual exports, Power Platform Pipelines, custom Azure DevOps or
GitHub pipelines, or ALM4Dataverse. Use them to design a process, compare approaches
fairly, or assess an existing process without starting over.

![Numbered control points for a trustworthy release, from source of truth through build, approval, deployment, evidence and recovery](assets/diagrams/alm-principles.svg)

*Figure 1. Control points of a trustworthy release: intent is recorded, packages are built once, risk is reviewed, and outcomes are observable and recoverable.*

Figure 1 groups the control points into eight rules along a numbered path from reviewed
intent to recovery, not a waterfall. Teams adopt the rules in any order and revisit them
as the application and platform change; the tables below separate the same ideas into
eleven practical principles, each needing an owner, a visible practice and evidence.

## Core principles for trustworthy delivery

| Principle | What it means in practice | Failure when missing |
| --- | --- | --- |
| One source of truth | Reviewed Git source describes the intended solution state; environments are targets | The design lives in one environment and cannot be reviewed or rebuilt |
| Small, intentional deployment boundaries | Each release packages a coherent minimal set of components with explicit dependencies | Large risky imports and unrelated changes coupled together |
| Managed downstream by default | Non-development environments receive managed solutions built from source | Drift, uncontrolled unmanaged layers and difficult upgrades |
| Build once, deploy many | The same numbered package is promoted to every environment | Rebuilds never tested with their target settings |
| Immutable and reproducible artifacts | A build records inputs and tools and cannot change after success | The same version identifier means different content |
| Environment-specific settings outside source | Connections, values, secrets and process owners are applied per target | Credentials leak into Git, or wrong values reach production |
| Automate mechanics, keep judgement for risk | Pipelines repeat routine steps; people decide whether a risky change proceeds | Transcription errors and rubber-stamp approval |
| Least privilege | People and pipeline identities get only the access their role needs | A stolen token or careless branch change alters production |
| Approvals separated from deployment mechanics | An accountable person or group approves explicitly before deployment | Deployments happen without anyone accepting risk |
| Observability and evidence | Logs, deployment records, drift reports and checks are retained and reviewed | Nobody can say what runs where or who approved it |
| Honest recovery | Recovery is planned and tested, recognizing that rollback is not always possible | The team expects an older package to undo an upgrade |

### Source, packaging and promotion

**One source of truth.** Source control should hold the authoritative, reviewable
description of solutions, configuration and deployment assets, giving every change a
commit, branch, reviewer and history and allowing a development environment to be rebuilt
from a known state. Microsoft's
[ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) calls source
control the single source of truth for solution assets. Uploading zip files after
production edits provides none of that; see [source control](source-control.md).

**Small, intentional deployment boundaries.** Scope a release to the components that
change and depend on each other. Microsoft's guidance on
[solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm)
and [organizing solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions)
explains why unchanged components should not be redeployed and why splitting everything
creates publisher, dependency and layering problems. Match boundaries to ownership and
release cadence; see [environments and solutions](environments-and-solutions.md).

**Managed downstream by default.** Development uses unmanaged solutions so makers can
edit; test and production should receive managed solutions built from source, as
Microsoft recommends in
[moving from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm).
Managed deployment makes effects explicit but is not harmless: imports can overwrite
unmanaged customizations, upgrades can remove components, and uninstalling can delete data
in custom tables or columns.

**Build once, deploy many.** A build turns one commit into a numbered package; promotion
selects that package for the next environment, applies its settings and records the
result. Rebuilding for test, UAT and production breaks the evidence chain because
dependency versions, generated assets or hooks may differ. Power Platform Pipelines
deploys one stored artifact sequentially; custom pipelines and ALM4Dataverse use an
explicit build artifact. See [build and artifacts](build-and-artifacts.md).

**Immutable and reproducible artifacts.** Build-once is meaningful only if the package
cannot be rewritten after success and is identified by more than a moving branch. Record
the source commit, tool versions and inputs, pin what you control, and retain the
promoted package so deployment never rebuilds. Hosted runner updates and floating CLI or
dependency versions cause silent differences.

**Environment-specific settings outside source.** The same package must work with test
connections in test and production connections in production. Connection references,
variable values, process owners and secrets belong with the target or CI platform; a
default template may live in source, but live credentials and tenant identifiers must
not. Secrets committed to Git remain in history. See
[deployment settings](deployment-settings.md).

### Automation, access and evidence

**Automate mechanics, keep judgement for risk.** Pipelines are reliable at exporting,
packing, applying settings, importing in order and recording results. People judge
business risk, test evidence and release timing. A gate that asks a busy approver to
approve routine deployments with no risk summary teaches everyone to click without
reading; good gates show the change, evidence and target.

**Least privilege.** Makers need development access, not production System
Administrator rights. A deployment identity needs permission to import into its targets,
not tenant-wide administration. Approvers need authority to approve, not the ability to
rewrite the package. Least privilege limits what accidents, scripts or stolen tokens can
affect; see [security and governance](security-governance.md).

**Approvals separated from deployment mechanics.** Technical success, validation and
approval answer different questions: the pipeline ran, checks met criteria, and an
accountable person accepted the remaining risk. Approval lives on a protected environment
or stage control, not a notification, and ordinary contributors must not bypass it.
Define who approves, what they see and how urgent fixes work before an incident tests the
process.

**Observability and evidence.** A trustworthy process records the source commit, build
identity, validation results, approver, target, previous and new state, outcome and
post-deployment health signals automatically. That evidence shortens incident diagnosis
and supports improvement. Microsoft's
[Well-Architected guidance on safe deployments](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments)
connects validation, progressive exposure and observable recovery.

**Honest recovery.** Redeploying an older package is not a backup. An older solution may
not install over a newer one, cannot restore data deleted by an upgrade or migration, and
may not remove components the failed release created; unmanaged layers, connection
changes and hooks add further state. A recovery plan states what can be reversed, what
needs a forward fix, what requires environment restore, the acceptable data loss, who
authorizes a restore and how the plan was tested. See
[approvals and recovery](approvals-recovery.md).

## Common anti-patterns and what they cost

Anti-patterns persist because they feel faster under pressure. Their cost appears later,
in a failed import, an audit question or an incident.

| Anti-pattern | Why it appears | Consequence | First fix |
| --- | --- | --- | --- |
| Editing production directly | A fix feels urgent and a maker has access | Production diverges from source; the next managed import conflicts with the edit | Remove maker write access and create a fast hotfix path |
| Desktop zip releases | A maker exports a file to whoever can import | No review, unknown contents, lost versions and no deployment record | Put source in a shared repository and build it in a pipeline |
| Rebuilding for every environment | Each stage is treated as its own release | The package tested is not the package deployed | Promote one build identity and apply target settings at deployment |
| Target values in source or secrets in Git | Expedient early on | Credential exposure, wrong-environment deployments and painful rotation | Move values to CI environment or variable-group stores |
| One giant solution or uncontrolled splitting | Nobody owns deployment boundaries | Slow imports, coupled releases and layering conflicts | Segment tables and group components by lifecycle and ownership |
| Unmanaged customizations downstream | A quick production change seems easier than a release | Upgrades conflict, drift grows and the source of truth blurs | Track exceptions, move changes into source and deploy managed |
| Broad, long-lived pipeline credentials | The shortest path through setup | One token can change many environments; rotation breaks everything | Scope identities per environment and prefer federated credentials |
| Approval after deployment or automatic approval | The gate was added late or misunderstood | Production changes without anyone accepting the risk | Move the gate before deployment on a protected environment |
| Treating a successful import as a working release | Automation reports success and everyone moves on | Users find the defect; test evidence is missing | Add post-deployment smoke checks and acceptance criteria |

The diagram contrasts the mechanics of these anti-patterns with a controlled flow. It
does not claim every manual step is wrong; it shows where risk moves when review, target
settings and evidence are built into the path.

```mermaid
flowchart LR
    subgraph risky["Rebuild and hand off"]
        A1["Maker edits a shared environment"] --> A2["Export a zip to a desktop"]
        A2 --> A3["Rebuild for each target by hand"]
        A3 --> A4["Import succeeds and release is declared done"]
        A4 --> A5["Failure leaves no clear recovery path"]
    end
    subgraph controlled["Review, build once and promote"]
        B1["Small change on a branch"] --> B2["Reviewed commit in source control"]
        B2 --> B3["Numbered immutable build with pinned inputs"]
        B3 --> B4["Validation and risk approval before promotion"]
        B4 --> B5["Same build deployed with target settings"]
        B5 --> B6["Post-deployment checks and recorded evidence"]
    end
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    class A1,A2,A3,A4,A5 warn
    class B1,B2,B3,B5,B6 core
    class B4 accent
```

## Who owns what

Principles without owners are wishes. Ownership means someone is accountable for the
decision and its outcome, even when many people perform the work. Small teams may
combine roles; every row should still have a named accountable owner.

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

## How common approaches meet these principles

No approach satisfies every principle automatically. The table shows what each supplies
and what it leaves to the team.

| Approach | What it provides | Limits and obligations |
| --- | --- | --- |
| Manual export and import | Any topology or solution set an operator can reach by hand | No enforced record or review; manual target values; recovery depends on backups and memory |
| Dataverse Git integration | Maker-friendly syncing of solutions with Azure DevOps or GitHub, branches and pull requests | Not a deployment engine; recommended for developer environments, with managed builds and deployment handled by pipelines |
| Power Platform Pipelines | Export once, sequential managed deployment, prevalidation of connections and variables, stored artifacts, optional delegated approvals | Managed targets required, one development environment per solution, one solution per deployment, no data, limited import control |
| Custom Azure DevOps or GitHub pipelines | Full control of review, packaging, target settings, identities, approvals and evidence using PAC CLI, Build Tools or GitHub Actions | Team owns pipeline code, pinning, token scopes, retries, error handling, platform changes and maintenance |
| Other accelerators and scripts | May package useful conventions and provider integration | Support varies; the ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

### Manual export and import

Manual deployment can follow these principles when a team is disciplined about publisher,
checklist and approver, but nothing enforces that discipline. It cannot easily prove which
source produced a package, depends on someone remembering target values, and collapses
export, import and verification into one step. It can be a deliberate interim stage for a
small, low-change app.

### Dataverse Git integration

Built-in Git integration brings source control into Power Apps, letting makers commit,
branch and sync with Azure DevOps or GitHub. It is a useful on-ramp for citizen developers
and fusion teams and supports short-lived environments rehydrated from source. Its
boundary is deployment: Microsoft recommends pairing it with managed builds and Power
Platform Pipelines or provider pipelines. File format and code-first considerations are
covered in the
[Git integration overview](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview).

### Power Platform Pipelines

Power Platform Pipelines exports the solution when a maker requests deployment, stores the
artifact in the pipelines host, validates connections and environment variables and
deploys the same managed artifact through sequential stages. Delegated deployments let an
approver deploy under a service principal instead of the maker's identity. Targets must be
managed environments with enforcement rolling out from October 2026, a solution uses one
development environment, deployments cover one solution without table data, and
cross-tenant deployment is not supported. See
[Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines).

### Custom Azure DevOps or GitHub pipelines

A custom pipeline can implement every principle here or violate every one. It can run on
pull requests, build immutable packages, resolve target settings from a secret store,
require approval and publish evidence. It also makes the team responsible for dependency
pinning, token scopes, retries, partial imports and platform changes. Power Platform Build
Tools and Microsoft's GitHub Actions provide building blocks; the
[custom pipeline reference map](custom-pipeline-reference.md) lists them by stage.

### How ALM4Dataverse approaches this

ALM4Dataverse encodes several principles in shared Azure DevOps and GitHub automation.
EXPORT writes solution source and increments versions into an application branch, BUILD
creates a numbered immutable package, DEPLOY promotes that build using target-specific
connection references, environment values and process owners and installs managed
solutions by default, and IMPORT synchronizes a development environment from source.
Approvals use provider environment controls; Git tags and release records preserve
deployment history; optional Solution Checker analysis and deployment validation add
checks before promotion.

The framework does not supply judgement or the whole operating model. Branch policies,
functional testing, backups and recovery, identity scoping, secret rotation, retention and
hook safety remain the team's responsibility, as listed in
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). For branch mapping see
[branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/); for deployment mechanics see
[deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Assessing an existing process

Pick one application that matters and trace one recent change from request to production.
Record who performed each stage, what evidence it left and how the team would know if it
went wrong, then place the process on a simple maturity scale.

| Level | Characteristics | Typical risk | Next step |
| --- | --- | --- | --- |
| Ad hoc | Changes go straight to environments; steps live in people's heads | High; surprises are normal | Separate development from production and share solution source |
| Repeatable | A documented path exists, but checks, settings and evidence are partly manual | Medium; outcomes vary under pressure | Automate packaging and target settings; require pull requests |
| Controlled | Builds are immutable, promotions use approvals, identities are scoped and validation is required | Lower; failures are usually caught before production | Add post-deployment verification, drift comparison and recovery tests |
| Measured and improving | Lead time, failure rate, recovery tests and drift are tracked and reviewed | Managed; risk is understood and reduced | Use metrics to simplify gates and fix root causes |

Questions that reveal the real state of a process:

- Can you name the exact source commit behind the production build without relying on
  memory or a solution version number?
- Could you rebuild a development environment from source today?
- Where do production connection IDs and secrets live, and who can read them?
- Who can deploy to production, who can approve, and are those different people?
- If deployment fails halfway, is there an idempotent retry path and a tested recovery
  decision, or a plan to import the previous zip?
- How do you know production matches the approved build, and who owns retention?

Focus the first improvement on the weakest control point that carries real risk: source
control before approval matrices, and immutable builds and target settings before more
documentation.

## Trade-offs and limits of these principles

These principles are a direction, not a free lunch. Smaller boundaries can increase
dependency coordination; managed-only downstream environments can feel slower than direct
production edits, which is why an urgent-fix path matters; mandatory reviewers can become
a ritual when review information is poor. Reproducibility has limits because hosted runners,
platform releases and external services change independently, and logs or artifacts may
contain sensitive details needing access control and cleanup. These principles also do not
replace testing: a managed solution can be deployed perfectly and still break a business
process because nobody verified its behavior. The
[testing and validation page](testing-validation.md) turns these control points into
concrete checks.

## Putting the principles into practice

A staged adoption plan is usually more durable than a redesign.

| Horizon | Focus | Evidence of progress |
| --- | --- | --- |
| First 30 days | Separate development from production, create a custom publisher, put source in a shared repository, limit production write access | One reviewed change reached test from source; production changes only through deployment |
| Days 31 to 60 | Build a numbered package from a commit, move target settings and secrets to CI, add static checks, require validation before merge | The same build identity reached test and production; a target value changed without editing source |
| Days 61 to 90 | Add human approval on a protected production environment, post-deployment checks, drift comparison, recovery tests and retention | A simulated failure was recovered or forward-fixed; the team can show who approved what |

The order can change with risk and licensing; a maker-led app may begin with Power
Platform Pipelines and add controls as it grows.

```mermaid
flowchart TB
    Change["Change request or defect"] --> Review["Reviewed source commit"]
    Review --> Package["Numbered build with pinned inputs"]
    Package --> Gate["Checks and risk approval"]
    Gate --> Release["Deployment with target settings"]
    Release --> Verify["Post-deployment verification and monitoring"]
    Verify --> Evidence["Release record and drift evidence"]
    Evidence --> Improve["Retrospective and control improvements"]
    Improve --> Change
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef dark fill:#0a3d2e,stroke:#0a3d2e,color:#ffffff
    class Review,Package,Release core
    class Gate,Verify accent
    class Evidence,Improve dark
```

Figure 2 shows the feedback loop behind these horizons: evidence from each release should
improve the controls for the next.

## References and custom-pipeline building blocks

### Microsoft ALM principles and governance

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) — governance, development and maintenance disciplines that define ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, branching, automation and licensing context.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — unmanaged versus managed solutions, publisher ownership, dependencies and lifecycle actions.
- [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — recommended path to managed deployment layers outside development.
- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) — developer isolation, branching and component conflict considerations.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) — separation of development, test and production and service update station effects.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and rollback planning.
- [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) — organizational adoption guidance.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — environment types, groups, default environment routing and managed environments.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — feature and license conditions that affect governance designs.
- [Center of Excellence Starter Kit](https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit) — tenant-level inventory, policy and ALM visibility tooling.
- [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) — dated deprecations including unmanaged developer environments and Dataverse for Teams environments.

### Pipelines, Git integration and provider automation

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — artifact export and sequential promotion, managed target requirements and current limitations.
- [Set up pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) — host and environment configuration.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — deployment history, approvals, retries and managed environment enforcement.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment identities and approval separation.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated pre-export, pre-approval and pre-deployment steps.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native solution syncing with Azure DevOps and GitHub.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — supported provider tasks and actions for export, build, deployment and checker analysis.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [pipeline commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) — the underlying `pac` interfaces.
- [Power Platform Build Tools repository](https://github.com/microsoft/powerplatform-build-tools) and [Power Platform Actions repository](https://github.com/microsoft/powerplatform-actions) — source and issue tracking for Microsoft's tasks and actions.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — official deprecation status.

### Security, approvals and source protections

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — security model, protected resources and pipeline permissions.
- [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — environments, approvals and checks in Azure Pipelines.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — reviewers, build validation and branch controls in Azure Repos.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) — least-privilege tokens, pinning, script injection and runner hardening.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — required reviewers, wait timers and environment protection rules.
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branch protection models in GitHub.

## Related reading

- [Power Platform and Dynamics 365 ALM guide](overview.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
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
- [Glossary](https://alm4dataverse.github.io/stable/concepts/glossary/)
