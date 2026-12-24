---
description: "Separate who deploys, who owns the flows and who uses the app: pipeline identities, federation or secrets, least privilege, rotation and assignments."
---

# Identities and access

Getting your artefact and its settings right isn't much use if the wrong identity deploys it or owns the flows afterwards. In Power Platform ALM you're dealing with several identities at once: the person or pipeline doing the deployment, the application identity the pipeline authenticates as, the licensed user that owns and activates cloud flows, and sometimes a managed identity that plug-ins use at runtime.

## Four identities, four jobs

| Identity | Purpose | Typical permissions | Lifecycle |
| --- | --- | --- | --- |
| Setup identity | Human running setup or provisioning | Entra, CI, and Dataverse admin rights | Interactive; never used at runtime |
| Pipeline application identity | Entra app and service principal for automation | Application user, normally System Administrator and System Customizer or a tested narrower set; Power Platform API RBAC as needed | Per environment; rotated and revoked by the platform team |
| Process owner (service account) | Licensed Dataverse user owning and activating flows | Process licences, roles, connection access, group membership | Per environment; owned by operations or application team |
| Plug-in managed identity | Entra or user-assigned managed identity for signed plug-ins | Least-privilege Azure RBAC and federated credentials | Shared or per environment; configured with `managedIdentities` in ALM4Dataverse |

