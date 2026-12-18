---
description: "Secure enterprise Power Platform release pipelines: trust boundaries, least-privilege tokens, federation, secret scoping, runner integrity and ALM4Dataverse."
---

# Power Platform release supply chain security

Your release pipeline holds credentials that can change production, and approvers trust it to deploy what they reviewed. If an attacker can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool inside it.

This chapter covers the release supply chain itself with ALM4Dataverse — the primary enterprise implementation route this book uses — and compares what custom Azure DevOps pipelines and custom GitHub Actions workflows provide natively with what you would have to extend to match. For identities, environments and data across the platform, see [governance and operations](governance-and-operations.md); the [security and governance overview](security-governance.md) puts both sides together.

## Why the pipeline is part of the security boundary

A **trust boundary** is a place where code or authority moves between control contexts. In a release path, authority passes from a developer's commit, through reviewer approval, into a pipeline job, through a Microsoft Entra identity, and into Dataverse. Each crossing can fail in its own way:

- A change reaches a deployment branch without review.
- Pipeline code or a third-party action misuses deployment credentials.
- A stored secret or broad token is copied out of the CI platform.
- A deployment identity has more Dataverse or tenant permissions than its target requires.
- A hook exports data that policy says must not leave the environment.
- Authentication succeeds, but the change bypasses a connector or environment policy.

![Trust boundaries across source review, CI workers, identity and secrets, release artefacts, Dataverse targets, and audit and recovery](assets/diagrams/trust-boundaries.svg)

*Figure 1. Each boundary needs a control and a record. Source review is not enough once code runs with deployment credentials, and Dataverse permissions do not protect credentials in the CI platform.*

| Asset | Why it matters | Primary controls |
| --- | --- | --- |
| Source, hooks, configuration | Define what executes and reaches production | Protected branches, review, code owners, secret scanning |
| Pipeline definitions and approvals | Decide when execution runs and with which authority | Separate approvers, protected environments, restricted edit rights |
| Deployment identities and secrets | Can change environments and reach data | Federation or short-lived credentials, per-environment scope, least privilege |
| Runners and artefacts | Execute code and carry the deployed package | Trusted or ephemeral runners, pinned dependencies, artefact retention and write control |
| Environments, connections, data | Hold business operations and personal data | Security groups, application-user roles, connector policies, auditing |
| Audit and deployment records | Show what happened and support investigation | Provider logs, Dataverse auditing, activity logs, retention, alerting |

## Map trust boundaries and secure the release path

Think about the path a change actually takes. A developer opens a pull request, a reviewer approves it, and the merge triggers a build and deployment job. The job authenticates to Microsoft Entra ID, receives a short-lived token, and uses a scoped application identity to deploy to Dataverse. The outcome is recorded in the pipeline and in Dataverse audit or activity logs.

![Governed deployment sequence from pull request review and environment approval through scoped OIDC identity, Dataverse import and recorded audit evidence](assets/diagrams/governance-sequence.svg)

*Figure 2. A secure release path combines review, environment approval, federated identity, least privilege, and separate evidence.*

Design habits that follow from this flow:

- **Never give untrusted code production credentials.** Fork or external pull requests shouldn't receive deployment credentials. Build validation uses a disposable non-production environment and a low-privilege identity.
- **Keep identity per boundary.** The test deployment identity isn't the production identity. The production approver shouldn't be the only person able to edit production hooks and workflow definitions.
- **Prefer short-lived credentials.** Workload identity federation (WIF), also called OpenID Connect (OIDC) federation, exchanges a platform token for an Entra token instead of storing a secret. Trust depends on exact issuer, subject and audience values.
- **Make authorisation explicit.** Grant a pipeline only the repository, environment, variable group, service connection and pool access it needs.

> [!IMPORTANT]
> **Treat the pipeline as part of the security boundary.** A change can reach production
> through reviewed code, a modified workflow, a hook, a shared template or a compromised
> token; protect all of those paths with least privilege and review.

