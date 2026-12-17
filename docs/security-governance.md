---
description: "Secure Power Platform pipelines and govern identities, secrets, environments, audit evidence, and lifecycle operations across the release path."
---

# Power Platform ALM security, governance, and operations

A release pipeline holds credentials that can change production. The people who request and approve releases trust the pipeline to deploy what they reviewed. An attacker who can edit a workflow, hook, or deployment configuration can often act with the same power as the deployment identity. That makes the pipeline part of the security boundary, not just a tool inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners, and artifacts. The other is governing what the pipeline may change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention, and cost. Operations connects them by producing evidence that controls worked, detecting drift, and giving people a repeatable response.

This page describes the trust boundaries in a Power Platform release path, practical controls for each boundary, and a governance model across teams. It compares how common delivery approaches divide these responsibilities, then explains the specific role of ALM4Dataverse. Platform security and administration documentation remains authoritative for product capabilities; this page focuses on applying them to ALM.

## Why the pipeline is part of the security boundary

A **trust boundary** is a place where code or authority moves between control contexts. In a release path, authority passes from a developer's commit, through reviewer approval, into a pipeline job, through a Microsoft Entra identity, and into Dataverse. Each crossing can fail differently:

- A change reaches a deployment branch without review.
- Pipeline code or a third-party action misuses deployment credentials.
- A stored secret or broad token is copied out of the CI platform.
- A deployment identity has more Dataverse or tenant permissions than its target requires.
- A hook exports data that policy says must not leave the environment.
- Authentication succeeds, but the change bypasses a connector or environment policy.

![Trust boundaries across source review, CI workers, identity and secrets, release artifacts, Dataverse targets, and audit and recovery](assets/diagrams/trust-boundaries.svg)

*Figure 1. Each boundary needs a control and a record. Source review is not enough once code runs with deployment credentials, and Dataverse permissions do not protect credentials in the CI platform.*

| Asset | Why it matters | Primary controls |
| --- | --- | --- |
| Source, hooks, configuration | Define what executes and reaches production | Protected branches, review, code owners, secret scanning |
| Pipeline definitions and approvals | Decide when execution runs and with which authority | Separate approvers, protected environments, restricted edit rights |
| Deployment identities and secrets | Can change environments and reach data | Federation or short-lived credentials, per-environment scope, least privilege |
| Runners and artifacts | Execute code and carry the deployed package | Trusted or ephemeral runners, pinned dependencies, artifact retention and write control |
| Environments, connections, data | Hold business operations and personal data | Security groups, application-user roles, connector policies, auditing |
| Audit and deployment records | Show what happened and support investigation | Provider logs, Dataverse auditing, activity logs, retention, alerting |

## Map trust boundaries and secure the release path

Consider the path a change takes. A developer opens a pull request, a reviewer approves it, and the merge triggers a build and deployment job. The job authenticates to Microsoft Entra ID, receives a short-lived token, and uses a scoped application identity to deploy to Dataverse. The outcome is recorded in the pipeline and in Dataverse audit or activity logs.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant Rev as Reviewer
    participant Repo as Protected repository
    participant CI as Pipeline runner
    participant Appr as Environment approver
    participant Entra as Microsoft Entra ID
    participant DV as Dataverse target
    participant Log as Audit and evidence

    Dev->>Repo: Open pull request
    Repo->>Rev: Request code owner review
    Rev->>Repo: Approve and merge to protected branch
    Repo->>CI: Start deployment job
    CI->>Appr: Request approval for named build and target
    Appr-->>CI: Approve or reject
    CI->>Entra: Request OIDC token for environment subject
    Entra-->>CI: Short-lived token for scoped identity
    CI->>CI: Resolve exact build and target settings
    CI->>DV: Import with least-privilege identity
    DV-->>CI: Result or pending status
    CI->>Log: Record build, approver, target, and outcome
