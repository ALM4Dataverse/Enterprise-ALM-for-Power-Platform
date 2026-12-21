---
description: "Secure the Power Platform release supply chain with trust boundaries, least-privilege tokens, federation, secret scoping, runner integrity and ALM4Dataverse."
---

# Securing the release supply chain

Your release pipeline holds credentials that can change production, and approvers trust it to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline may change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost.

Operations connects them by producing evidence, spotting drift and responding repeatably. The supply chain itself is covered here. For platform identities, environments, data, operating models and evidence, see [governance and operations](governance-and-operations.md); the [operations](operations.md) landing page connects both sides.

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
| Audit and deployment records | Show what happened and support investigation | Platform logs, Dataverse auditing, activity logs, retention, alerting |

![Governed deployment sequence from pull request review and environment approval through scoped OIDC identity, Dataverse import and recorded audit evidence](assets/diagrams/governance-sequence.svg)

*Figure 2. A secure release path combines review, approval, federated identity, least privilege and separate evidence.*

Follow a change along that path: a reviewed pull request merges, the build and deployment job authenticates to Microsoft Entra ID with a short-lived token, and a scoped application identity deploys to Dataverse; pipeline and Dataverse logs record the outcome. Keep identities per boundary, never give fork or external pull requests deployment credentials, and separate approval from edit rights.

## Secure the release supply chain

Supply-chain security protects everything that can influence what the pipeline runs and deploys: it prevents attacks and stops unreviewed configuration drift and accidental credential exposure. Prefer workload identity federation (WIF), also called OpenID Connect (OIDC) federation, wherever the platform and target support it: it exchanges a platform token for an Entra token instead of storing a secret, trusting exact issuer, subject and audience values.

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

### Include AI assistants and tools in the supply chain

AI assistants add a new layer of executable dependencies: a model endpoint or local client helper, MCP servers, plugins, prompt and skill packages, and the tools they call. Treat them with the same discipline as workflow actions and NuGet packages. Select approved assistants and tools deliberately; review what repositories, credentials or environments each can reach; pin versions where the platform supports it; verify downloaded helpers and packages; and watch for updates that add permissions. Do not let a desktop helper become an unreviewed route around pipeline controls. [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md) covers the trust model, and [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) covers the team view.

![Supply chain from model and assistant through tools and MCP servers, dependencies, and build and release, with controls to select, pin, scope secrets and monitor changes](assets/diagrams/ai-tooling-supply-chain.svg)

*Figure 1. Models, MCP tools, client helpers and packages are part of the release supply chain. Each layer needs deliberate selection, pinned versions, scoped credentials and an update routine.*

### Trust the runner and preserve artefact integrity

Hosted runners are short-lived and platform-maintained, reducing persistence risk, but still protect job credentials. Self-hosted runners are common for private network access or long jobs and add risk: a job can leave credentials, files, caches or Terraform state on disk for a later untrusted job. Isolate self-hosted agents by trust level and never run untrusted pull-request code on them.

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

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse builds strong supply-chain controls into its generated pipelines. Job permissions such as `contents: write` restricted per stage are written into generated workflow and pipeline files from `alm-config.psd1` for review; packages snapshot shared scripts and the dependency lock; downloads are checksum-verified against published sums; and the stable pointer moves only after validation. Where used, the **PREVIEW** setup assistant pins and checksum-verifies downloaded helpers and runtime packages on first use and never holds deployment credentials.

To configure this, add each environment's identity and explicitly mapped secrets in guided setup's authentication step (or record them in `alm-config.psd1`). Prefer workload identity federation over client secrets; Azure DevOps federation uses the default ALM4Dataverse task, GitHub uses OIDC, and setup warns until reused identities are separated. Tenant governance stays yours. For more information see [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Supply-chain hardening is concrete in both dialects: least-privilege tokens, pinned actions and tools, federated identities, and evidence published per run.

```yaml
# GitHub Actions — declare permissions explicitly and pin by commit SHA
permissions: { contents: read, id-token: write }  # drop id-token where federation is unused
steps:
- uses: actions/checkout@<full-commit-sha>
- uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
  with:
    environment-url: ${{ vars.DATAVERSE_URL }}
    solution-file: ./out/ContosoCore.zip
```

On Azure DevOps, give each target its own service connection and review it like code. The import task signs in with that connection, and the connection's permissions decide what the job can reach:

```yaml
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
```

Have an update bot propose pinned-version updates as reviewed pull requests rather than merging them silently. Isolate self-hosted agents by trust level and never run untrusted pull-request code on them with deployment credentials. Publish checksums for artefacts you hand downstream. None of this is exotic. It is the accumulation of boring controls that decides whether a compromised action becomes a production incident.

## References and implementation resources

These references cover the platform-side controls behind the supply chain; platform governance, audit and ALM4Dataverse operations references live in [governance and operations](governance-and-operations.md#references-and-implementation-resources).

### Platform pipeline security and identity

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

- [The pro-code shift](pro-code-shift.md)
- [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md)
- [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md)
- [Enterprise ALM for Power Platform](overview.md)
- [Operations and security](operations.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Building and validating a Power Platform release](build-process.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
