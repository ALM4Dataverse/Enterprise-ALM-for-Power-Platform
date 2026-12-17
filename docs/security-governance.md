---
description: "Enterprise Power Platform ALM security, governance and operations: trust boundaries, three implementation routes, supply-chain controls and where to start."
---

# Power Platform ALM security, governance, and operations

A release pipeline holds credentials that can change production. The people who request and approve a release trust the pipeline to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool sitting inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline is allowed to change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost. Operations is what connects them, by producing evidence that controls worked, spotting drift and giving people a repeatable response.

This page is the overview. It sets out how the three enterprise implementation routes — ALM4Dataverse, a custom Azure DevOps pipeline and a custom GitHub Actions workflow — divide the work of securing the delivery supply chain and governing the platform, and gives brief context on where manual delivery and platform-native options fit. Platform security and administration documentation remains authoritative for product capabilities; the focus here is applying it to ALM. The practical detail lives in two focused chapters:

- [Power Platform release supply chain security](release-supply-chain.md) walks through trust boundaries in the release path and the controls for each one: least-privilege tokens and permissions, federation and narrow secret scoping, protecting the code and configuration that run with deployment rights, and runner and artefact integrity.
- [Power Platform ALM governance and operations](governance-and-operations.md) covers identities, environments and data; a multi-team operating model; and the alerts and evidence that keep operations observable and repeatable.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for generated workflows, identities, secrets and role defaults. The focused detail for this overview lives in two chapters:

    - [Release supply chain security](release-supply-chain.md#how-alm4dataverse-approaches-this) covers the declared workflow permissions, federated identities, secret scoping and reviewable shared automation in the generated files.
    - [Governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this) covers declarative security assignments, read-only COMPARE environment analysis (**PREVIEW**), supporting CLI operations and the controls you still own.

    ALM4Dataverse doesn't configure Conditional Access, DLP, environment groups, backups, branch policies or Dataverse roles, and doesn't guarantee recovery. Tenant governance, provider settings and environment data remain yours. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/) and [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access). Plan and runner limits are in [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline) for scoped connections, identities and approvals. Separate pipeline controls from platform controls: in the Power Platform admin centre, manage environment security groups, DLP policies, managed environments, role assignments, audit settings and Conditional Access independently of the pipeline. Monitor Azure DevOps audit logs, service connection usage and environment history, and review connector and data-policy exceptions with the platform team.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline) for environment protection, OIDC, scoped secrets and pinned actions. In the Power Platform admin centre, manage environment security groups, DLP policies, managed environments, role assignments, audit settings and Conditional Access independently of the workflow. Keep admin identities out of application workflows, review workflow runs and environment deployments for bypass attempts, and confirm who can manage environments and organisation secrets.

## Fit boundaries and trade-offs

The three implementation routes differ in how much of the supply chain and governance tooling they supply; you still need the same platform controls behind each one.

| Route | Controls the route supplies | What you still own | Fit and limits |
| --- | --- | --- | --- |
| ALM4Dataverse | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments and packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks and review of shared updates | Git-based, configuration-driven delivery with a maintenance owner for shared updates and hooks |
| Custom Azure DevOps pipeline | Service connections, variable groups, environment approvals, branch policies and agent pool primitives | Every supply-chain control, pipeline template, runner and secret rotation | High control and flexibility for teams already standardised on Azure DevOps that have platform security ownership |
| Custom GitHub Actions workflow | Environment protection, OIDC, scoped secrets, rulesets, CODEOWNERS and action-pinning primitives | Every workflow control, pinned action, runner and environment policy | High control and flexibility for teams already standardised on GitHub that have platform security ownership |

Manual export and import, Dataverse Git integration and Power Platform Pipelines are comparison context alongside the three implementation routes, not additional routes documented in depth here. Manual delivery has almost no pipeline supply chain to secure, but evidence is scattered and separation of duties is weak. Dataverse Git integration adds source history and review without a deployment identity or approval gate. Power Platform Pipelines adds in-product managed-environment staging and approvals for solution-focused delivery, but still relies on provider controls for source review, secrets and third-party supply chains; this book leaves its setup and extension detail to Microsoft Learn. Compare the full options in [Power Platform ALM approaches](approaches.md) and [approaches compared](approach-comparison.md).

Whichever approach you choose, start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, an environment approval for production, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence. Governance that's never tested tends to exist only on paper.

## References and implementation resources

The full grouped reference lists for each side of the boundary are in [release supply chain security](release-supply-chain.md#references-and-implementation-resources) and [governance and operations](governance-and-operations.md#references-and-implementation-resources). These are useful cross-cutting starting points:

- [Power Platform security overview](https://learn.microsoft.com/en-us/power-platform/admin/security/security-overview) — platform security model, environments, and administrative roles.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — premium governance, security, and operational capabilities.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — comparison context for the platform-native option: host and target requirements, licensing and limitations.
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse operational responsibilities.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — managed environment, provider, and alternative comparisons.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches](approaches.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
