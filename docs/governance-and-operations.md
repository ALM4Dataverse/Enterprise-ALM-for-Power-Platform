---
description: "How to govern Power Platform identities, environments and data, run multi-team ALM operations, and alert on the changes that create real risk."
---

# Power Platform ALM governance and operations

Securing the release pipeline answers who can deploy. It doesn't answer what exists in each environment, who can reach it, or what happens when something drifts. That's the job of governance and operations, and the two have to agree: a tightly locked pipeline deploying into an open environment still leaves the business exposed.

This chapter covers the platform side of ALM security. It looks at identities, environments and data, how teams share responsibility for the release path, and the alerts and evidence that keep operations observable and repeatable. For the delivery supply chain itself — tokens, federation, secrets, runners and artefact integrity — see [release supply chain security](release-supply-chain.md). The [security and governance overview](security-governance.md) connects the two.

## Govern identities, environments and data

Pipeline security controls who can deploy. Power Platform governance controls what exists and who can reach it, and the two must agree: a tightly locked pipeline deploying into an open environment still leaves the business exposed.

| Governance area | Platform controls | ALM implications |
| --- | --- | --- |
| Tenant and identity access | Entra ID, Conditional Access, security groups, guest access settings, admin roles | Use dedicated deployment identities and service accounts; keep admin roles out of automation; review access regularly |
| Environment strategy | Managed environments, environment groups and rules, sharing limits, environment routing | Separate development, validation, and production; apply consistent rules; account for licensing |
| Data policies | DLP connector policies, endpoint controls, custom connector governance | Solutions adding connectors or endpoints must comply before deployment; policy changes can break running apps and flows |
| Data protection and residency | Dataverse auditing, Purview activity logs, region placement, retention, cross-geo controls | Export only intended configuration data; avoid personal data in repositories and artefacts; test restores and retention |
| Cost and capacity | Managed environment licensing, storage and capacity limits, runner minutes and paid parallelism | Budget for validation, backups, artefact retention, and long imports; monitor consumption |

**Environment groups and rules** let a policy published on a group lock the corresponding setting across member environments, so environment administrators can't override it locally. **Managed environments** unlock sharing limits, extended backup retention, solution checker enforcement and environment groups, and are required as targets for Power Platform Pipelines. They complement deliberate environment and identity design; they don't replace it.

**Data loss prevention (DLP) policies** define which connectors can be used together and can restrict endpoints. They interact with ALM in both directions. A solution that adds a connector outside policy might import successfully but then fail for makers, so validate against target policies before release. A tightened policy can break a production app or flow without any deployment at all, so treat policy changes as operational changes with communication and testing.

Auditing should cover both administration and data access. Dataverse auditing records changes and access where it's enabled, with configurable retention, whilst Power Platform admin activity logs in Microsoft Purview capture environment lifecycle and setting changes. Use both alongside provider logs so an investigator can connect a pipeline approval to the identity that changed an environment.

## Make operations observable and repeatable

Operations turn controls into daily practice. At a minimum you need a named owner for each part of the release path, a few alerts that people actually review, documented runbooks, and a review cycle that changes policy when evidence shows a gap.

### Define a multi-team operating model

- **Platform team:** owns the shared automation version, provider organisation policies, runner images, and pipeline patterns; reviews template changes; supports onboarding.
- **Application team:** owns its repository, solutions, hooks, data definitions, environment values, tests, and release decisions; keeps hooks repeatable and avoids exporting personal data.
- **Security and governance team:** owns Conditional Access, administrative roles, DLP and environment group policy, audit access, and access reviews; sets the control baseline.
- **Release managers and approvers:** authorise changes for their targets, confirm evidence, and decide during incidents whether to fix forward, redeploy, or restore.

Version and pin shared templates, review updates, test them on representative applications, and roll them out deliberately. Onboarding covers repository and environment access, approved identities, and runbook training. Offboarding removes repository access, approver membership, application users, service accounts, connections, scheduled jobs, and stale environments or backups. Document deployment, recovery, rotation, and incident procedures, and revisit them after incidents.

### Alert on what changes risk

Monitor failed or unexpected production deployments, approval rejections or bypass attempts, workflow or environment setting changes, elevated identity permissions, secret expiry, policy changes, confirmed drift, and retention settings that remove packages too soon. Provider audit logs, deployment run history, environment analysis reports, and Purview activity logs are evidence sources; route them where people review them.

![Policy, pipeline and deployment evidence review loop feeding policy changes, control changes and remediation back into the pipeline](assets/diagrams/security-feedback-loop.svg)

*Figure 1. Governance is a feedback loop. Policies shape pipeline configuration and runtime controls; evidence from releases and audits shows whether the controls work and where policy must change.*

Useful measures include deployment frequency, lead time from merge to production, failed or reversed changes, time to restore service, approval waiting time, confirmed drift findings, secret age and expiry, unmanaged solutions, and whether recovery packages are still retained. Choose a small set, review trends, and avoid using them as individual performance targets.

> [!TIP]
> **Review a few meaningful signals.** Failed production deployments, approval bypasses,
> unexpected permission changes, confirmed drift and expiring credentials are more useful
> than a large dashboard nobody reads.

## How common approaches handle governance and operations

### Manual export and import

Manual delivery leans on Dataverse roles, Conditional Access and whatever discipline the team brings. Governance is only as repeatable as the people doing it, evidence sits in scattered tickets and desktops, and alerts depend on someone noticing. It can work for small or isolated environments, but don't count on strong separation of duties.

