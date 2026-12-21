---
description: "Eleven principles for trustworthy Power Platform delivery and who owns each control, with ALM4Dataverse implementation and custom-route comparisons."
---

# Principles, ownership and assessment for trustworthy delivery

Most ALM failures in Power Platform and Dynamics 365 aren't caused by a missing pipeline step. They come from decisions nobody made explicit: who may change production, packages rebuilt differently per environment, connection references edited by hand after deployment. I've seen each end in an incident call where restoring an environment loses a day of business data.

These principles are the control points that make a release trustworthy. Use them to design a process or to compare routes fairly; to assess an existing process, follow [Assessing an existing process](assessing-an-existing-process.md). The common shortcuts are summarised in the [anti-patterns overview](anti-patterns.md).

![Numbered control points for a trustworthy release, from source of truth through build, approval, deployment, evidence and recovery](assets/diagrams/alm-principles.svg)

*Figure 1. Control points of a trustworthy release: intent is recorded, packages are built once, risk is reviewed, and outcomes are observable and recoverable.*

Figure 1 groups the control points along a numbered path from reviewed intent to recovery, not a waterfall. Teams adopt the rules in any order and revisit them as the application and platform change. The eleven principles below turn them into practical controls, each needing an owner, a visible practice and evidence.

## Eleven principles for trustworthy delivery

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

**One source of truth.** Reviewed Git source describes solutions, configuration and deployment assets, with a commit, reviewer and history for every change, and lets you rebuild a development environment from a known state. Microsoft's [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) calls source control the single source of truth for solution assets. See [repository structure](repository-structure.md).

**Small, intentional deployment boundaries.** Scope a release to the components that change and depend on each other. Microsoft's [solution segmentation](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) and [organising solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) guidance explains why redeploying unchanged components adds risk and why splitting everything creates publisher, dependency and layering problems; see [environment topology](environment-topology.md) and [solutions and branching](solutions-and-branching.md).

**Managed downstream by default.** Development uses unmanaged solutions so makers can edit them; test and production receive managed solutions built from source, as Microsoft recommends in [moving from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm). Imports can overwrite unmanaged customisations, upgrades can remove components, and uninstalling can delete data in custom tables or columns.

**Build once, deploy many.** A build turns one commit into a numbered package; promotion selects that package for the next environment, applies its settings and records the result. Rebuilding for test, UAT and production breaks the evidence chain because dependency versions, generated assets or hooks may differ; see [the build process](build-process.md) and [artefact management](artifact-management.md).

**Immutable and reproducible artefacts.** Build-once works only if the package can't be rewritten after success and is identified by more than a moving branch. Record the source commit, tool versions and inputs, pin what you control, and retain the promoted package so deployment never rebuilds. Floating CLI or dependency versions cause silent differences; [dependencies and pinning](dependencies-and-pinning.md) covers the controls.

**Environment-specific settings outside source.** The same package must work with test connections in test and production connections in production. Connection references, variable values, process owners and secrets belong with the target or CI platform. A default template may live in source, but live credentials and tenant identifiers must not, and secrets committed to Git stay in history. See [settings and secrets](settings-and-secrets.md), [connections and connection references](connections-and-connection-references.md) and [deployment identities](deployment-identities.md).

### Automation, access and evidence

**Automate mechanics, keep judgement for risk.** Automation exports, packs, applies settings, imports in order and records results reliably. People judge business risk, test evidence and release timing. A gate that asks a busy approver to approve routine deployments without a risk summary teaches everyone to click without reading; good gates show the change, evidence and target.

**Least privilege.** Makers need development access, not production System Administrator rights. A deployment identity needs permission to import into its targets, not tenant-wide administration, and approvers need authority to approve, not the ability to rewrite the package. Least privilege limits what accidents, scripts or stolen tokens can affect; see [release supply chain security](release-supply-chain.md).

**Approvals separated from deployment mechanics.** Technical success, validation and approval answer different questions: the pipeline ran, checks met criteria, and an accountable person accepted the remaining risk. Approval lives on a protected environment or stage control, not a notification, and ordinary contributors mustn't bypass it. Define who approves, what they see and how urgent fixes work; see [approvals and promotion](approvals-and-promotion.md).

