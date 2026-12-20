---
description: "Govern Power Platform identities, environments and data, run multi-team ALM operations with ALM4Dataverse, and alert on the changes that create real risk."
---

# Power Platform ALM governance and operations

Securing the release pipeline answers who can deploy. It doesn't answer what exists in each environment, who can reach it, or what happens when something drifts. That's the job of governance and operations, and the two have to agree: a tightly locked pipeline deploying into an open environment still leaves the business exposed.

This chapter covers the platform side of ALM security. It looks at identities, environments and data, how teams share responsibility for the release path, and the alerts and evidence that keep operations observable and repeatable. The Implementation with ALM4Dataverse section shows how to apply these controls with ALM4Dataverse, the primary enterprise route this guide uses, and the capability comparison sets out what custom Azure DevOps pipelines and custom GitHub Actions workflows provide natively and what you would have to extend to match. For the delivery supply chain itself — tokens, federation, secrets, runners and artefact integrity — see [securing the release supply chain](release-supply-chain.md); the [operations](operations.md) section landing connects the two.

## Govern identities, environments and data

The controls below matter because each one changes what a deployment can do. Read them together with their ALM consequences rather than as separate tenant administration tasks.

| Governance area | Platform controls | ALM implications |
| --- | --- | --- |
| Tenant and identity access | Entra ID, Conditional Access, security groups, guest access settings, admin roles | Use dedicated deployment identities and service accounts; keep admin roles out of automation; review access regularly |
| Environment strategy | Managed environments, environment groups and rules, sharing limits, environment routing | Separate development, validation and production; apply consistent rules; account for licensing |
| Data policies | DLP connector policies, endpoint controls, custom connector governance | Solutions adding connectors or endpoints must comply before deployment; policy changes can break running apps and flows |
| Data protection and residency | Dataverse auditing, Purview activity logs, region placement, retention, cross-geo controls | Export only intended configuration data; avoid personal data in repositories and artefacts; test restores and retention |
| Cost and capacity | Managed environment licensing, storage and capacity limits, runner minutes and paid parallelism | Budget for validation, backups, artefact retention, and long imports; monitor consumption |

**Environment groups and rules** let a policy published on a group lock the corresponding setting across member environments, so environment administrators can't override it locally. **Managed environments** unlock sharing limits, extended backup retention, solution checker enforcement and environment groups. They complement deliberate environment and identity design; they don't replace it.

**Data loss prevention (DLP) policies** define which connectors can be used together and can restrict endpoints. They interact with ALM in both directions. A solution that adds a connector outside policy might import successfully but then fail at runtime for users, so validate against target policies before release. A tightened policy can break a production app or flow without any deployment at all, so treat policy changes as operational changes with communication and testing.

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

Monitor failed or unexpected production deployments, approval rejections or bypass attempts, workflow or environment setting changes, elevated identity permissions, secret expiry, policy changes, confirmed drift, and retention settings that remove packages too soon. Provider audit logs, deployment run history, environment comparison reports and Purview activity logs are evidence sources; route them where people review them.

![Policy, pipeline and deployment evidence review loop feeding policy changes, control changes and remediation back into the pipeline](assets/diagrams/security-feedback-loop.svg)

*Figure 1. Governance is a feedback loop. Policies shape pipeline configuration and runtime controls; evidence from releases and audits shows whether the controls work and where policy must change.*

Useful measures include deployment frequency, lead time from merge to production, failed or reversed changes, time to restore service, approval waiting time, confirmed drift findings, secret age and expiry, unmanaged solutions, and whether recovery packages are still retained. Choose a small set, review trends, and avoid using them as individual performance targets.

> [!TIP]
> **Review a few meaningful signals.** Failed production deployments, approval bypasses,
> unexpected permission changes, confirmed drift and expiring credentials are more useful
> than a large dashboard nobody reads.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the deployment path that applies these controls. ALM4Dataverse applies the controls that belong to deployment and gives you declarative tooling for some common governance tasks; tenant-wide policy and environment lifecycle remain yours.

