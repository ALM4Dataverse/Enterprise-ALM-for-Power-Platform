---
description: "Power Platform ALM security, governance, operations and the custom pipeline reference map, lifecycle stages, checklists and official building blocks."
---

# Power Platform ALM operations and reference

Once a delivery process is running, the questions change. Can we trust what the pipeline is
allowed to do? Who approves access and reviews it? How do we spot drift or a failed
deployment? Who owns each environment, and what happens when something needs to change?
This section covers the security, governance and operating side of ALM, plus the reference
map for teams building their own pipeline from provider tooling.

## Security and governance

The pipeline is part of your security boundary because it holds identities that can change
production. Treat it accordingly.

- [Security, governance and operations](security-governance.md) is the hub, covering the
  trust boundaries around delivery, how the approaches compare and where ALM4Dataverse
  fits.
- [Securing the release supply chain](release-supply-chain.md) covers trust boundaries,
  least-privilege permissions, federation, protecting configuration and code, runner
  integrity and artefact provenance.
- [Governance and operations](governance-and-operations.md) covers identity, environment
  and data governance, operating models and monitoring and responding to risky changes.

## Custom pipeline reference

If you're assembling your own Azure DevOps or GitHub pipeline, these pages map the
lifecycle stages to official Microsoft, Azure DevOps, GitHub, Entra and PAC CLI building
blocks.

- [Custom pipeline reference map](custom-pipeline-reference.md) is the hub, covering what
  a custom pipeline must own, a minimum-viable blueprint, fit boundaries and ALM4Dataverse
  details.
- [Lifecycle stages and building blocks](lifecycle-stages-reference.md) maps each delivery
  stage to the official tools, tasks, actions and APIs you can use.
- [Security and reliability checklist](custom-pipeline-checklist.md) covers pinning,
  secrets, permissions, idempotency, failure handling and recovery.
- [References and building blocks](custom-pipeline-references.md) collects the full
  grouped list of official documentation links.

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

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is a framework, not a security service. It uses provider identities,
approvals, environment controls and secret stores, and its generated workflows and
pipelines expose the permissions and configuration you need to review. The shared
repository holds reusable automation; your application repository holds your configuration
and generated caller. The framework records build identities, tags, deployment pointers and
deployment reports so you can trace what happened. It doesn't choose your roles, approve
changes, run restore drills or enforce every branch policy; see
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
and [security, governance and operations](security-governance.md).

</aside>

## References and custom-pipeline building blocks

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - script injection, least-privilege tokens and pinning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - identities, protected resources and pipeline security.
- [Power Platform admin center security and governance](https://learn.microsoft.com/en-us/power-platform/admin/security) - environment, identity and policy guidance.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse leaves to your team.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration and identity settings.
- [Custom pipeline reference map](custom-pipeline-reference.md) - official building blocks grouped by lifecycle stage.

## Related reading

- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Choose a route](choose-a-route.md)
- [Security, governance and operations](security-governance.md)
- [Custom pipeline reference map](custom-pipeline-reference.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