**Observability and evidence.** A trustworthy process records source commit, build identity, validation results, approver, target, previous and new state, outcome and post-deployment health signals, which shortens incident diagnosis and supports improvement. Microsoft's [Well-Architected guidance on safe deployments](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) connects validation, progressive exposure and observable recovery. See [artefact management](artifact-management.md) and [governance and operations](governance-and-operations.md).

**Honest recovery.** Redeploying an older package isn't a backup: it may not install over a newer solution, can't restore data deleted by an upgrade or migration, and may not remove components the failed release created.

A recovery plan states what can be reversed, what needs a forward fix, what requires environment restore, the acceptable data loss, who authorises a restore and how it was tested. See [recovering from a failed deployment](recovery.md).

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

AI assistants and agents act on someone's behalf, but they cannot be accountable owners. When generated changes and automated helpers enter delivery, keep a human owner for the tool, its identity and the change it produces. Do not treat an approval click as proof that someone assessed the risk; scope the access and checks so a mistaken or uncomprehending confirmation cannot reach production on its own. [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) covers that design.

## Common anti-patterns and what they cost

Anti-patterns stick around because they feel faster under pressure, then cost you in a failed import, an audit question or an incident. The ten common ones — editing production directly, desktop zip releases, rebuilding per environment, secrets in Git, giant solutions, unmanaged downstream, broad credentials, approval after deployment, import-as-success, solutions-only thinking — each trade a missing control for short-term convenience.

Each has a full entry in the [anti-patterns section](anti-patterns.md), covering what it looks like, why it's tempting, what it costs, how to spot it and where to start fixing it.

> [!WARNING]
> **Look for the missing control, not just the tool.** A manual hotfix, an old zip or a
> successful import becomes dangerous when nothing records the source, the exact build,
> or who accepted the risk.

You can assess an existing process against these principles by tracing one real change end to end and placing it on a maturity scale: see [Assessing an existing process](assessing-an-existing-process.md). Fix the weakest control first; a staged plan beats a redesign.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse turns the principles into one shared delivery path. In guided setup you configure the application once — solutions, branches and environments, values, identities — and the preview creates `alm-config.psd1` plus generated workflow and pipeline files for review. The shared implementation is pinned in that file by `repository` and `ref`; choose a release tag for production.

Reviewed source then builds once into an immutable package at BUILD, DEPLOY binds each target's settings and connections, and tags, logs and reports evidence every step. To configure this, run guided setup for each application and commit its `alm-config.psd1`. Judgement, testing, backups and retention stay yours. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Neither platform enforces ALM principles for you. Both give you the hooks to enforce them yourself. The minimum viable version in either pipeline is protected branches, a build that produces one named artefact from the reviewed commit, per-environment approvals before production, identities scoped per target, and logs and artefacts retained as evidence.

```yaml
# GitHub Actions — least-privilege job permissions are a one-line version of several principles
permissions:
  contents: read
  id-token: write   # only jobs that federate to Entra should ask for this
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - uses: actions/upload-artifact@<full-commit-sha>
        with: { name: ContosoCore, path: ./out/ContosoCore.zip }
```

On Azure DevOps the equivalents are branch policies with build validation, environment approvals and exclusive locks, and pipeline artefacts with retention aligned to your audit window. Everything beyond that skeleton — rendering target settings, binding connection references, ordering data and hooks, producing evidence — is pipeline code you write and maintain.

## References and implementation resources

### Platform automation and Git integration

- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions for export, build, deployment and checks.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - the `pac` interfaces for ALM4Dataverse and custom pipeline routes.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) and [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) - native syncing context and deprecation status.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, setup and boundaries of the primary route.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools used across the guide.

### Microsoft ALM principles and governance

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - scope of ALM and its core disciplines.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) - solution lifecycle and managed deployment layers.
- [Supporting team development](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) and [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - developer isolation, environment separation and service update stations.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.
- [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy), [managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - tenant strategy, feature and licence conditions.

### Security, approvals and source protections

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - security model, protected resources, approvals and checks.
- [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) - reviewers, build validation and branch controls in Azure Repos.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - least-privilege tokens, pinning and required reviewers.
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branch protection in GitHub.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Assessing an existing Power Platform ALM process](assessing-an-existing-process.md)
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md)
- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Power Platform environments, roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
- [Glossary](glossary.md)