- **Security assignments and environment controls.** The declarative `securityAssignments` setting applies roles, column security profiles and owner-team membership after data and hooks. It doesn't create users, teams, roles or connections, and broad `Replace` or default-team rules carry warnings.
- **Read-only analysis and operations tooling.** Optional COMPARE reports drift and security-assignment changes without modifying the environment; it is a **PREVIEW** feature, so treat results as incomplete or potentially incorrect. Configure `scheduledAnalysisEnvironments` for a branch to run COMPARE on a schedule; any configured deployment environment can still be checked manually. The `alm4d` CLI supports identity, approval, environment and plan commands, and the project dashboard provides a **PREVIEW** view of deployments and approvals.
- **Deployment assurance (PREVIEW).** Opt-in `deploymentAssurance` brackets a deployment with read-only preflight checks (credentials, service accounts, runtime values, solution state, CMR readiness) that fail before anything mutates, and verification afterwards (installed versions, runtime values, process activation and ownership, data, managed identities), with receipts published even on failure and an optional per-environment backup checkpoint. Preflight can also surface in the COMPARE report. It's evidence for approvers, not a substitute for backups or a tested recovery plan; see [configure deployment assurance](https://alm4dataverse.github.io/stable/setup/deployment-assurance/).
- **Clear limits.** ALM4Dataverse doesn't configure Conditional Access, DLP, environment groups, backups, branch policies or Dataverse roles, and doesn't guarantee recovery. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) and [configure security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for governance, operations and evidence, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but governance automation, reporting and alerting become your team's engineering product.

### Custom Azure DevOps pipeline

Azure DevOps natively provides project, repository, agent pool, variable group, service connection and environment permissions; environment approvals and checks; deployment history and run logs; pipeline artefacts with retention controls; organisation audit logs; hosted or isolated self-hosted agent pools; and service connections with workload identity federation. Power Platform Build Tools environment tasks such as `PowerPlatformBackupEnvironment@2` and `PowerPlatformRestoreEnvironment@2`, the Power Platform CLI's `pac admin` commands and Power Platform admin APIs cover environment backup, restore, copy, reset and administration from controlled stages, provided tenant-admin credentials stay separate from deployment identities.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform governance and operations layer: generated per-environment identities and role choices with an explicit ownership record for each service connection, variable group, environment and pipeline; secret storage, scoping and rotation procedures; a deployment step for declarative security assignments (without creating users, teams, roles or connections, and with care around broad rules); a read-only environment comparison and scheduled analysis equivalent to Environment Analysis, honest about its scope and unassessed surfaces; evidence retention longer than your audit window, including run logs, deployment history and backup labels; alerts for failed or unexpected deployments, approval bypass attempts, environment setting changes, permission changes, secret expiry, policy changes and confirmed drift; and a process for reviewing inactive resources, hook safety and data privacy.

### Custom GitHub Actions workflow

GitHub Actions natively provides environment protection rules and required reviewers where the plan allows, OIDC federation, scoped secrets with explicit mapping, job-level token permissions, rulesets, protected branches and CODEOWNERS, workflow run history and environment deployment history, audit log streaming, Releases and workflow artefacts with retention controls, and hosted or isolated self-hosted runners that need patching, isolation and credential review. Power Platform Actions such as `backup-environment@v1` and `restore-environment@v1`, the Power Platform CLI's `pac admin` commands and Power Platform admin APIs cover environment backup, restore, copy, reset and administration from controlled jobs, provided a separate admin identity is used for administration and backups.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform governance and operations layer: generated per-environment identities and role choices with an explicit ownership record for each environment, secret and reusable workflow; secret scoping and rotation procedures; a deployment step for declarative security assignments (without creating users, teams, roles or connections, and with care around broad rules); a read-only environment comparison and scheduled analysis equivalent to Environment Analysis, honest about its scope and unassessed surfaces; evidence retention longer than your audit window, including workflow run history, deployment history and backup labels; alerts for failed or unexpected deployments, approval bypass attempts, environment setting changes, permission changes, secret expiry, policy changes and confirmed drift; and a process for reviewing environment protection rules, restricted deployment branches, inactive resources, hook safety and data privacy.

## References and implementation resources

These official references cover platform governance, data policy, audit, monitoring and the ALM4Dataverse operations and limits behind the implementation guidance. Provider-side supply-chain and identity references live in [securing the release supply chain](release-supply-chain.md#references-and-implementation-resources).

### Power Platform identity, environment governance and data policy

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

### Audit, monitoring and administration APIs

- [Manage Dataverse auditing](https://learn.microsoft.com/en-us/power-platform/admin/manage-dataverse-auditing) — enabling auditing, retention, and retrieving audit history.
- [View Power Platform admin logs in Microsoft Purview](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-power-platform-admin) — admin activity categories and Purview access.
- [Overview of Power Platform activity logging and auditing](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-overview) — log sources across Power Platform components.
- [Programmability and extensibility overview](https://learn.microsoft.com/en-us/power-platform/admin/programmability-extensibility-overview) — Power Platform API, SDKs, CLI, and PowerShell for admin automation.
- [Power Platform API authentication](https://learn.microsoft.com/en-us/power-platform/admin/programmability-authentication-v2) — registering apps and obtaining tokens for admin APIs.
- [Power Platform API permission reference](https://learn.microsoft.com/en-us/power-platform/admin/programmability-permission-reference) — granular permission names and scopes.
- [Power Platform API REST reference](https://learn.microsoft.com/en-us/rest/api/power-platform/) — environment, governance, licensing, and app-management endpoints.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.

### ALM4Dataverse operations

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

- [Enterprise ALM for Power Platform](overview.md)
- [Operations and security](operations.md)
- [Securing the release supply chain](release-supply-chain.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Building and validating a Power Platform release](build-process.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Approvals, promotion and recovery](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Choosing a Power Platform ALM approach](choosing-an-approach.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
