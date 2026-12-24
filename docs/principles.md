---
description: "Eleven principles behind a trustworthy Power Platform release, one accountable owner for each control, and a way to assess your process with one change."
---

# Principles and ownership

Most ALM failures in Power Platform and Dynamics 365 aren't caused by a missing pipeline step. They come from decisions nobody made explicit: who may change production, packages rebuilt differently per environment, connection references edited by hand after deployment. I've seen each end in an incident call where restoring an environment loses a day of business data.

![Numbered control points for a trustworthy release, from source of truth through build, approval, deployment, evidence and recovery](assets/diagrams/alm-principles.svg)

*Figure 1. Control points of a trustworthy release: intent is recorded, packages are built once, risk is reviewed, and outcomes are observable and recoverable.*

## Eleven principles

| Principle | What it means in practice | Failure when missing |
| --- | --- | --- |
| One source of truth | Reviewed Git source describes the intended solution state; environments are targets | The design lives in one environment and cannot be reviewed or rebuilt |
| Small, intentional deployment boundaries | Each release packages a coherent minimal set of components with explicit dependencies | Large risky imports and unrelated changes coupled together |
| Managed downstream by default | Non-development environments receive managed solutions built from source | Drift, uncontrolled unmanaged layers and difficult upgrades |
| Build once, deploy many | The same numbered package is promoted to every environment | Rebuilds never tested with their target settings |
| Immutable and reproducible artefacts | Record inputs and tools; protect the published package against replacement | The same version identifier means different content |
| Environment-specific settings outside source | Connections, values, secrets and process owners are applied per target | Credentials leak into Git, or wrong values reach production |
| Automate mechanics, keep judgement for risk | Automation repeats routine steps; people decide whether a risky change proceeds | Transcription errors and rubber-stamp approval |
| Least privilege | People and pipeline identities get only the access their role needs | A stolen token or careless branch change alters production |
| Approvals separated from deployment mechanics | An accountable person or group approves explicitly before deployment | Deployments happen without anyone accepting risk |
| Observability and evidence | Logs, deployment records, drift reports and checks are retained and reviewed | Nobody can say what runs where or who approved it |
| Honest recovery | Recovery is planned and tested, recognising that rollback is not always possible | The team expects an older package to undo an upgrade |

### The ones people argue about

**Automate mechanics, keep judgement for risk.** Automation exports, packs, applies settings, imports in order and records results reliably. People judge business risk, test evidence and release timing. A gate that asks a busy approver to approve routine deployments without a risk summary teaches everyone to click without reading; good gates show the change, evidence and target.

**Honest recovery.** Redeploying an older package isn't a backup: it may not install over a newer solution, can't restore data deleted by an upgrade or migration, and may not remove components the failed release created.

A recovery plan states what can be reversed, what needs a forward fix, what requires environment restore, the acceptable data loss, who authorises a restore and how it was tested. See [recovering from a failed deployment](recovery.md).

Managed downstream is the default. A [dataflow](components/dataflows.md) may justify a tightly scoped exception. Record who owns it, which components it covers and when you will review it.

## One accountable owner per control

Principles without owners are wishes. Ownership means someone is accountable for the decision and its outcome, even when many people do the work. Small teams may combine roles; every row should still have a named accountable owner.

| Activity or control | Accountable role | What good looks like |
| --- | --- | --- |
| Publisher, prefix and solution boundaries | Solution architect or technical lead | One publisher per application; boundaries aligned to ownership and lifecycle |
| Branching policy and repository protection | Development lead | Protected release branches, required reviews and documented branch purpose |
| Maker and developer changes | Makers and developers | Changes in the right environment and branch, reviewed before integration |
| Shared automation, templates and hooks | Platform or release engineering | Versioned shared code, owned hooks, reviewed changes, pinned dependencies |
| Environments, access and capacity | Power Platform administrator | Topology documented, types and groups consistent, access reviewed, capacity monitored |
| Identities, secrets and target settings | Platform administrator with security | Per-environment identities, scoped roles, federated credentials where possible, values validated per target |
| Validation and approvals | Quality lead and release manager | Checks mapped to risk, results visible at the gate, named approvers, failures block promotion |
| Backup, restore drills, incident response and audit | Platform administrator with governance | Retention understood, restore steps tested, escalation documented, evidence searchable |
| AI assistants, MCP tools and generated changes | Platform team with security; application team for outputs | Approved and pinned tools, scoped identities, changes reviewed as source, no self-approval, residual risk owned |

