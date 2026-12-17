---
description: "Power Platform ALM security, governance and operations: trust boundaries, implementation tabs, fit trade-offs, supply-chain controls and where to start."
---

# Power Platform ALM security, governance, and operations

A release pipeline holds credentials that can change production. The people who request and approve a release trust the pipeline to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool sitting inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline is allowed to change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost. Operations is what connects them, by producing evidence that controls worked, spotting drift and giving people a repeatable response.

This page is the overview. It compares the main delivery approaches and sets out where each one fits. Platform security and administration documentation remains authoritative for product capabilities; the focus here is applying it to ALM. The practical detail lives in two focused chapters:

- [Power Platform release supply chain security](release-supply-chain.md) walks through trust boundaries in the release path and the controls for each one: least-privilege tokens and permissions, federation and narrow secret scoping, protecting the code and configuration that run with deployment rights, and runner and artefact integrity.
- [Power Platform ALM governance and operations](governance-and-operations.md) covers identities, environments and data; a multi-team operating model; and the alerts and evidence that keep operations observable and repeatable.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse works with the provider's security model rather than replacing it. Its generated workflows and pipelines encode a specific permission set, credential pattern and packaging approach. Tenant governance, provider settings and environment data remain yours.

    The two focused chapters explain how that works in practice:

    - [Release supply chain security](release-supply-chain.md#how-alm4dataverse-approaches-this) covers the declared workflow permissions, federated identities, scoped secrets and pinned automation built into the generated provider files.
    - [Governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this) covers declarative security assignments, read-only environment analysis, the CLI operations that support governance, and the controls you still own.

    Its limits matter just as much. ALM4Dataverse does not configure Conditional Access, DLP, environment groups, backups, branch policies, or Dataverse roles, and does not guarantee recovery. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/), and [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access). Plan and runner limits are in [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

=== "Custom Azure DevOps pipeline"

    Combine provider and platform controls: Azure DevOps repository and pipeline permissions, per-environment service connections and variable groups, Key Vault-backed secrets, environment approvals and exclusive locks, protected branches and agent pool security. In the Power Platform admin centre, manage environment security groups, DLP policies, managed environments, role assignments, audit settings and conditional access independently of the pipeline.

    Map every deployable environment to one service connection and one application user with least-privilege roles. Use build and deployment identities separately, and keep tenant administrator credentials off routine pipelines. Monitor Azure DevOps audit logs, service connection usage and environment history, and review connector and data-policy exceptions with the platform team.

=== "Custom GitHub Actions workflow"

    Combine GitHub controls with Power Platform administration: rulesets, CODEOWNERS, environment protection, scoped secrets, OIDC federation, least-privilege `permissions:`, pinned actions and audit log streaming. In the Power Platform admin centre, manage environment security groups, DLP policies, managed environments, role assignments, audit and conditional access independently.

    Give each target its own Entra application user and GitHub environment, and keep admin identities out of application workflows. Use Dependabot or scheduled review for action pins and dependencies, restrict who can manage environments and organisation secrets, and review workflow runs and environment deployments for suspicious activity or bypass attempts.

## Fit boundaries and trade-offs

So which approach fits? It depends on how much of the supply chain and platform governance you want the tool to own, and how much you're willing to build and maintain yourself.

| Approach | Governance built in | What you still own | Fit and limits |
| --- | --- | --- | --- |
| Manual export and import | Dataverse roles, auditing, DLP, backups | Approvals, artefact handling, evidence, repeatability | Small or isolated environments; weak traceability and separation of duties |
| Built-in Git integration | Source branches, commits, pull requests | Deployment identity, gates, supply-chain controls | Source governance only; needs a separate release path |
| Power Platform Pipelines | Managed environments, host administration, run history, delegated deployment, extension model | Source review, DLP content, Conditional Access, backups, extension flows, capacity | Good fit for maker-led single-solution delivery; limited multi-solution, unmanaged, and cross-tenant scenarios |
| Custom Azure DevOps or GitHub pipelines | Provider identity, environment, branch, secret, and approval primitives | Every supply-chain control and its ongoing maintenance | High control and flexibility; requires platform security ownership |
| ALM4Dataverse | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments, packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks, and review of shared updates | Fit for Git-based, config-driven delivery; more components to operate than in-product pipelines |

Whichever approach you choose, start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, an environment approval for production, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence. Governance that's never tested tends to exist only on paper.

## References and implementation resources

The full grouped reference lists for each side of the boundary are in [release supply chain security](release-supply-chain.md#references-and-implementation-resources) and [governance and operations](governance-and-operations.md#references-and-implementation-resources). These are useful cross-cutting starting points:

- [Power Platform security overview](https://learn.microsoft.com/en-us/power-platform/admin/security/security-overview) — platform security model, environments, and administrative roles.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — premium governance, security, and operational capabilities.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — host and target requirements, licensing, and limitations.
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse operational responsibilities.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — managed environment, provider, and alternative comparisons.

## Related reading

- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
