---
description: "Enterprise Power Platform ALM operations and reference: security, governance, supply chain, provider tooling and implementation tabs for three routes."
---

# Power Platform ALM operations and reference

Once a delivery process is running, the questions change. Can we trust what the pipeline is
allowed to do? Who approves access and reviews it? How do we spot drift or a failed
deployment? Who owns each environment, and what happens when something needs to change?
This section covers the security, governance and operating side of enterprise ALM, with
implementation tabs for ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub
Actions workflows throughout the book.

## Security and governance

The pipeline is part of your security boundary because it holds identities that can change
production. Treat it accordingly.

- [Security, governance and operations](security-governance.md) is the hub, covering the
  trust boundaries around delivery, how the three routes divide governance work and where
  ALM4Dataverse fits.
- [Securing the release supply chain](release-supply-chain.md) covers trust boundaries,
  least-privilege permissions, federation, protecting configuration and code, runner
  integrity and artefact provenance.
- [Governance and operations](governance-and-operations.md) covers identity, environment
  and data governance, operating models and monitoring and responding to risky changes.

## Implementation and provider references

If you're assembling your own Azure DevOps or GitHub pipeline, each chapter's
**Implementation by approach** tabs map the working controls to provider tasks, actions,
CLI commands and service connections for ALM4Dataverse, custom Azure DevOps pipelines and
custom GitHub Actions workflows. Start with the [standard implementation setup by approach](implementation-setup.md)
for the shared route baselines and the [delivery pipeline overview](delivery-pipeline.md), then use the references at the end of
each chapter for the official controls that underpin them.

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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the route setup and release contract. For this summary page, the operational quirks are the evidence and status tools: the `alm4d` CLI covers identity, approval, environment and plan operations, and the **PREVIEW** project dashboard shows deployments and approvals. Optional COMPARE reports (**PREVIEW**) are read-only and may be incomplete or incorrect. The framework records build identities, tags, deployment pointers and deployment reports so you can trace what happened, but it doesn't choose your roles, approve changes, run restore drills or enforce every branch policy; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [security, governance and operations](security-governance.md).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline) for the pipeline setup and promotion stages. For day-to-day operations, use `pac admin` and the Power Platform admin centre for environment backup, restore, copy, reset, metrics and tenant settings, and keep tenant-admin credentials off deployment stages. For direct CLI usage, authenticate with `pac auth create` or a workload identity federation service connection, and keep target URLs out of committed files.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline) for environment controls, secrets and deployment protection. For day-to-day operations, use `pac admin` for environment lifecycle operations and monitor failed and cancelled runs, environment approvals and secret access in workflow run history. For direct CLI usage, authenticate with `pac auth create` or a federated OIDC step, and keep credentials out of the repository and runner state.

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - script injection, least-privilege tokens and pinning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - identities, protected resources and pipeline security.
- [Power Platform admin center security and governance](https://learn.microsoft.com/en-us/power-platform/admin/security) - environment, identity and policy guidance.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse leaves to your team.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration and identity settings.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Choose a route](choose-a-route.md)
- [Security, governance and operations](security-governance.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
