---
description: "Secure the Power Platform release supply chain with trust boundaries, least-privilege tokens, federation, secret scoping, runner integrity and ALM4Dataverse."
---

# Securing the release supply chain

Your release pipeline holds credentials that can change production, and approvers trust it to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline may change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost. Operations connects them by producing evidence, spotting drift and responding repeatably. This chapter covers the supply chain with ALM4Dataverse — the primary enterprise implementation route this guide uses — and compares what custom Azure DevOps pipelines and custom GitHub Actions workflows provide natively. For platform identities, environments, data, operating models and evidence, see [governance and operations](governance-and-operations.md); the [operations](operations.md) landing page connects both sides.

## Why the pipeline is part of the security boundary

A **trust boundary** is a place where code or authority moves between control contexts. In a release path, authority passes from a developer's commit, through reviewer approval, into a pipeline job, through a Microsoft Entra identity, and into Dataverse. Each crossing can fail in its own way:

- A change reaches a deployment branch without review.
- Pipeline code or a third-party action misuses deployment credentials, or a stored secret or broad token is copied out of the CI platform.
- A deployment identity has more Dataverse or tenant permissions than its target requires, or the change bypasses a connector or environment policy.
- A hook exports data that policy says must not leave the environment.

![Trust boundaries across source review, CI workers, identity and secrets, release artefacts, Dataverse targets, and audit and recovery](assets/diagrams/trust-boundaries.svg)

*Figure 1. Each boundary needs a control and a record; source review doesn't protect CI credentials, and Dataverse permissions don't protect the CI platform.*

| Asset | Why it matters | Primary controls |
| --- | --- | --- |
| Source, hooks, configuration | Define what executes and reaches production | Protected branches, review, code owners, secret scanning |
| Pipeline definitions and approvals | Decide when execution runs and with which authority | Separate approvers, protected environments, restricted edit rights |
| Deployment identities and secrets | Can change environments and reach data | Federation or short-lived credentials, per-environment scope, least privilege |
| Runners and artefacts | Execute code and carry the deployed package | Trusted or ephemeral runners, pinned dependencies, artefact retention and write control |
| Environments, connections, data | Hold business operations and personal data | Security groups, application-user roles, connector policies, auditing |
| Audit and deployment records | Show what happened and support investigation | Provider logs, Dataverse auditing, activity logs, retention, alerting |

![Governed deployment sequence from pull request review and environment approval through scoped OIDC identity, Dataverse import and recorded audit evidence](assets/diagrams/governance-sequence.svg)

*Figure 2. A secure release path combines review, approval, federated identity, least privilege and separate evidence.*

Follow a change along that path: a reviewed pull request merges, the build and deployment job authenticates to Microsoft Entra ID with a short-lived token, and a scoped application identity deploys to Dataverse; pipeline and Dataverse logs record the outcome. Keep identities per boundary, never give fork or external pull requests deployment credentials, and separate approval from edit rights.

## Secure the release supply chain

Supply-chain security protects everything that can influence what the pipeline runs and deploys: it prevents attacks and stops unreviewed configuration drift and accidental credential exposure. Prefer workload identity federation (WIF), also called OpenID Connect (OIDC) federation, wherever the provider and target support it: it exchanges a platform token for an Entra token instead of storing a secret, trusting exact issuer, subject and audience values.

### Use least-privilege tokens and permissions

On GitHub, declare `GITHUB_TOKEN` permissions explicitly at workflow or job level, usually read-only except `id-token: write` on OIDC jobs; repository policies enforce defaults and environment protection rules control who may deploy. On Azure DevOps, jobs use a scoped build service identity with permissions from the project, repository, agent pool, service connections, variable groups and environments. Grant permissions per resource, not project-wide.

Power Platform adds another authorisation layer: deployments sign in through an Entra app registration and a Dataverse application user scoped for solution import and related operations; per-environment identities and service accounts reduce the blast radius. The process-owner service account is a licensed Dataverse user, separate from the application identity. Application-user roles and connection access are separate from CI permissions, so a successful run never proves least privilege.

### Prefer federation and scope secrets narrowly

Microsoft Entra ID documents federation with GitHub and Azure DevOps: the app registration trusts a specific external subject, such as a GitHub environment or an Azure DevOps service connection, and issues a short-lived token. Review the subject whenever repositories, environments or connections change, and enable immutable subject claims deliberately because other applications may still trust legacy ones.