> [!IMPORTANT]
> **Name one accountable owner per control.** Ownership covers branch protection, build definitions, environment settings, approvals, secrets and recovery testing. Shared responsibility without a named owner is where controls lapse.

AI assistants act on someone's behalf. They can't be accountable owners, so keep a named person responsible for the tool, its access and the changes it produces.

## Assess what you have

You cannot improve a delivery process you have not actually seen. Interviews produce the process as described. Tracing one real change produces the process as it happens: who touched what, which steps were manual or skipped under pressure, and what evidence survived.

Judge evidence, not intentions. A team that says "we always build once" while production runs a different ZIP from the one that passed test has an ad hoc process with confident narration. The questions here are written to be answerable from artefacts — commits, build records, deployment history, approvals — rather than from memory. Where the evidence is missing, that absence is itself the finding.

Pick one application that matters and one recent change that reached production. Follow it from request to release, then place the process on this scale:

| Level | Characteristics | Typical risk | Next step |
| --- | --- | --- | --- |
| Ad hoc | Changes go straight to environments; steps live in people's heads | High; surprises are normal | Separate development from production and share solution source |
| Repeatable | A documented path exists, but checks, settings and evidence are partly manual | Medium; outcomes vary under pressure | Automate packaging and target settings; require pull requests |
| Controlled | Builds are immutable, promotions use approvals, identities are scoped and validation is required | Lower; failures are usually caught before production | Add post-deployment verification, drift comparison and recovery tests |
| Measured and improving | Lead time, failure rate, recovery tests and drift are tracked and reviewed | Managed; risk is understood and reduced | Use metrics to simplify gates and fix root causes |

Questions that reveal the real state of a process:

- Can you name the exact source commit behind the production build without relying on memory?
- Could you rebuild a development environment from source today, and where do production secrets live?
- Who can deploy to production, who can approve, and are those different people?
- If deployment fails halfway, is there an idempotent retry path and a tested recovery decision?
- How do you know production matches the approved build, and who owns retention?

Suppose the team can reproduce every build and show every approval, but nobody has restored a backup. Mark build and promotion controlled and recovery unproven. Don't average them into a reassuring score. Give the service owner the first action: time a restore and demonstrate that somebody can complete normal work afterwards.

### Fix the weakest control first

Focus the first improvement on the weakest control point that carries real risk. Source control comes before approval matrices. Immutable builds and target settings come before more documentation. A staged plan is usually more durable than a redesign.

| Horizon | Focus | Evidence of progress |
| --- | --- | --- |
| First 30 days | Separate development from production, create a custom publisher, put source in a shared repository, limit production write access | One reviewed change reached test from source; production changes only through deployment |
| Days 31 to 60 | Build a numbered package from a commit, move target settings and secrets to CI, add static checks, require validation before merge | The same build identity reached test and production; a target value changed without editing source |
| Days 61 to 90 | Add human approval on a protected production environment, post-deployment checks, drift comparison, recovery tests and retention | A simulated failure was recovered or forward-fixed; the team can show who approved what |

The order can change with risk and licensing. Address your biggest risk first, and extend the plan as the team matures.

![Release learning loop from change request and reviewed source commit through a numbered build, checks and approval, deployment, verification, evidence and improvement](assets/diagrams/release-learning-loop.svg)

*Figure 2. The release learning loop: evidence from each release should improve the controls for the next one.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[See which controls it supplies and which you own](https://alm4dataverse.github.io/stable/concepts/responsibilities/). Judgement, testing, backups and retention stay yours.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - scope of ALM and its core disciplines.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — the approval, protection and evidence controls an assessment will look for.

## Related reading

- [The release that went wrong](release-story.md): see which of these controls helped.
- [Anti-patterns](anti-patterns.md): the shortcuts these principles replace.
- [Environments](environment-topology.md): the first decision to make.