## Secure the release supply chain

Supply-chain security for ALM means protecting everything that can influence what the pipeline runs and deploys. The aim is twofold: prevent attacks, and stop unreviewed configuration drift and accidental credential exposure.

### Use least-privilege tokens and permissions

On GitHub, declare `GITHUB_TOKEN` permissions explicitly at workflow or job level, usually read-only except for `id-token: write` on OIDC jobs. Organisation and repository policies can enforce defaults, and environment protection rules control who may deploy. On Azure DevOps, jobs use a scoped build service identity whose permissions come from the project, repository, agent pool, service connections, variable groups and environments. Grant permissions per resource rather than project-wide.

Power Platform adds another authorisation layer. A deployment signs in through an Entra app registration and a Dataverse application user with roles sufficient for solution import and related operations; dedicated identities and service accounts per environment reduce the blast radius. The process-owner service account is a licensed Dataverse user, not the application identity, and should also be scoped to its environment. Application-user roles and connection access are separate from CI permissions, so a successful run never proves least privilege.

### Prefer federation and scope secrets narrowly

Workload identity federation is the preferred option wherever the provider and target support it. Microsoft Entra ID documents federation with GitHub and Azure DevOps: the app registration trusts a specific external subject, such as a GitHub environment or an Azure DevOps service connection, and issues a short-lived token. Review the exact subject whenever repositories, environments or connection names change. Enable immutable subject claims deliberately, because other applications may still trust legacy subjects.

Client secrets remain necessary where federation isn't available. Treat them as expiring credentials with an owner, an expiry date and a rotation procedure. Store them in the CI secret store — never in source, artefacts, variables or logs — and scope each one to the environment or variable group that needs it. GitHub composite actions don't receive repository secrets automatically; each stage maps selected secrets explicitly. Azure DevOps pipelines must list each secret variable that a script or hook requires. Narrow scope limits what one compromised job can read.

Keep non-sensitive identifiers, URLs, connection IDs and tenant IDs as variables rather than secrets. Rotate credentials without rebuilding packages solely for that purpose, and review application users, service accounts, connection ownership and approver membership at the same time.

### Protect the code and configuration that run with deployment rights

Reviewing application changes isn't enough if someone can alter a workflow, hook, shared-template reference or dependency version. Give automation the same care as production code. For the repeatability and security consequences of pinned versus unpinned tools, actions and packages, see [Dependencies and pinning](dependencies-and-pinning.md).

- Protect deployment branches, environment branches and tags with rulesets or branch policies, required reviews and status checks. Use code owners for workflows, hooks, configuration and shared-template references.
- Restrict who can create releases, move deployment pointers, edit environments and approve deployments. Keeping approval separate from edit rights is stronger than letting one group hold both.
- Pin third-party GitHub actions to full commit SHAs and review updates; Dependabot or similar tools can propose updates without merging automatically. On Azure DevOps, review marketplace extensions and task versions, and pin runtime dependencies such as PAC CLI, PowerShell modules, Node.js and NuGet packages where supported.
- Review shared automation changes, forks and imported upstream releases as carefully as application code. A shared template change affects every application following that ref.

### Trust the runner and preserve artefact integrity

Hosted runners are short-lived and provider-maintained. That reduces persistence risk, but you still need to protect job credentials. Self-hosted runners are common when you need private network access or long jobs, and they add risk: a job can leave credentials, files, caches or Terraform state on disk for a later untrusted job. Isolate self-hosted agents by trust level, avoid running untrusted pull-request code on them, clean workspaces and restrict network reachability.

> [!WARNING]
> **Untrusted pull requests must not receive deployment credentials.** Isolate self-hosted
> runners by trust level, avoid running fork code on privileged agents, and keep secret
> scope tied to protected environments.