Client secrets remain necessary where federation isn't available. Treat them as expiring credentials with an owner, expiry date and rotation procedure. Store them in the CI secret store — never in source, artefacts, variables or logs — and scope each to the environment or variable group that needs it. GitHub composite actions receive only explicitly mapped secrets; Azure DevOps pipelines must list each secret variable a script or hook needs.

Keep non-sensitive identifiers, URLs, connection IDs and tenant IDs as variables rather than secrets. Rotate credentials without rebuilding packages, and review application users, service accounts, connection ownership and approver membership at the same time.

### Protect the code and configuration that run with deployment rights

Reviewing application changes isn't enough if someone can alter a workflow, hook, shared-template reference or dependency version; give automation the same care as production code. See [Dependencies and pinning](dependencies-and-pinning.md).

- Protect deployment branches, environment branches and tags with rulesets or branch policies, required reviews and status checks, and use code owners for workflows, hooks and shared-template references.
- Restrict who can create releases, move deployment pointers, edit environments and approve deployments; keep approval separate from edit rights.
- Pin third-party GitHub actions to full commit SHAs and review updates with Dependabot or similar tools. On Azure DevOps, review marketplace extensions and task versions, and pin runtime dependencies such as PAC CLI, PowerShell modules, Node.js and NuGet packages where supported.
- Review shared automation, forks and upstream releases like application code; a template change affects every application following that ref.

### Trust the runner and preserve artefact integrity

Hosted runners are short-lived and provider-maintained, reducing persistence risk, but still protect job credentials. Self-hosted runners are common for private network access or long jobs and add risk: a job can leave credentials, files, caches or Terraform state on disk for a later untrusted job. Isolate self-hosted agents by trust level and never run untrusted pull-request code on them.

> [!WARNING]
> **Untrusted pull requests must not receive deployment credentials.** Isolate self-hosted
> runners by trust level, avoid running fork code on privileged agents, and keep secret
> scope tied to protected environments.

Artefacts are executable release content because they include deployment scripts and hooks. Limit who can upload, replace or delete them, retain packages needed for recovery, and build once so what you assess is what runs. Attestations and provenance records evidence how an artefact was built; they support access control and review but don't replace them.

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

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the generated provider setup, then review its security choices against your policy rather than assuming they match. Its generated files encode a specific permission set, credential pattern and packaging approach; tenant governance, provider settings and environment data remain yours.

- **Declared provider permissions.** Generated GitHub workflows declare job-level token permissions: BUILD and EXPORT use `contents: write`, `actions: write` and `id-token: write`; DEPLOY uses `contents: write`, `actions: read` and `id-token: write`; IMPORT uses `contents: read` and `id-token: write`; COMPARE uses read access plus `id-token: write`. Review these against organisation policy.
- **Federated identities and role choices.** Setup prefers WIF over client secrets, creates per-environment application identities, warns on reused identities or service accounts, and validates federated credential subjects. Setup-created application users receive System Administrator and System Customizer; review whether those roles fit each target and keep process ownership on a separate licensed identity where possible. GitHub subjects can use the immutable owner and repository ID format when enabled; Azure DevOps WIF requires the `ALM4DataverseSetConnectionVariables@1` task.
- **Secret scoping.** Composite actions receive only explicitly mapped secrets, never an enumeration of the secret context. Setup can rotate credentials and warns about expiring or shared secrets; rotation is a planned action.
- **Reviewable shared automation.** Packages snapshot shared scripts and the dependency lock, and upstream release tracking opens pull requests instead of updating shared code silently. Audit fork differences and changed permissions before merging.
- **Verified downloads and stable pointers.** Setup scripts, the CLI download and bootstrap tools are published with `SHA256SUMS` and verified before use, and a release only moves the stable pointer after validation passes for that commit. Following a floating reference remains a deliberate choice; see [dependencies and pinning](dependencies-and-pinning.md).

