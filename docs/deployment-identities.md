---
description: "How to separate Power Platform deployment, process-owner and runtime identities, authenticate pipelines and apply least privilege with ALM4Dataverse."
---

# Deployment identities, authentication, and credential lifecycle

Getting your artefact and its settings right isn't much use if the wrong identity deploys it or owns the flows afterwards. In Power Platform ALM you're dealing with several identities at once: the person or pipeline doing the deployment, the application identity the pipeline authenticates as, the licensed user that owns and activates cloud flows, and sometimes a managed identity that plug-ins use at runtime.

Mix them up and you get flows owned by a service principal, environments nobody can confidently rebuild, or an expiring secret that takes a pipeline down without a single source change.

The identities involved, the authentication methods available to pipeline identities, least privilege and per-environment isolation, rotation and revocation, and what still needs manual or per-environment preparation are all part of the same design. For target settings and secret resolution, see [Environment-specific settings, connections, and secrets](settings-and-secrets.md). For how each target's connections are created, shared and mapped, see [Connections and connection references in ALM](connections-and-connection-references.md).

## Identities for deployment, ownership, and runtime

| Identity | Purpose | Typical permissions | Lifecycle |
| --- | --- | --- | --- |
| Setup identity | Human running setup or provisioning | Entra, CI, and Dataverse admin rights | Interactive; never used at runtime |
| Pipeline application identity | Entra app and service principal for automation | Application user, normally System Administrator and System Customizer or a tested narrower set; Power Platform API RBAC as needed | Per environment; rotated and revoked by the platform team |
| Process owner (service account) | Licensed Dataverse user owning and activating flows | Process licences, roles, connection access, group membership | Per environment; owned by operations or application team |
| Plug-in managed identity | Entra or user-assigned managed identity for signed plug-ins | Least-privilege Azure RBAC and federated credentials | Shared or per environment; configured with `managedIdentities` in ALM4Dataverse |

The **setup identity** changes repositories and configuration; an administrator's interactive sign-in proves nothing about the pipeline application user. Verify the pipeline identity separately: its application user has the expected roles, the app registration has Dataverse `user_impersonation` with admin consent, and its service connection or environment credentials are authorised.