### Built-in Git integration

Built-in Git integration helps with source history and review. It doesn't add deployment identities, environment gates or operational observability, so platform access and environment governance still apply to whoever imports the solution.

### Power Platform Pipelines

Pipelines runs inside Power Platform, so it inherits managed environments, environment groups, connector policies and host administration. Administrators get a central deployment page and can delegate deployment to a service principal or stage owner. Your organisation still owns Conditional Access, DLP content, backups, capacity and access reviews, and extension flows and connections need their own owners and monitoring.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines let you choose the identity, secret store, approval gate, audit trail and alerting integration you use. They also rely on you to maintain every one of those controls, and they fit poorly when nobody has clear ownership of the automation.

### Maintained frameworks and accelerators

A framework such as ALM4Dataverse can package security assignments, deployment gates and environment analysis so you're not building them from scratch. You still own tenant governance, provider configuration, environment lifecycle and recovery, and you review the framework's defaults and shared updates as part of your operating model.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse works inside the platform's governance model. It applies the controls that belong to deployment and gives you declarative tooling for some common governance tasks; tenant-wide policy and environment lifecycle remain yours.

- **Security assignments and environment controls.** Declarative `securityAssignments` applies roles, column security profiles, and owner-team membership after data and hooks. It does not create users, teams, roles, or connections, and broad `Replace` or default-team rules carry warnings. Provider approvals and branch policies still govern promotion.
- **Read-only analysis and operations tooling.** Optional COMPARE reports drift and security-assignment changes without modifying the environment; it is a **PREVIEW** feature. The `alm4d` CLI supports identity, approval, environment, and plan commands, and the project dashboard provides a **PREVIEW** view of deployments and approvals.
- **Clear limits.** ALM4Dataverse does not configure Conditional Access, DLP, environment groups, backups, branch policies, or Dataverse roles, and does not guarantee recovery. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/), and [configure security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/).

</aside>

## References and custom-pipeline building blocks

These official references cover platform governance, data policy, audit, monitoring and the Power Platform Pipelines security model. Provider-side supply-chain and identity references live in [release supply chain security](release-supply-chain.md#references-and-custom-pipeline-building-blocks).

### Power Platform identity, environment governance, and data policy

- [Power Platform security overview](https://learn.microsoft.com/en-us/power-platform/admin/security/security-overview) — platform security model, environments, and administrative roles.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) — Dataverse role design and privilege scopes.
- [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — creating and securing application users for automation.
- [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — connector and endpoint policy design and enforcement.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — premium governance, security, and operational capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — licensing requirements and entitlements.
- [Managed environment sharing limits](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-sharing-limits) — restricting how apps and flows are shared.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) — grouping environments and enforcing rules at scale.
- [Environment strategy guidance](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — designing environments and security boundaries.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) — Conditional Access, security groups, guest access, and environment access.
- [Security baseline for Power Platform workloads](https://learn.microsoft.com/en-us/power-platform/well-architected/security/establish-baseline) — Well-Architected security recommendations.
- [Identity and access recommendation](https://learn.microsoft.com/en-us/power-platform/well-architected/security/identity-access) — least privilege and conditional access guidance.

### Audit, monitoring, and administration APIs

- [Manage Dataverse auditing](https://learn.microsoft.com/en-us/power-platform/admin/manage-dataverse-auditing) — enabling auditing, retention, and retrieving audit history.
- [View Power Platform admin logs in Microsoft Purview](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-power-platform-admin) — admin activity categories and Purview access.
- [Overview of Power Platform activity logging and auditing](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-overview) — log sources across Power Platform components.
- [Programmability and extensibility overview](https://learn.microsoft.com/en-us/power-platform/admin/programmability-extensibility-overview) — Power Platform API, SDKs, CLI, and PowerShell for admin automation.
- [Power Platform API authentication](https://learn.microsoft.com/en-us/power-platform/admin/programmability-authentication-v2) — registering apps and obtaining tokens for admin APIs.
- [Power Platform API permission reference](https://learn.microsoft.com/en-us/power-platform/admin/programmability-permission-reference) — granular permission names and scopes.
- [Power Platform API REST reference](https://learn.microsoft.com/en-us/rest/api/power-platform/) — environment, governance, licensing, and app-management endpoints.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.

### Power Platform Pipelines security and ALM4Dataverse operations

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — host and target requirements, licensing, and limitations.
- [Set up pipelines](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) — host setup, sharing, and access configuration.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated identities, roles, and approval flows.
- [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — extension events and custom logic.
- [Run pipelines](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — stage execution, validation, and run history.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse operational responsibilities.
- [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) — application identities, service accounts, and federation.
- [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/) — credential storage, explicit mapping, and OIDC subjects.
- [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — connection types, permissions, and federation.
- [Azure DevOps environment variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) — variable groups, secrets, and checks.
- [Security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) and [configure security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/) — declarative role, profile, and team membership rules.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — shared-version review, upstream updates, and credential rotation.
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/#workflow-settings-and-permissions) — declared workflow permissions and runner configuration.
- [Platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) — plan features, job limits, and runner costs.
- [Advanced settings](https://alm4dataverse.github.io/stable/setup/advanced-settings/) — runner configuration and dependency versions.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — managed environment, provider, and alternative comparisons.

## Related reading

- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