```

*Figure 2. A secure release path combines review, environment approval, federated identity, least privilege, and separate evidence.*

Design habits follow from this flow:

- **Never give untrusted code production credentials.** Fork or external pull requests should not receive deployment credentials; build validation uses a disposable non-production environment and a low-privilege identity.
- **Keep identity per boundary.** The test deployment identity is not the production identity. The production approver is not the only person able to edit production hooks and workflow definitions.
- **Prefer short-lived credentials.** Workload identity federation (WIF), also called OpenID Connect (OIDC) federation, exchanges a platform token for an Entra token instead of storing a secret. Trust depends on exact issuer, subject, and audience values.
- **Make authorization explicit.** Grant a pipeline only the repository, environment, variable group, service connection, and pool access it needs.

## Secure the release supply chain

Supply-chain security for ALM means protecting everything that can influence what the pipeline runs and deploys. The aim is both to prevent attacks and to stop unreviewed configuration drift and accidental credential exposure.

### Use least-privilege tokens and permissions

On GitHub, declare `GITHUB_TOKEN` permissions explicitly at workflow or job level, usually read-only except for `id-token: write` on OIDC jobs. Organization and repository policies can enforce defaults, and environment protection rules control who may deploy. On Azure DevOps, jobs use a scoped build service identity whose permissions come from the project, repository, agent pool, service connections, variable groups, and environments. Grant permissions per resource rather than project-wide.

Power Platform adds another authorization layer. A deployment signs in through an Entra app registration and a Dataverse application user with roles sufficient for solution import and related operations. Standard ALM4Dataverse setup assigns System Administrator and System Customizer and recommends a separate identity and service account per environment. The process-owner service account is a licensed Dataverse user, not the application identity, and should also be scoped to its environment. Application-user roles and connection access are separate from CI permissions, so a successful run never proves least privilege.

### Prefer federation and scope secrets narrowly

Workload identity federation is preferred where the provider and target support it. Microsoft Entra ID documents federation with GitHub and Azure DevOps: the app registration trusts a specific external subject, such as a GitHub environment or Azure DevOps service connection, and issues a short-lived token. Review the exact subject when repositories, environments, or connection names change. Enable immutable subject claims deliberately, because other applications may still trust legacy subjects.

Client secrets remain necessary where federation is unavailable. Treat them as expiring credentials with an owner, expiry date, and rotation procedure. Store them in the CI secret store, never in source, artifacts, variables, or logs, and scope each to the environment or variable group that needs it. GitHub composite actions do not receive repository secrets automatically; each stage maps selected secrets explicitly. Azure DevOps pipelines must list each secret variable a script or hook requires. Narrow scope limits what one compromised job can read.

Keep non-sensitive identifiers, URLs, connection IDs, and tenant IDs as variables rather than secrets. Rotate credentials without rebuilding packages solely for that purpose, and review application users, service accounts, connection ownership, and approver membership at the same time.

### Protect the code and configuration that run with deployment rights

Review of application changes is not enough if someone can alter a workflow, hook, shared-template reference, or dependency version. Apply the same care to automation as to production code:

- Protect deployment branches, environment branches, and tags with rulesets or branch policies, required reviews, and status checks. Use code owners for workflows, hooks, configuration, and shared-template references.
- Restrict who can create releases, move deployment pointers, edit environments, and approve deployments. Keeping approval separate from edit rights is stronger than one group holding both.
- Pin third-party GitHub actions to full commit SHAs and review updates; Dependabot or similar tools can propose updates without merging automatically. On Azure DevOps, review marketplace extensions and task versions, and pin runtime dependencies such as PAC CLI, PowerShell modules, Node.js, and NuGet packages where supported.
- Review shared automation changes, forks, and imported upstream releases as carefully as application code. A shared template change affects every application following that ref.

### Trust the runner and preserve artifact integrity

Hosted runners are short-lived and maintained by the provider, which reduces persistence risk but not the need to protect job credentials. Self-hosted runners are common for private network access or long jobs and add risk: a job can leave credentials, files, caches, or Terraform state on disk for a later untrusted job. Isolate self-hosted agents by trust level, avoid running untrusted pull-request code on them, clean workspaces, and restrict network reachability.

Artifacts are executable release content because they include deployment scripts and hooks. Limit who can upload, replace, or delete them, and retain packages needed for recovery. Prefer building once and promoting that artifact so what you assess is what runs. Attestations and provenance records add evidence about how an artifact was built; they support, but do not replace, access control and review.

| Control area | GitHub Actions | Azure DevOps |
| --- | --- | --- |
| Token permissions | Explicit job `permissions`; `id-token: write` only for OIDC | Scoped job authorization and resource permissions |
| Credentials | OIDC federation; environment or repository secrets with explicit mapping | WIF service connections where supported; secret variables from variable groups |
| Code and config protection | Rulesets, required reviews, CODEOWNERS, environment branch policies | Branch policies, required reviewers, protected environments |
| Dependencies | Full SHA action pins, update bots, lockfiles | Reviewed extensions and task versions, pinned runtime dependencies |
| Runner trust | Hosted or isolated self-hosted runners | Microsoft-hosted or isolated self-hosted pools |
| Artifact handling | Build once, retention, optional attestations | Pipeline artifacts, retention, packaged deployment scripts |

## Govern identities, environments, and data

Pipeline security controls who can deploy. Power Platform governance controls what exists and who can reach it, and the two must agree: a tightly locked pipeline deploying into an open environment still leaves the business exposed.

| Governance area | Platform controls | ALM implications |
| --- | --- | --- |
| Tenant and identity access | Entra ID, Conditional Access, security groups, guest access settings, admin roles | Use dedicated deployment identities and service accounts; keep admin roles out of automation; review access regularly |
| Environment strategy | Managed environments, environment groups and rules, sharing limits, environment routing | Separate development, validation, and production; apply consistent rules; account for licensing |
| Data policies | DLP connector policies, endpoint controls, custom connector governance | Solutions adding connectors or endpoints must comply before deployment; policy changes can break running apps and flows |
| Data protection and residency | Dataverse auditing, Purview activity logs, region placement, retention, cross-geo controls | Export only intended configuration data; avoid personal data in repositories and artifacts; test restores and retention |
| Cost and capacity | Managed environment licensing, storage and capacity limits, runner minutes and paid parallelism | Budget for validation, backups, artifact retention, and long imports; monitor consumption |

**Environment groups and rules** let a policy published on a group lock the corresponding setting across member environments, so environment administrators cannot override it locally. **Managed environments** unlock sharing limits, extended backup retention, solution checker enforcement, and environment groups, and are required as targets for Power Platform Pipelines. They complement, rather than replace, deliberate environment and identity design.

**Data loss prevention (DLP) policies** define which connectors can be used together and can restrict endpoints. They interact with ALM in two directions. A solution adding a connector outside policy may import successfully but fail for makers, so validate against target policies before release. A tightened policy can break a production app or flow without any deployment, so treat policy changes as operational changes with communication and testing.

Auditing should cover administration and data access. Dataverse auditing records changes and access where enabled, with configurable retention, while Power Platform admin activity logs in Microsoft Purview capture environment lifecycle and setting changes. Use both with provider logs so an investigator can connect a pipeline approval to the identity that changed an environment.

## Make operations observable and repeatable

Operations turn controls into daily practice. The minimum is a named owner for each part of the release path, a few alerts that people actually review, documented runbooks, and a review cycle that changes policy when evidence shows a gap.

### Define a multi-team operating model

- **Platform team:** owns the shared automation version, provider organization policies, runner images, and pipeline patterns; reviews template changes; supports onboarding.
- **Application team:** owns its repository, solutions, hooks, data definitions, environment values, tests, and release decisions; keeps hooks repeatable and avoids exporting personal data.
- **Security and governance team:** owns Conditional Access, administrative roles, DLP and environment group policy, audit access, and access reviews; sets the control baseline.
- **Release managers and approvers:** authorize changes for their targets, confirm evidence, and decide during incidents whether to fix forward, redeploy, or restore.

Version and pin shared templates, review updates, test them on representative applications, and roll them out deliberately. Onboarding covers repository and environment access, approved identities, and runbook training. Offboarding removes repository access, approver membership, application users, service accounts, connections, scheduled jobs, and stale environments or backups. Document deployment, recovery, rotation, and incident procedures, and revisit them after incidents.

### Alert on what changes risk

Monitor failed or unexpected production deployments, approval rejections or bypass attempts, workflow or environment setting changes, elevated identity permissions, secret expiry, policy changes, confirmed drift, and retention settings that remove packages too soon. Provider audit logs, deployment run history, environment analysis reports, and Purview activity logs are evidence sources; route them where people review them.

```mermaid
flowchart LR
    A["Policy and architecture<br/>branch, identity, DLP, environment rules"] --> B["Pipeline and setup<br/>reviewed config, hooks, permissions"]
    B --> C["Deployment evidence<br/>approvals, logs, tags, audit"]
    C --> D{"Review against policy<br/>gaps, incidents, metrics"}
    D -- "Policy change" --> A
    D -- "Control change" --> B
    D -- "Drift or defect" --> E["Remediate<br/>fix pipeline, rotate, restore"]
    E --> B
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class A,B core
    class C neutral
    class D accent
    class E warn