Artefacts are executable release content because they include deployment scripts and hooks. Limit who can upload, replace or delete them, and retain packages needed for recovery. Prefer building once and promoting that artefact so that what you assess is what runs. Attestations and provenance records add evidence about how an artefact was built; they support access control and review, but they don't replace them.

| Control area | GitHub Actions | Azure DevOps |
| --- | --- | --- |
| Token permissions | Explicit job `permissions`; `id-token: write` only for OIDC | Scoped job authorisation and resource permissions |
| Credentials | OIDC federation; environment or repository secrets with explicit mapping | WIF service connections where supported; secret variables from variable groups |
| Code and config protection | Rulesets, required reviews, CODEOWNERS, environment branch policies | Branch policies, required reviewers, protected environments |
| Dependencies | Full SHA action pins, update bots, lockfiles | Reviewed extensions and task versions, pinned runtime dependencies |
| Runner trust | Hosted or isolated self-hosted runners | Microsoft-hosted or isolated self-hosted pools |
| Artefact handling | Build once, retention, optional attestations | Pipeline artefacts, retention, packaged deployment scripts |

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the generated provider setup, then review its security choices rather than assuming they match your policy. Its generated files encode a specific permission set, credential pattern and packaging approach; tenant governance, provider settings and environment data remain yours.

- **Declared provider permissions.** Generated GitHub workflows declare job-level token permissions: BUILD and EXPORT use `contents: write`, `actions: write` and `id-token: write`; DEPLOY uses `contents: write`, `actions: read` and `id-token: write`; IMPORT uses `contents: read` and `id-token: write`; COMPARE uses read access plus `id-token: write`. Review these permissions against organisation policy.
- **Federated identities and role choices.** Setup prefers WIF over client secrets, creates per-environment application identities, warns on reused identities or service accounts, and validates federated credential subjects. Setup-created application users receive System Administrator and System Customizer; review whether those roles fit each target and keep process ownership on a separate licensed identity where possible. GitHub subjects can use the immutable owner and repository ID format when enabled; Azure DevOps WIF requires the ALM4Dataverse extension.
- **Secret scoping.** Composite actions receive only explicitly mapped secrets, never an enumeration of the secret context. Setup can rotate credentials and warns about expiring or shared secrets; rotation is a planned action.
- **Reviewable shared automation.** Deployment packages snapshot shared scripts and the dependency lock, and upstream release tracking opens pull requests instead of updating shared code silently. Audit fork differences and changed permissions before merging.