Provider approvals and branch policies still govern promotion. ALM4Dataverse doesn't configure Conditional Access, DLP, environment groups, backups, branch policies or Dataverse roles, and doesn't guarantee recovery; tenant governance, provider settings and environment data remain yours. Declarative security assignments, read-only COMPARE environment analysis (**PREVIEW**) and the `alm4d` governance commands are covered in [governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this). See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/), [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for supply-chain security, and what you would extend to match ALM4Dataverse. Either remains valid when you need a control ALM4Dataverse doesn't provide, though the generated automation, identity wiring and review become your team's engineering product. See [approaches compared](approach-comparison.md) and [choosing an approach](choosing-an-approach.md).

**Fit boundaries and trade-offs.** Every route still needs the same platform controls: security groups, DLP policies, managed environments, role assignments, audit settings and Conditional Access remain managed in the Power Platform admin centre.

| Route | What it supplies natively | Limits and what you extend or own | Fit |
| --- | --- | --- | --- |
| ALM4Dataverse (primary) | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments and packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks and shared-update maintenance ownership | Git-based, configuration-driven delivery on Azure DevOps or GitHub |
| Custom Azure DevOps pipeline (alternative) | Service connections, variable groups, environment approvals, branch policies, agent pools, audit logs, deployment history | Every supply-chain control, workflow and identity templates, secret scoping and rotation, security assignments, drift comparison, runner ownership | Established Azure DevOps teams with platform security ownership |
| Custom GitHub Actions workflow (alternative) | Environment protection, OIDC, scoped secrets with explicit mapping, rulesets, CODEOWNERS, action pinning, audit logs | Every workflow control, workflow and identity templates, pinned action maintenance, plan-aware approval gates, security assignments, drift comparison, runner ownership | Established GitHub teams with platform security ownership |

### Custom Azure DevOps pipeline

Azure DevOps natively provides scoped job authorisation and resource permissions, service connections with workload identity federation, secret variables and Key Vault-backed variable groups, repository policies with required reviewers, protected environments and approvals, organisation audit logs, deployment history, pipeline artefacts with retention, and Microsoft-hosted or isolated self-hosted agent pools. Power Platform Build Tools and the Power Platform CLI add solution, data and environment operations.

To match ALM4Dataverse you would build and maintain the Power Platform supply-chain layer: generated, reviewable per-environment pipelines and identities with WIF preferred, federated subjects validated and a declared permission set per stage; explicit secret scoping, rotation and warnings for shared or expiring credentials; versioned shared templates and packaged scripts with pinned runtime and marketplace task versions; a dedicated licensed process owner per target; validation of external inputs from the reviewed commit; retained run logs, build manifests and approval evidence; isolation of untrusted pull-request code from deployment agents; and security-assignment deployment and drift comparison equivalent to Environment Analysis.

### Custom GitHub Actions workflow

GitHub Actions natively provides explicit job-level token permissions, OIDC federation, environment- and repository-scoped secrets with explicit mapping, environment protection rules and required reviewers where the plan allows, rulesets, protected branches and CODEOWNERS, full-SHA action pinning with update tooling, hosted or isolated self-hosted runners, artefact attestations, Releases and organisation audit logs. Power Platform Actions and the Power Platform CLI add solution, data and environment operations.

To match ALM4Dataverse you would build and maintain the Power Platform supply-chain layer: generated, reviewable per-environment workflows and identities with OIDC federation preferred, federated subjects validated (including immutable owner and repository ID subjects where supported) and explicit secret mapping, scoping and rotation; reusable workflows and composite actions with an upstream review process; pinned runtime dependencies and shared scripts snapshotted with the package; trigger choices so untrusted pull-request code never runs with write tokens or deployment secrets; validation of external inputs from the reviewed commit; retained artefacts, attestations or checksums, deployment history and approval records; and security-assignment deployment and drift comparison equivalent to Environment Analysis.

Whichever route you choose, start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, a production approval, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence.

## References and implementation resources

These references cover the provider-side controls behind this chapter; platform governance, audit and ALM4Dataverse operations references live in [governance and operations](governance-and-operations.md#references-and-implementation-resources).

### Provider pipeline security and identity

- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [GitHub Actions OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) — token claims, subjects, and permissions.
- [Configuring OpenID Connect in Azure (GitHub)](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — federated credential setup for Azure and Entra.
- [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflow-syntax-for-github-actions) — `permissions`, `environment`, concurrency, and workflow configuration.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/security-for-github-actions/security-guides/using-secrets-in-github-actions) — secret storage and scoping.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules and environment behaviour.
- [About rulesets (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — branch and tag protection rules.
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
- [Operations and security](operations.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Building and validating a Power Platform release](build-process.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
