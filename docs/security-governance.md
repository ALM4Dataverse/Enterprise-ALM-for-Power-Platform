---
description: "Power Platform ALM security, governance and operations: trust boundaries, supply-chain controls, ALM4Dataverse as the primary route and where to start."
---

# Power Platform ALM security, governance, and operations

A release pipeline holds credentials that can change production. The people who request and approve a release trust the pipeline to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool sitting inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline is allowed to change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost. Operations is what connects them, by producing evidence that controls worked, spotting drift and giving people a repeatable response.

This page is the overview. It sets out how ALM4Dataverse — the primary enterprise implementation route this book uses — secures the delivery supply chain and governs the platform, and compares what custom Azure DevOps pipelines and custom GitHub Actions workflows provide natively with what you would have to extend to match. Platform security and administration documentation remains authoritative for product capabilities; the focus here is applying it to ALM. The practical detail lives in two focused chapters:

- [Power Platform release supply chain security](release-supply-chain.md) walks through trust boundaries in the release path and the controls for each one: least-privilege tokens and permissions, federation and narrow secret scoping, protecting the code and configuration that run with deployment rights, and runner and artefact integrity.
- [Power Platform ALM governance and operations](governance-and-operations.md) covers identities, environments and data; a multi-team operating model; and the alerts and evidence that keep operations observable and repeatable.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for generated workflows, identities, secrets and role defaults. The focused detail for this overview lives in two chapters:

- [Release supply chain security](release-supply-chain.md#how-alm4dataverse-approaches-this) covers the declared workflow permissions, federated identities, secret scoping and reviewable shared automation in the generated files.
- [Governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this) covers declarative security assignments, read-only COMPARE environment analysis (**PREVIEW**), supporting CLI operations and the controls you still own.

ALM4Dataverse doesn't configure Conditional Access, DLP, environment groups, backups, branch policies or Dataverse roles, and doesn't guarantee recovery. Tenant governance, provider settings and environment data remain yours. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/) and [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access). Plan and runner limits are in [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for securing the delivery supply chain and governing environments, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but the pipeline security and governance layer becomes your team's engineering product.

### Custom Azure DevOps pipeline

Azure DevOps natively supplies scoped service connections with workload identity federation, permissions on projects, repositories, agent pools, variable groups and environments, secret variables and Key Vault-backed variable groups, branch policies and required reviewers, environment approvals and checks, hosted or self-hosted agent pools, organisation audit logs, and environment deployment history. Power Platform Build Tools, the Power Platform CLI and Power Platform admin APIs cover solution operations and environment administration for controlled stages.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform security and governance layer: generated, reviewable per-environment workflows and identities with federation preferred over client secrets and federated credential subjects validated; secret scoping and rotation procedures; versioned shared templates with a process for reviewing and applying upstream updates; packaged, pinned scripts for deployment hooks and admin operations; a deployment step for declarative security assignments; a read-only environment comparison equivalent to Environment Analysis; and documentation of which platform controls, identities and ownership checks remain with your team. Separation from platform controls still applies: environment security groups, DLP policies, managed environments, role assignments, audit settings and Conditional Access are managed in the Power Platform admin centre independently of the pipeline, with audit logs, service connection usage and environment history reviewed for anomalies.

### Custom GitHub Actions workflow

GitHub Actions natively supplies environment protection rules and required reviewers where the plan supports them, OIDC federation, environment- and repository-scoped secrets with explicit mapping, job-level token permissions, rulesets, protected branches and CODEOWNERS, full-SHA action pinning with update tooling, hosted or isolated self-hosted runners, artefact attestations and organisation audit logs. Power Platform Actions, the Power Platform CLI and Power Platform admin APIs cover solution operations and environment administration for controlled jobs.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform security and governance layer: generated, reviewable per-environment workflows and identities with federation preferred over client secrets and federated credential subjects validated; explicit secret mapping, scoping and rotation procedures; reusable workflows and composite actions kept under review and versioning with an upstream update process; pinned scripts for deployment hooks and admin operations; a deployment step for declarative security assignments; a read-only environment comparison equivalent to Environment Analysis; and documentation of which platform controls and ownership checks remain with your team. Separation from platform controls still applies: environment security groups, DLP policies, managed environments, role assignments, audit settings and Conditional Access are managed in the Power Platform admin centre independently of the workflow, with admin identities kept out of application workflows, workflow runs and environment deployments reviewed for bypass attempts, and ownership of environments and organisation secrets confirmed.

## Fit boundaries and trade-offs

ALM4Dataverse is the primary enterprise implementation route this book uses; the table sets out the supply-chain and governance controls it encodes, and compares custom Azure DevOps pipelines and custom GitHub Actions workflows on their native provider capability and what you would extend to match. You still need the same platform controls behind every route. See [approaches compared](approach-comparison.md) for the full comparison and why ALM4Dataverse is the primary route.

| Route | What it supplies natively | Limits and what you extend or own | Fit |
| --- | --- | --- | --- |
| ALM4Dataverse (primary) | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments and packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks and review of shared updates; a maintenance owner for shared updates and hooks | Git-based, configuration-driven delivery on Azure DevOps or GitHub |
| Custom Azure DevOps pipeline (alternative) | Service connections, variable groups, environment approvals, branch policies, agent pools, audit logs and deployment history | Every supply-chain control, generated workflow and identity template, secret scoping and rotation, security-assignment deployment, drift comparison and runner ownership | High control and flexibility for teams already standardised on Azure DevOps that have platform security ownership |
| Custom GitHub Actions workflow (alternative) | Environment protection, OIDC, scoped secrets and explicit mapping, rulesets, CODEOWNERS, action pinning and audit logs | Every workflow control, generated workflow and identity template, pinned action maintenance, plan-aware approval gates, security-assignment deployment, drift comparison and runner ownership | High control and flexibility for teams already standardised on GitHub that have platform security ownership |

Whichever route you choose — ALM4Dataverse as the primary route, or a custom pipeline where you need an additional control — start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, an environment approval for production, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence. Governance that's never tested tends to exist only on paper.

## References and implementation resources

The full grouped reference lists for each side of the boundary are in [release supply chain security](release-supply-chain.md#references-and-implementation-resources) and [governance and operations](governance-and-operations.md#references-and-implementation-resources). These are useful cross-cutting starting points:

- [Power Platform security overview](https://learn.microsoft.com/en-us/power-platform/admin/security/security-overview) — platform security model, environments, and administrative roles.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — premium governance, security, and operational capabilities.
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse operational responsibilities.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — managed environment, provider, and alternative comparisons.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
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