```

*Figure 3. Governance is a feedback loop. Policies shape pipeline configuration and runtime controls; evidence from releases and audits shows whether the controls work and where policy must change.*

Useful measures include deployment frequency, lead time from merge to production, failed or reversed changes, time to restore service, approval waiting time, confirmed drift findings, secret age and expiry, unmanaged solutions, and whether recovery packages are still retained. Choose a small set, review trends, and avoid using them as individual performance targets.

## How common approaches handle security and governance

### Manual export and import

Manual delivery has almost no pipeline supply chain to secure because people export and import interactively. Governance depends on environment roles, Conditional Access, and manual discipline. Approvals are social or ticketed, files can be mishandled, and evidence is scattered. It may fit small or isolated environments with no automation identity, but it offers little separation of duties and weak traceability.

### Built-in Git integration

Built-in Git integration improves source governance through branches and pull requests. It creates no deployment supply chain, identity, or approval gate, so platform access and environment governance still apply to whoever imports. It is a source-control layer that must be paired with a governed release path.

### Power Platform Pipelines

Pipelines operates inside Power Platform and inherits its governance model. Administrators control the host, managed environments and environment groups, connector policies, and who can create or share pipelines. The admin deployment page shows deployments and approvals across hosts. Delegated deployment with a service principal or stage owner separates the requesting maker from the deploying identity, and approvals run through configured Power Automate flows or gated extensions.

The trade-offs are platform boundaries rather than defects. Pipelines does not replace provider controls for source review, secret management, or third-party supply chains, and it is not designed for multi-solution, unmanaged target, or cross-tenant delivery. Extensions add Power Automate flows and connections that also need ownership and monitoring. Organizations still own Conditional Access, DLP content, backups, capacity, and access reviews.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines offer the deepest control over the supply chain: you choose runner model, token permissions, federation subjects, secret storage, action or task pinning, artifact handling, and policy checks. They expose the most surface to misconfiguration: a permissive token, unpinned action, long-lived secret, or shared runner can undermine sound Dataverse governance. They fit organizations with platform security expertise and a maintenance owner; they fit poorly when built once and left unowned.

## How ALM4Dataverse approaches this

ALM4Dataverse works with the provider's security model rather than replacing it. Its generated workflows and pipelines encode a specific permission set, credential pattern, and packaging approach, while tenant governance, provider settings, and environment data remain yours.

- **Explicit provider permissions.** Generated GitHub workflows declare job-level token permissions: BUILD and EXPORT use `contents: write`, `actions: write`, and `id-token: write`; DEPLOY uses `contents: write`, `actions: read`, and `id-token: write`; IMPORT uses `contents: read` and `id-token: write`; COMPARE uses read access plus `id-token: write`. Azure DevOps templates use service connections and variable groups authorized per pipeline and target. Review these permissions against organization policy.
- **Federated identities by default.** Setup recommends WIF over client secrets, creates per-environment application identities, warns on reused identities or service accounts, and validates federated credential subjects. GitHub subjects can use the immutable owner and repository ID format when enabled; Azure DevOps WIF requires the ALM4Dataverse extension. Client-secret authentication remains available where federation is unavailable.
- **Scoped settings and secrets.** Target values and credentials live in GitHub environment variables and explicitly mapped secrets, or Azure DevOps variable groups and `secretVariables` lists. Composite actions receive only selected secrets, never an enumeration of the secret context. Setup can rotate credentials and warns about expiring or shared secrets; rotation is a planned action.
- **Pinned, reviewable automation.** Shared workflows pin third-party actions to reviewed commits, setup and runtime dependencies are pinned in configuration, and deployment packages snapshot shared scripts and the dependency lock. Upstream release tracking opens pull requests instead of updating shared code silently; audit fork differences and changed permissions before merging.
- **Security assignments and environment controls.** Declarative `securityAssignments` applies roles, column security profiles, and owner-team membership after data and hooks. It does not create users, teams, roles, or connections, and broad `Replace` or default-team rules carry warnings. Provider approvals and branch policies still govern promotion.
- **Read-only analysis and operations tooling.** Optional COMPARE reports drift and security-assignment changes without modifying the environment; it is a **PREVIEW** feature. The `alm4d` CLI supports identity, approval, environment, and plan commands, and the project dashboard provides a **PREVIEW** view of deployments and approvals.
- **Clear limits.** ALM4Dataverse does not configure Conditional Access, DLP, environment groups, backups, branch policies, or Dataverse roles, and does not guarantee recovery. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/), and [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access). Plan and runner limits are in [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

## Fit boundaries and trade-offs

| Approach | Governance built in | What you still own | Fit and limits |
| --- | --- | --- | --- |
| Manual export and import | Dataverse roles, auditing, DLP, backups | Approvals, artifact handling, evidence, repeatability | Small or isolated environments; weak traceability and separation of duties |
| Built-in Git integration | Source branches, commits, pull requests | Deployment identity, gates, supply-chain controls | Source governance only; needs a separate release path |
| Power Platform Pipelines | Managed environments, host administration, run history, delegated deployment, extension model | Source review, DLP content, Conditional Access, backups, extension flows, capacity | Good fit for maker-led single-solution delivery; limited multi-solution, unmanaged, and cross-tenant scenarios |
| Custom Azure DevOps or GitHub pipelines | Provider identity, environment, branch, secret, and approval primitives | Every supply-chain control and its ongoing maintenance | High control and flexibility; requires platform security ownership |
| ALM4Dataverse | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments, packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks, and review of shared updates | Fit for Git-based, config-driven delivery; more components to operate than in-product pipelines |

Whichever approach you choose, start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, an environment approval for production, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence; governance that is never tested tends to exist only on paper.

## References and custom-pipeline building blocks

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

### Provider pipeline security and identity

- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [GitHub Actions OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) — token claims, subjects, and permissions.
- [OpenID Connect concepts (GitHub)](https://docs.github.com/en/actions/concepts/security/openid-connect) — how OIDC federation works.
- [Configuring OpenID Connect in Azure (GitHub)](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — federated credential setup for Azure and Entra.
- [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflow-syntax-for-github-actions) — `permissions`, `environment`, concurrency, and workflow configuration.
- [GitHub token concepts](https://docs.github.com/en/actions/concepts/security/github_token) — `GITHUB_TOKEN` scope and permission behavior.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/security-for-github-actions/security-guides/using-secrets-in-github-actions) — secret storage and scoping.
- [Secrets concepts (GitHub)](https://docs.github.com/en/actions/concepts/security/secrets) — secret types, limits, and security considerations.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules and environment behavior.
- [Managing environments for deployment (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — environment configuration and plan prerequisites.
- [About rulesets (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branch and tag protection rules.
- [About protected branches (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — review and status-check requirements.
- [About code owners (GitHub)](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) — review routing for sensitive paths.
- [Artifact attestations (GitHub)](https://docs.github.com/en/actions/how-tos/security-for-github-actions/using-artifact-attestations) and [attestation concepts](https://docs.github.com/en/actions/concepts/security/artifact-attestations) — provenance and verification for build outputs.
- [Self-hosted runners (GitHub)](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) — architecture and security considerations.
- [Auto-update actions (GitHub)](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions) — keeping pinned action versions current.
- [Reviewing the audit log for your organization (GitHub)](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization) — auditing organization and repository activity.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) — secret handling, logging, and variable groups.
- [Pipeline permissions and security roles (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops) — authorization to pipelines and protected resources.
- [Job access tokens and scopes (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops) — build service identity and token scope.
- [Manage service connections (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints?view=azure-devops) — connection configuration, permissions, and workload identity federation.
- [Connect to Azure with a service connection (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) — workload identity federation and service-principal setup.
- [Variable groups (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) — variable and secret management and group permissions.
- [Environments and approvals (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) and [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — deployment protection for Azure Pipelines.
- [Branch policies (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — review and check requirements for protected branches.
- [Agents and agent pools (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/agents?view=azure-devops) — hosted and self-hosted agent models.
- [Auditing in Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops) — organization audit events and log retention.
- [Workload identity federation (Microsoft Entra)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — federated identity concepts and credential configuration.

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

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