The **pipeline application identity** authenticates to Dataverse and, when required, the Power Platform API. Standard setup grants System Administrator and System Customizer because imports, plug-in steps and related operations need broad rights; tighter roles must be tested against every enabled operation, including Solution Checker, Power Platform settings, app installs and security assignments. Power Platform API calls need a tenant-scoped RBAC role for the service principal; see the ALM4Dataverse [authentication reference](https://alm4dataverse.github.io/stable/config/github-secrets/#app-registration-permissions).

The **process owner** needs licences, roles, connection access and group membership under a stable service account, not an individual. Share target connections with it where flows need them. ALM4Dataverse guided setup can place the user in a business unit and assign roles from it; deployment reads only the owner UPN. See [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [why both users are needed](https://alm4dataverse.github.io/stable/faqs/#why-are-an-application-user-and-a-service-account-user-both-needed).

A **plug-in managed identity** is a runtime identity for code inside Dataverse, not the deployment identity. ALM4Dataverse replaces its application ID per environment and reports federated credential values for Entra ID; see [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/). The docs define no pooled multi-identity pipeline model: the pattern is one application identity and one process owner per environment, with optional per-solution owners and plug-in managed identities.

## Authentication methods for pipeline identities

![CI pipeline requesting a short-lived token from Entra ID, calling Dataverse APIs, applying settings and imports, and receiving results and evidence](assets/diagrams/deployment-identity-sequence.svg)

*Figure 1. A pipeline identity obtains a token from Microsoft Entra ID and acts as a Dataverse application user in the target environment.*

| Method | How it authenticates | Secret in CI | Rotation and expiry | Support and fit |
| --- | --- | --- | --- | --- |
| Workload identity federation (OIDC/WIF) | CI presents a short-lived signed token for an access token | None | No secret expiry; subject must stay exact | Preferred where available; GitHub and ALM4Dataverse Azure DevOps extension |
| Client secret | App registration password | Yes, scoped secret | Rotate before expiry; values not retrievable | Portable fallback; needed for Azure DevOps Build Tools task mode, available on GitHub |
| Certificate credential | CI signs an assertion with a registered private key | Private key or certificate secret | Certificate lifecycle and key protection | Entra and custom pipelines; ALM4Dataverse guided setup offers WIF or client secret |
| Managed identity | Azure compute token from instance metadata | None | Platform-managed | Self-hosted agents or Azure compute automation; unavailable to hosted runners |

**Workload identity federation** trusts an external identity instead of a long-lived secret. GitHub jobs need `id-token: write` and a federated credential with issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange`, and a subject matching repository and environment; formats are immutable or legacy, and matching is case-sensitive. On Azure DevOps, use the issuer and subject shown by the service connection. See [ALM4Dataverse Entra ID federated credential setup](https://alm4dataverse.github.io/stable/config/github-secrets/#entra-id-federated-credential-setup).

**Client secrets** are portable, but someone has to track expiry, rotate before lapse and update every environment and connection using the value; an unrotated secret can break a pipeline without source changes. Use separate secrets per environment, store them only in CI, and automate expiry reminders. The ALM4Dataverse extension supports WIF and client secret; Build Tools task mode supports client secret only.

**Certificates** can be stronger than shared secrets when the private key is protected, but they add key management; Entra accepts a signed assertion instead of a secret. **Managed identities** suit Azure infrastructure such as a self-hosted agent on an Azure VM, with no secret to store or rotate. Hosted runners can't use managed identity, and a pipeline managed identity is different from the Power Platform managed identity that plug-ins use.

## Least privilege and per-environment isolation

Use a distinct application identity and process owner per environment to limit blast radius and keep production permissions in production only; ALM4Dataverse setup warns when identities are reused until you separate them.

![Path from a developer or agent through the central Power Platform API to shared environment URLs, contrasted with the identity boundary where roles decide which environments a token can reach and separate principals per environment reduce blast radius](assets/diagrams/central-api-network-boundary.svg)

*Figure 2. A network firewall sees the central Power Platform API host, not the individual environment. Environment isolation comes from distinct identities, application users and roles, not from routing.*

**Environment isolation is an identity boundary, not a network boundary.** Clients call a central Power Platform API host and select an environment in the request. A firewall allowing that host does not separate development from production, and a token issued to a principal is valid in every environment where that principal has an application user and role. One shared deployment identity with access to all three environments becomes a single point of compromise. Scope separate principals and application users per environment, give assistants and agent tools their own limited access rather than reusing a pipeline identity, and keep production credentials out of developer tools. [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) explains the practical and team limits.

Start Dataverse roles from real needs; narrower roles must be validated against every enabled feature. Avoid Global Administrator and Power Platform Administrator for pipeline identities, and grant only the Power Platform API permissions and RBAC role operations require.

Platform permissions are separate. On Azure DevOps, authorise only pipelines needing each service connection and variable group, and use approvals and exclusive locks. On GitHub, scope secrets to environments; in ALM4Dataverse, map only the secrets each stage needs, because its shared actions never enumerate all repository secrets.

Anyone able to edit workflows, hooks or `alm-config.psd1` on a deployment branch influences code run with deployment credentials, so apply branch protection, reviewers and narrow write access. See [Pipeline access](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/#pipeline-access), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations), and [Power Platform release supply chain security](release-supply-chain.md).

## Rotation, revocation, and lifecycle

Workload identity federation needs no secret rotation, but repository or environment renames and subject changes can break a federated credential. Document each environment's issuer, subject and audience, prefer one credential per environment, and remove unused credentials to revoke access.

For client secrets, record expiry and ownership. Rotate by creating a new password credential, updating the matching environment secret or service connection, running a verification job, then removing the old credential after an overlap. If a secret leaks, create a replacement, revoke the exposed credential immediately and review audit logs.

Also review certificate renewal for plug-in managed identities, Azure RBAC and Power Platform API assignments, and connection ownership when roles change. Transferring flow ownership may require sharing connections with a new service account and updating the target variable. Keep break-glass access separate.

> [!IMPORTANT]
> **Use one identity per environment.** Separate application users, owners and credentials by
> environment. Prefer federation to stored secrets, and record expiry and rotation ownership
> for every credential that remains.

## What still needs manual or per-environment preparation

| Task | Why it stays outside deployment | Practical approach |
| --- | --- | --- |
| Creating Power Platform connections | Connector sign-in and OAuth consent are often interactive; credentials are sensitive | Create per environment, share with process owner, record connection IDs |
| Sharing connections | Authorisation tied to ownership and runtime needs | Include in provisioning; recheck on owner change |
| App users, roles, process-owner licensing | Need Dataverse or admin centre decisions, licences, group membership | Provision once per environment, review and verify periodically |
| Admin consent and Power Platform API roles | Need elevated Entra or Power Platform permissions | Grant through controlled admin process; keep pipeline minimal |
| Security principals, roles, teams, profiles | Must exist before assignment rules run; names must match targets | Create via provisioning, solutions, data, or hooks; prefer Entra group teams |
| Key Vault access, backups, change windows | Azure administration, retention, cost, human accountability | Provision separately, confirm backups, configure platform approvals |

ALM4Dataverse guided setup can create or reuse the app registration and service connection, create the application user where permitted, store values, and configure hooks and settings. It doesn't create environments, connections, security principals or app packages, and pipelines neither create users nor grant sharing. Custom pipelines leave all of that preparation to your own provisioning and setup steps.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse makes deployment and process ownership explicit per environment: one application identity deploys and one licensed process-owner user owns runtime processes.

Guided setup's authentication step can create or reuse the app registration, prefers workload identity federation on both Azure DevOps and GitHub (Azure DevOps uses the default ALM4Dataverse task; GitHub uses OIDC), warns when identities are reused across environments, and can place the service account in a named business unit (blank means root). Treat assistants and agent tools as separate scoped principals, not as users of the deployment identity.

At DEPLOY, plug-in runtime identities are patched per target.

To configure this, add each environment's identity and process owner in guided setup's authentication step (or record them in `alm-config.psd1`). Provisioning environments, connections and principals stays yours. For more information see [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Identities are pipeline inputs: service connections on Azure DevOps, app credentials or OIDC on GitHub. The rule is the same either way: one identity per environment, federation over secrets, and a deployment identity that never approves itself.

```yaml
# GitHub Actions — one protected environment per target, app credentials from its secrets
jobs:
  deploy:
    environment: PROD
    runs-on: windows-latest
    steps:
      - uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
        with:
          environment-url: ${{ vars.DATAVERSE_URL }}
          app-id: ${{ vars.POWERPLATFORM_CLIENT_ID }}
          tenant-id: ${{ vars.POWERPLATFORM_TENANT_ID }}
          client-secret: ${{ secrets.POWERPLATFORM_CLIENT_SECRET }}
          solution-file: ./release/ContosoCore.zip
```

```yaml
# Azure DevOps — service connection per target, selected per stage
steps:
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
```

Microsoft's Build Tools tasks authenticate with client secrets in task mode, so an Azure DevOps pipeline that cannot use workload identity federation must rotate a secret. The process owner is a separate licensed user, not the deployment identity; confusing the two produces flows that never activate.

## References and implementation resources

### Identities, federation, and application users

- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — short-lived token exchange and federated credential configuration.
- [Managed identity overview for Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) — managed identities for plug-ins and app code, including federated credentials.
- [Manage application users in the Power Platform admin center](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — application users, security roles, and service principals in environments.
- [Power Platform API authentication](https://learn.microsoft.com/en-us/power-platform/admin/programmability-authentication-v2) — registering a service principal with Power Platform and acquiring API tokens.

### Platform secrets and environment protection

- [Configuring OpenID Connect in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — GitHub Actions OIDC setup, `id-token: write`, and Azure login.
- [Create and use a service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — Azure DevOps service connection types, authorisation, and pipeline permissions.

### ALM4Dataverse settings and identity documentation

- [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) — application identity and service account responsibilities, WIF versus client secret, and reuse warnings.
- [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/) — runtime names, WIF setup, secret mapping, precedence, and credential flow.
- [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — Power Platform service connection setup, WIF and client secret modes, and best practices.
- [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/) — per-environment application IDs and federated credentials for signed plug-ins.
- [Rotate credentials and review access](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — operational credential review guidance.

## Related reading

- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/)
- [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/)
