---
description: "Enterprise Power Platform ALM operations and reference: security, governance, supply chain, ALM4Dataverse tooling, and capability comparison for custom routes."
---

# Power Platform ALM operations and reference

Once a delivery process is running, the questions change. Can we trust what the pipeline is
allowed to do? Who approves access and reviews it? How do we spot drift or a failed
deployment? Who owns each environment, and what happens when something needs to change?
This section covers the security, governance and operating side of enterprise ALM. The book
implements these controls with ALM4Dataverse as the primary enterprise route on Azure DevOps
or GitHub Actions; each chapter's **Implementation with ALM4Dataverse** section gives the
concrete configuration, commands and limits, followed by a **Capability and extension
comparison** for custom Azure DevOps pipelines and custom GitHub Actions workflows.

## Security and governance

The pipeline is part of your security boundary because it holds identities that can change
production. Treat it accordingly.

- [Security, governance and operations](security-governance.md) is the hub, covering the
  trust boundaries around delivery, how ALM4Dataverse implements governance controls, and
  what the capability and extension comparison covers for custom provider routes.
- [Securing the release supply chain](release-supply-chain.md) covers trust boundaries,
  least-privilege permissions, federation, protecting configuration and code, runner
  integrity and artefact provenance.
- [Governance and operations](governance-and-operations.md) covers identity, environment
  and data governance, operating models and monitoring and responding to risky changes.

## Implementation and provider references

Each chapter's **Implementation with ALM4Dataverse** section maps working controls to
ALM4Dataverse configuration keys, operations, generated callers and `alm4d` commands,
grounded in the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) and
the [delivery pipeline overview](delivery-pipeline.md). Its **Capability and extension
comparison** then sets out the provider tasks, actions, service connections, approvals and
checks that custom Azure DevOps pipelines and custom GitHub Actions workflows provide
natively, and what you would have to extend or build to match ALM4Dataverse. Use the
references at the end of each chapter for the official controls that underpin them, and
[Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions,
CLIs and community tools involved.
[Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
covers the provider plan, runner, approval and cost differences behind the shared baseline.

## Adjacent technologies and building blocks

Operational and reference material spans more than Dataverse solutions. These guides cover
the technologies and tools deployed and governed alongside solutions through the same
release path:

- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) is the hub for
  Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates
  managed alongside Dataverse solutions.
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) covers
  workspace-scoped semantic models, reports, notebooks, lakehouses and data pipelines, and
  ALM4Dataverse support for `fab deploy` and `fabric-cicd`.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) covers Bicep and
  Terraform modules, remote state, target parameters, least-privilege identities and
  ordering relative to solution imports.
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) covers
  PnP provisioning templates, site URLs, permissions, idempotent application and
  post-provisioning verification.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
  catalogues the Microsoft and community tools that serve as building blocks across the
  book, including provider tasks and actions, PAC CLI, Fabric CLI, fabric-cicd, Bicep and
  PnP PowerShell.

## Related assessment and learning

- [Principles and assessment](principles.md) gives you a way to assess an existing process
  and decide which weak control to improve first.
- [Anti-patterns overview](anti-patterns.md) describes the common shortcuts that undermine
  security, evidence and control, with a page for each.
- [Approvals, promotion and recovery](approvals-recovery.md) covers the gate and recovery
  design that sits alongside governance.
- [Glossary](glossary.md) keeps the terminology straight across security, governance and
  provider tooling.

## What good looks like day to day

You have named owners for environments, identities, repositories, pipeline definitions
and secret stores. Production changes come from reviewed source and an approved immutable
build, not from a personal token or a manual edit. Developer and build identities can do
their jobs without tenant-wide administrator rights, and credentials are federated or
scoped per environment where possible. Logs and reports tell you what changed, who was
asked to approve it and what deployed. Backup and restore steps have been rehearsed.
Exceptions are documented, time-limited and reviewed. And when a control fails, you can
find out which one and why.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for setup, identities, approvals and the release contract. For this summary page, the operational and evidence tools are shared: the `alm4d` CLI covers identity, approval, environment, value and plan operations, and the **PREVIEW** project dashboard shows deployments and approvals. Optional COMPARE reports run read-only Environment Analysis as **PREVIEW** functionality that may be incomplete or incorrect, don't run hooks or change the environment, and report areas they can't assess.

Guided setup and `alm-config.psd1` keep target values out of source: Azure DevOps uses `Environment-<name>` variable groups and a Power Platform service connection with workload identity federation or client secret according to the connection, while GitHub uses environment variables, explicitly mapped stage secrets and OIDC or an application secret according to the generated workflow. Keep tenant-admin credentials off deployment stages and use the Power Platform admin centre or `pac admin` for environment backup, restore, copy, reset, metrics and tenant settings. The framework records build identities, tags, deployment pointers and deployment reports so you can trace what happened, but it doesn't choose your roles, approve changes, run restore drills, enforce every branch policy or manage environment lifecycle; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [security, governance and operations](security-governance.md) and [tools and building blocks](tools-and-building-blocks.md).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route and the implementation this book uses. The custom provider routes are compared here only on native capability: what Azure DevOps or GitHub Actions and Microsoft's Power Platform tooling provide for security, governance and operations, and what you would have to extend or build to match ALM4Dataverse. They remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides branch policies, environments with approvals, checks and exclusive locks, service connections, variable groups and Key Vault-backed groups, pipeline permissions, deployment history, pipeline artefacts and retention. Power Platform Build Tools tasks and the Power Platform CLI add export, unpack, pack, checker, import, upgrade, publish, data, portal, backup and admin operations. To match ALM4Dataverse's operational model you would build and maintain a shared configuration model and validation, generated callers, branch and environment mapping, numbered build-once packages with dependency ordering and manifests, target settings and connection and identity handling, ordered data, Fabric, Azure infrastructure, SharePoint and hook steps, evidence reports, a drift comparison equivalent to Environment Analysis, and a CLI and setup workflow for identity, approval, environment, value and plan operations. The team still owns role design, approval policy, secret rotation, retention choices and recovery drills.

### Custom GitHub Actions workflow

GitHub Actions provides rulesets and CODEOWNERS, protected branches, environments with protection rules and reviewers where the plan supports them, environment-scoped variables and secrets, OpenID Connect federation, least-privilege workflow permissions, pinned actions, artefacts, Releases, deployment history and run logs. Microsoft's Power Platform Actions and the Power Platform CLI cover the same broad solution, data, portal, check, backup and admin operations. To match ALM4Dataverse you would build and maintain configuration validation and generated workflows, branch and environment mapping, immutable build numbering and dependency ordering with manifests and dependency locks, deployment settings and connection and identity handling, ordered data, Fabric, infrastructure, SharePoint and hook steps, drift comparison and evidence reports, a CLI and setup process, and plan-aware approval handling where GitHub can't enforce required reviewers. Pin every action and keep a maintenance process for upgrades; the team still owns role design, approvals, retention and recovery drills.

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - script injection, least-privilege tokens and pinning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - identities, protected resources and pipeline security.
- [Power Platform admin center security and governance](https://learn.microsoft.com/en-us/power-platform/admin/security) - environment, identity and policy guidance.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse leaves to your team.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration and identity settings.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider runner, approval, storage and plan-cost differences.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md) and [tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - non-solution technologies, provider controls and community tools.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Choose a route](choose-a-route.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Security, governance and operations](security-governance.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
