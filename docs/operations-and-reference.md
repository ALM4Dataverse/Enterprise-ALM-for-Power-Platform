---
description: "Power Platform ALM security, governance and operations: trust boundaries, release supply chain, environment controls, provider tooling and implementation tabs."
---

# Power Platform ALM operations and reference

Once a delivery process is running, the questions change. Can we trust what the pipeline is
allowed to do? Who approves access and reviews it? How do we spot drift or a failed
deployment? Who owns each environment, and what happens when something needs to change?
This section covers the security, governance and operating side of ALM, with implementation
tabs for ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows
throughout the book.

## Security and governance

The pipeline is part of your security boundary because it holds identities that can change
production. Treat it accordingly.

- [Security, governance and operations](security-governance.md) is the hub, covering the
  trust boundaries around delivery, implementation tabs and where ALM4Dataverse
  fits.
- [Securing the release supply chain](release-supply-chain.md) covers trust boundaries,
  least-privilege permissions, federation, protecting configuration and code, runner
  integrity and artefact provenance.
- [Governance and operations](governance-and-operations.md) covers identity, environment
  and data governance, operating models and monitoring and responding to risky changes.

## Implementation and provider references

If you're assembling your own Azure DevOps or GitHub pipeline, each chapter's
**Implementation by approach** tabs map the working controls to provider tasks, actions,
CLI commands and service connections. Start with the
[delivery pipeline overview](delivery-pipeline.md), then use the references at the end of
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

    ALM4Dataverse is a framework, not a security service. It uses provider identities,
    approvals, environment controls and secret stores, and its generated workflows and
    pipelines expose the permissions and configuration you need to review. The shared
    repository holds reusable automation; your application repository holds your configuration
    and generated caller. The framework records build identities, tags, deployment pointers and
    deployment reports so you can trace what happened. It doesn't choose your roles, approve
    changes, run restore drills or enforce every branch policy; see
    [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
    and [security, governance and operations](security-governance.md).

=== "Custom Azure DevOps pipeline"

    Keep these Azure DevOps reference points handy: service connections for target authentication, variable groups and Key Vault for environment values, Azure Pipelines environments for approvals and exclusive locks, pipeline artefacts for immutable releases, and agent pools or images for runner control. Use `pac admin` for environment backup, restore, copy, reset and metrics, and Power Platform admin centre for tenant settings.

    Operate the pipeline as a product: name owners, monitor failed runs, review service connection and environment permissions, rotate secrets and archive pipeline templates. For direct CLI usage, authenticate with `pac auth create` or a federated identity and keep target URLs out of committed files.

=== "Custom GitHub Actions workflow"

    Keep these GitHub Actions reference points handy: environments and protection rules for target access and approvals, environment secrets and variables for configuration, `permissions:` and OIDC for least-privilege identity, workflow artefacts and Releases for immutable output, reusable workflows and composite actions for shared logic, and rulesets or protected branches for review.

    Operate workflows as code: pin actions to SHAs, monitor failed and cancelled runs, review environment approvals and secret access, and use `pac admin` for environment lifecycle operations. For direct CLI usage, authenticate with `pac auth create` or a federated identity and keep credentials out of the repository and runner state.

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - script injection, least-privilege tokens and pinning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - identities, protected resources and pipeline security.
- [Power Platform admin center security and governance](https://learn.microsoft.com/en-us/power-platform/admin/security) - environment, identity and policy guidance.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse leaves to your team.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration and identity settings.

## Related reading

- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Choose a route](choose-a-route.md)
- [Security, governance and operations](security-governance.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