Provider approvals and branch policies still govern promotion; tenant governance, provider configuration and environment lifecycle belong to you. Declarative security assignments, read-only COMPARE environment analysis (**PREVIEW**) and the `alm4d` governance commands are covered in [governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for supply-chain security, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but the generated automation, identity wiring and review process become your team's engineering product.

### Custom Azure DevOps pipeline

Azure DevOps natively provides scoped job authorisation and resource permissions, service connections with workload identity federation, secret variables and Key Vault-backed variable groups, repository policies with required reviewers, protected environments and approvals, organisation audit logs, environment deployment history, pipeline artefacts with retention, and Microsoft-hosted or isolated self-hosted agent pools. Power Platform Build Tools and the Power Platform CLI add solution, data and environment operations that can run in controlled stages.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform supply-chain layer: generated and reviewable per-environment pipelines and identities with workload identity federation preferred over client secrets and federated credential subjects validated; a declared permission set per stage that is reviewed against organisation policy; explicit secret scoping, rotation procedures and warnings for shared or expiring credentials; versioned shared templates with an upstream review process instead of silent updates; packaged shared scripts with pinned runtime dependencies and marketplace task versions reviewed as supply-chain changes; a dedicated licensed process owner per target; and a deployment path that validates external inputs such as solution source, data packages, container images and scripts from the reviewed commit. You would also need a process for retaining run logs, build manifests and approval evidence, preventing untrusted pull-request code from reaching agents with deployment credentials, and providing a security-assignment step and drift comparison equivalent to Environment Analysis.

### Custom GitHub Actions workflow

GitHub Actions natively provides explicit job-level token permissions, OIDC federation, environment- and repository-scoped secrets with explicit mapping, environment protection rules and required reviewers where the plan allows, rulesets, protected branches and CODEOWNERS, full-SHA action pinning with update tooling, hosted or isolated self-hosted runners, artefact attestations, Releases and organisation audit logs. Power Platform Actions and the Power Platform CLI add solution, data and environment operations that can run in controlled jobs.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform supply-chain layer: generated and reviewable per-environment workflows and identities with OIDC federation preferred over client secrets and federated credential subjects validated, including immutable owner and repository ID subjects where supported; explicit secret mapping, scoping and rotation procedures; reusable workflows and composite actions versioned and reviewed with an upstream update process; pinned runtime dependencies and shared scripts snapshotting with the deployment package; careful handling of trigger choices so untrusted pull-request code never runs with write tokens or deployment secrets; and a deployment path that validates external inputs such as solution source, data packages, container images and scripts from the reviewed commit. You would also need to keep artefacts, attestations or checksums, deployment history and approval records as evidence, provide a security-assignment step and drift comparison equivalent to Environment Analysis, and document which platform controls and ownership checks remain with your team.

## References and implementation resources

These official references cover the provider-side controls behind this chapter. Platform governance, audit and ALM4Dataverse operations references live in [governance and operations](governance-and-operations.md#references-and-implementation-resources).

### Provider pipeline security and identity

- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [GitHub Actions OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) — token claims, subjects, and permissions.
- [OpenID Connect concepts (GitHub)](https://docs.github.com/en/actions/concepts/security/openid-connect) — how OIDC federation works.
- [Configuring OpenID Connect in Azure (GitHub)](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — federated credential setup for Azure and Entra.
- [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflow-syntax-for-github-actions) — `permissions`, `environment`, concurrency, and workflow configuration.
- [GitHub token concepts](https://docs.github.com/en/actions/concepts/security/github_token) — `GITHUB_TOKEN` scope and permission behaviour.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/security-for-github-actions/security-guides/using-secrets-in-github-actions) — secret storage and scoping.
- [Secrets concepts (GitHub)](https://docs.github.com/en/actions/concepts/security/secrets) — secret types, limits, and security considerations.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules and environment behaviour.
- [Managing environments for deployment (GitHub)](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — environment configuration and plan prerequisites.
- [About rulesets (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branch and tag protection rules.
- [About protected branches (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — review and status-check requirements.
- [About code owners (GitHub)](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) — review routing for sensitive paths.
- [Artefact attestations (GitHub)](https://docs.github.com/en/actions/how-tos/security-for-github-actions/using-artifact-attestations) and [attestation concepts](https://docs.github.com/en/actions/concepts/security/artifact-attestations) — provenance and verification for build outputs.
- [Self-hosted runners (GitHub)](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) — architecture and security considerations.
- [Auto-update actions (GitHub)](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions) — keeping pinned action versions current.
- [Reviewing the audit log for your organisation (GitHub)](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization) — auditing organisation and repository activity.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) — secret handling, logging, and variable groups.
- [Pipeline permissions and security roles (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops) — authorisation to pipelines and protected resources.
- [Job access tokens and scopes (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops) — build service identity and token scope.
- [Manage service connections (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints?view=azure-devops) — connection configuration, permissions, and workload identity federation.
- [Connect to Azure with a service connection (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) — workload identity federation and service-principal setup.
- [Variable groups (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) — variable and secret management and group permissions.
- [Environments and approvals (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) and [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — deployment protection for Azure Pipelines.
- [Branch policies (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — review and check requirements for protected branches.
- [Agents and agent pools (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/agents?view=azure-devops) — hosted and self-hosted agent models.
- [Auditing in Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops) — organisation audit events and log retention.
- [Workload identity federation (Microsoft Entra)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — federated identity concepts and credential configuration.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