The **pipeline application identity** authenticates to Dataverse and, when required, the Power Platform API. Standard setup grants System Administrator and System Customizer because imports, plug-in steps and related operations need broad rights; tighter roles must be tested against every enabled operation, including Solution Checker, Power Platform settings, app installs and security assignments. Power Platform API calls need a tenant-scoped RBAC role for the service principal; see the ALM4Dataverse [authentication reference](https://alm4dataverse.github.io/stable/config/github-secrets/#app-registration-permissions).

The **process owner** needs licences, roles, connection access and group membership under a stable service account, not an individual. Share target connections with it where flows need them. ALM4Dataverse guided setup can place the user in a business unit and assign roles from it; deployment reads only the owner UPN. See [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [why both users are needed](https://alm4dataverse.github.io/stable/faqs/#why-are-an-application-user-and-a-service-account-user-both-needed).

## How the pipeline signs in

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

## One identity per environment

Use a distinct application identity and process owner per environment to limit blast radius and keep production permissions in production only; ALM4Dataverse setup warns when identities are reused until you separate them.

![Path from a developer or agent through the central Power Platform API to shared environment URLs, contrasted with the identity boundary where roles decide which environments a token can reach and separate principals per environment reduce blast radius](assets/diagrams/central-api-network-boundary.svg)

*Figure 2. A network firewall sees the central Power Platform API host, not the individual environment. Environment isolation comes from distinct identities, application users and roles, not from routing.*

**A firewall rule for a shared Power Platform API host doesn't separate development from production.** Dataverse also has environment-specific endpoints. Tokens have an intended audience; the risk is that one broadly authorised identity can obtain access to several targets. Keep production credentials away from developer tools and [agent sessions](ai-agents-in-delivery.md).

### Can you narrow the deployment role?

Start in a disposable target with a separate identity. Remove the broad grants, assign the proposed role and rehearse a clean install and an upgrade. Include plug-in registration, publishing and [security assignments](#roles-teams-and-assignments). Record the operation and missing privilege for each failure. Also prove that the identity can't deploy to another target.

If an operation still needs administrative rights, restrict the connection to the reviewed deployment job, require independent approval, monitor its use and set a date to retest. Don't extend that exception to the runtime account.

Anyone able to edit workflows, hooks or `alm-config.psd1` on a deployment branch influences code run with deployment credentials, so apply branch protection, reviewers and narrow write access. See [Pipeline access](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/#pipeline-access), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations), and [Dependencies and the supply chain](release-supply-chain.md).

## Rotate and revoke

Workload identity federation needs no secret rotation, but repository or environment renames and subject changes can break a federated credential. Document each environment's issuer, subject and audience, prefer one credential per environment, and remove unused credentials to revoke access.

For client secrets, record expiry and ownership. Rotate by creating a new password credential, updating the matching environment secret or service connection, running a verification job, then removing the old credential after an overlap. If a secret leaks, create a replacement, revoke the exposed credential immediately and review audit logs.

## What you still prepare by hand

| Task | Why it stays outside deployment | Practical approach |
| --- | --- | --- |
| Creating Power Platform connections | Connector sign-in and OAuth consent are often interactive; credentials are sensitive | Create per environment, share with process owner, record connection IDs |
| Sharing connections | Authorisation tied to ownership and runtime needs | Include in provisioning; recheck on owner change |
| App users, roles, process-owner licensing | Need Dataverse or admin centre decisions, licences, group membership | Provision once per environment, review and verify periodically |
| Admin consent and Power Platform API roles | Need elevated Entra or Power Platform permissions | Grant through controlled admin process; keep pipeline minimal |
| Security principals, roles, teams, profiles | Must exist before assignment rules run; names must match targets | Create via provisioning, solutions, data, or hooks; prefer Entra group teams |
| Key Vault access, backups, change windows | Azure administration, retention, cost, human accountability | Provision separately, confirm backups, configure platform approvals |

## Roles, teams and assignments

Solution packages can carry security role definitions and column security profiles, but they can't carry the users, teams and business-unit-specific principals that exist only in each target environment. Those assignments are environment configuration. Applying them explicitly after deployment closes the gap between shipped definitions and usable access. Without that step, you've shipped the roles but nobody can use them.

- Role and column security profile definitions can ship as solution components, while
  role assignments depend on principals that differ by environment.
- User and team IDs differ across environments, and team names are unique only within a
  business unit.
- Default teams are tied to business units and are system-managed; assigning broad roles
  to deployment identities or modifying default teams can create governance and support
  problems.
- Assignments are additive in many paths, so rerunning or layering them can grant more
  access than intended.

![Security role and profile definitions travel in the solution, while principals, direct roles, profile assignments and owner-team membership are applied per target after deployment](assets/diagrams/role-definition-vs-assignment.svg)

*Figure 3. Solution packages carry security definitions; target environments receive principal assignments, profiles and owner-team membership after deployment.*

### Who should gain or lose access?

**Prefer group-based membership.** Use Microsoft Entra security groups or group teams for stable membership where supported, so user changes happen in Entra ID rather than in each Dataverse environment. Use business units deliberately for business-unit-specific roles.

**Check effective access.** A supervisor has Reader and Case Reviewer directly in one business unit. Adding Dispatcher leaves both in place. Replacing the direct set with Dispatcher removes both within that scope. Team membership might still grant read access. Check that the supervisor can assign a case but can't read another team's restricted notes.

**Make assignments idempotent and ordered.** Support add versus replace semantics where needed, leave unmanaged roles alone unless a rule explicitly manages them, and remember that assignments run after data and post-deployment hooks that may create required teams. Never create or delete system-managed default teams through data tooling.

**Verify after deployment.** Check effective permissions, column security profiles, team memberships and process-owner access in the target environment. Record what was assigned without exposing personal data in broad logs. A role assigned in a pipeline log isn't the same thing as a permission that works.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Set the deployment identity and process owner](https://alm4dataverse.github.io/stable/setup/authentication-options/) separately for each environment. Setup warns when you reuse one but won't stop you.

[Add a security assignment](https://alm4dataverse.github.io/stable/usage/security-assignments/). Role definitions still travel in the solution. DEPLOY creates no users or teams, and replacing direct roles removes any you didn't list in that business unit.

## References and implementation resources

- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — short-lived token exchange and federated credential configuration.
- [Manage application users in the Power Platform admin center](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — application users, security roles, and service principals in environments.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) - Dataverse security model.

## Related reading

- [Settings, connections and secrets](settings-and-secrets.md): what the process owner needs.
- [Dependencies and the supply chain](release-supply-chain.md): protect the code that uses these identities.
- [Governance and operations](governance-and-operations.md): review access after go-live.
