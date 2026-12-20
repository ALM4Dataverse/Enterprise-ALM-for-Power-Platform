---
description: "How to separate Power Platform deployment, process-owner and runtime identities, authenticate pipelines and apply least privilege with ALM4Dataverse."
---

# Deployment identities, authentication, and credential lifecycle

Getting your artefact and its settings right isn't much use if the wrong identity deploys it or owns the flows afterwards. In Power Platform ALM you're dealing with several identities at once: the person or pipeline doing the deployment, the application identity the pipeline authenticates as, the licensed user that owns and activates cloud flows, and sometimes a managed identity that plug-ins use at runtime. Mix them up and you get flows owned by a service principal, environments nobody can confidently rebuild, or an expiring secret that takes a pipeline down without a single source change.

This page explains the identities involved, the authentication methods available to pipeline identities, least privilege and per-environment isolation, rotation and revocation, and what still needs manual or per-environment preparation. For target settings and secret resolution, see [Environment-specific settings, connections, and secrets](settings-and-secrets.md). For how each target's connections are created, shared and mapped, see [Connections and connection references in ALM](connections-and-connection-references.md).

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

Start Dataverse roles from real needs; narrower roles must be validated against every enabled feature. Avoid Global Administrator and Power Platform Administrator for pipeline identities, and grant only the Power Platform API permissions and RBAC role operations require.

Provider permissions are separate. On Azure DevOps, authorise only pipelines needing each service connection and variable group, and use approvals and exclusive locks. On GitHub, scope secrets to environments; in ALM4Dataverse, map only needed secrets through `secrets-json`, because its shared actions never enumerate all repository secrets. Anyone able to edit workflows, hooks or `alm-config.psd1` on a deployment branch influences code run with deployment credentials, so apply branch protection, reviewers and narrow write access. See [Pipeline access](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/#pipeline-access), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations), and [Power Platform release supply chain security](release-supply-chain.md).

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
| Key Vault access, backups, change windows | Azure administration, retention, cost, human accountability | Provision separately, confirm backups, configure provider approvals |

ALM4Dataverse guided setup can create or reuse the app registration and service connection, create the application user where permitted, store values, and configure hooks and settings. It doesn't create environments, connections, security principals or app packages, and pipelines neither create users nor grant sharing. Custom pipelines leave all of that preparation to your own provisioning and setup steps.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse's pattern is one application identity and one process owner per environment. Guided setup can create or reuse the app registration and service connection, create the application user where permitted, store values, and configure hooks and settings; it warns when identities are reused until you separate them. A solution can override the process owner with `serviceAccountUpnConfigKey`, and plug-in managed identities are configured with `managedIdentities`, with their application ID replaced per environment and federated credential values reported for Entra ID. Deployment reads only the process owner's UPN and assigns and activates processes for that user.

On Azure DevOps, the default `ALM4DataverseSetConnectionVariables@1` task turns the service connection into federated variables, which is what makes workload identity federation the default route rather than the exception — Microsoft's Build Tools task mode supports client secrets only, so a custom pipeline that needs federation has to supply equivalent logic itself. Setup can also place the service account in a named business unit instead of the root unit (v1.39.0 and later), moving an existing user when you choose it; an empty business unit means root and is never written as an empty value.

Setup doesn't create environments, connections, security principals or app packages, and pipelines neither create users nor grant sharing; those remain provisioning tasks for your team.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route and provides guided app registration and service connection creation or reuse, application-user creation where permitted, stored values, hooks and settings configuration, identity-reuse warnings, WIF or client secret support, and per-environment plug-in managed identity handling. Custom Azure DevOps pipelines and custom GitHub Actions workflows can use provider authentication primitives and Entra identities, but you must build and maintain the identity provisioning, credential lifecycle and isolation around them.

### Custom Azure DevOps pipeline

Azure DevOps and Power Platform Build Tools provide service connections, workload identity federation where the service connection type and tenant support it, Key Vault-backed variable groups for client secrets, `PowerPlatformWhoAmi@2` for identity verification, and pipeline environment approvals. To match ALM4Dataverse you would have to build and maintain a separate Entra application, Dataverse application user and Power Platform service connection for each target environment with only the roles that target needs; choose between federation and Key Vault-stored client secrets and record who owns rotation for any client secret or certificate; keep build, export, deployment and tenant-admin identities separate; add verification with `PowerPlatformWhoAmi@2` before deployment; and arrange Azure Pipelines environment approvals so the deploying service connection cannot approve its own production release.

### Custom GitHub Actions workflow

GitHub Actions and Microsoft's Power Platform Actions provide one Entra application and Dataverse application user per target stored in that GitHub environment's secrets or federated with an Entra credential scoped to the repository, branch and environment; the actions currently authenticate with `app-id`, `client-secret` and `tenant-id`, while GitHub's OIDC token can authenticate `pac` CLI steps for secretless federation. To match ALM4Dataverse you would have to build and maintain the per-target identity and secret setup or federation configuration, grant `id-token: write` only to jobs that need federation, use a GitHub environment per target so secrets and reviewers are scoped correctly, keep tenant-admin or environment-creation identities separate from deployment identities, record secret expiry and rotation ownership, and never share one application user across development, test and production.

## References and implementation resources

### Identities, federation, and application users

- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — short-lived token exchange and federated credential configuration.
- [Managed identity overview for Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) — managed identities for plug-ins and app code, including federated credentials.
- [Manage application users in the Power Platform admin center](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — application users, security roles, and service principals in environments.
- [Power Platform API authentication](https://learn.microsoft.com/en-us/power-platform/admin/programmability-authentication-v2) — registering a service principal with Power Platform and acquiring API tokens.

### Provider secrets and environment protection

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
