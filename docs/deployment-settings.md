---
description: "How to resolve environment-specific Dataverse settings, connections, environment variables, process owners, and deployment identities safely and consistently."
---

# Dataverse deployment settings, connections, and identities

A release artifact travels unchanged from development to test and production, but its application cannot be entirely environment-neutral. Flows need environment-specific connections and endpoints, deployed cloud flows need a licensed owner that remains after the job finishes, and secrets must never travel inside the artifact.

**Deployment settings** bridge one immutable artifact and many targets: connection IDs, environment-variable values, process ownership, organization and Power Platform settings, and the deployment identity. Mistakes here cause classic "it worked in test" failures: flows point at a development SharePoint site, sit owned by a disabled maker, or fail because a secret expired. This page explains the layers, identities, validation, and manual preparation each environment still needs.

## Three layers of target configuration

Think of target configuration as three inputs that combine at deployment time rather than one shared settings file.

![Three configuration sources resolving into one effective target configuration](assets/diagrams/configuration-layers.svg)

*Figure 1. Three inputs combine at deployment: the source-controlled baseline, the target environment overlay, and the runtime identity and secrets, resolved into an effective configuration that is never committed as one shared value set.*

The **source-controlled baseline** holds solution definitions, variable defaults, deployment settings keys, asset definitions, organization-setting maps, and security rules. It is reviewed, versioned, and packed into the artifact; it describes what the application expects, not which environment it lives in.

The **environment overlay** supplies connection IDs, variable values, process-owner identity, and environment settings for one target, in CI environment-scoped configuration such as GitHub environment variables or an Azure DevOps variable group, not Git.

The **runtime identity and secrets** layer adds the Dataverse application user and roles plus the pipeline credential; secrets stay in the secret store and reach only jobs that need them.

Resolving these layers in order, validating, and applying them at the right deployment step produces the effective target configuration, never committed as one shared value set.

## Environment-specific values and where they come from

| Value or setting | Defined in source | Supplied or created in target | Secret | Notes |
| --- | --- | --- | --- | --- |
| Solution components | Solution source and packages | Imported by deployment | No | Portable release content |
| Environment variable definitions and defaults | Solution definition | Managed definition; value is target customization | Depends | Defaults safe, never production values |
| Environment variable values | Key or placeholder | Provider variable or secret | If sensitive | May use Key Vault |
| Connection references | Solution | Target connection ID | No | Connection must exist and be usable by owner |
| Connections and sharing | Not in source | Created and shared by admin or maker | Credential stays with connector | Deployment does not create or share |
| Process owner (service account) | Owner key or setting | Licensed Dataverse user UPN | No | Owns and activates flows; not deployment identity |
| Organization and Power Platform settings | Pre- and post-deployment maps | Dataverse or Power Platform APIs | Via placeholders | Post-deployment maps restore tightened settings |
| Security assignments and Dynamics 365 apps | Rules and minimum versions | Principals and roles must exist; apps installed or upgraded | No | No principal creation; app install cannot be rolled back |

A **connection reference** is a solution component pointing to a connection; deployment supplies the target **connection ID**, not the Dataverse `connectionreference` record ID. The **process owner** is a licensed Dataverse user owning and activating flows, not the Entra application identity performing the import.

Import validates that referenced connections are usable by the connection reference owner, so target connections must belong to or be shared with the identity owning deployed processes. Supplying a connection ID neither creates nor shares a connection; plan connections, sharing, users, teams, roles, and Key Vault access as provisioning.

## Deployment settings files

Microsoft's deployment settings format is a JSON file that pre-populates connection references and environment-variable values for automated import. Generate a template with `pac solution create-settings --solution-zip <path> --settings-file <file>`, fill in target values, and pass it to `pac solution import --settings-file <file>` or the Build Tools import task with `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.

```json
{
  "EnvironmentVariables": [
    {
      "SchemaName": "contoso_APIEndpoint",
      "Value": "https://api.contoso.com"
    }
  ],
  "ConnectionReferences": [
    {
      "LogicalName": "contoso_sharedsharepointonline_abc12",
      "ConnectionId": "00000000-0000-0000-0000-000000000000",
      "ConnectorId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"
    }
  ]
}
```

The example uses reserved placeholders; a real file uses the connection reference schema name, a target connection ID from **Data > Connections**, and the matching connector ID. Generated files usually start with empty values.

The format is explicit, per-solution, usable with PAC CLI and Build Tools, validated during import, and easy to diff. Because it is plaintext, render secret values at deploy time from CI secrets. One file describes one solution, while applications often contain several. It covers only connection references and environment variables: process ownership, connection sharing, organization and Power Platform settings, security assignments, app prerequisites, and infrastructure are outside scope, and a committed file drifts as the solution changes. A common pattern keeps a keys-and-defaults template in Git, renders the target file at deployment, and validates every key before import.

## Precedence and validation at deployment

Resolution should be predictable: the artifact supplies structure and defaults, the target overlay supplies values, and secrets supply sensitive values at runtime. An explicit target value overrides a solution default; existing values change only when deployment supplies one, and omitting a key need not clear it. Missing placeholder variables fail unless a filter supplies a default. Ownership and security assignments are explicit steps, not inferred from packages.

```mermaid
flowchart TB
    A["Artifact: solution definitions, defaults, and templates"] --> D["Resolve effective target configuration"]
    B["Target overlay: connection IDs, variable values, process owner, settings keys"] --> D
    C["Runtime identity: application user and scoped secret or federated token"] --> D
    D --> E{"Required values present and references valid?"}
    E -->|Missing or invalid| F["Fail before changing the target"]
    E -->|Valid| G["Apply pre-deployment settings and prerequisites"]
    G --> H["Import solutions in dependency order"]
    H --> I["Processes, data, hooks, security assignments, post-deployment settings"]
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    class A,B,C,D,G,H,I core
    class E accent
    class F warn
```

*Figure 2. Configuration resolution checks the baseline, target overlay, and identity before the deployment applies settings or imports solutions.*

Validate early; a half-failed deployment has already changed something. Discovery confirms every connection reference and variable has a target value; identity checks confirm the application user, roles, process owner, connections, sharing, and Power Platform API permissions are usable. Import validates references against target connections; later steps verify principals and settings keys and types.

Validation is not atomic: import, app installation, settings, hooks, and security assignments can partially complete before failure, so make hooks idempotent and record what ran. Deployment success is not functional acceptance. The preview Environment Analysis report compares supplied values privately.

## Identities for deployment, ownership, and runtime

| Identity | Purpose | Typical permissions | Lifecycle |
| --- | --- | --- | --- |
| Setup identity | Human running setup or provisioning | Entra, CI, and Dataverse admin rights | Interactive; never used at runtime |
| Pipeline application identity | Entra app and service principal for automation | Application user, normally System Administrator and System Customizer or a tested narrower set; Power Platform API RBAC as needed | Per environment; rotated and revoked by the platform team |
| Process owner (service account) | Licensed Dataverse user owning and activating flows | Process licenses, roles, connection access, group membership | Per environment; owned by operations or application team |
| Plug-in managed identity | Entra or user-assigned managed identity for signed plug-ins | Least-privilege Azure RBAC and federated credentials | Shared or per environment; configured with `managedIdentities` |

The **setup identity** changes repositories and configuration; an administrator's interactive sign-in proves nothing about the pipeline application user. Verify the pipeline identity separately: its application user has the expected roles, the app registration has Dataverse `user_impersonation` with admin consent, and its service connection or environment credentials are authorized.

The **pipeline application identity** authenticates to Dataverse and, when required, the Power Platform API. Standard setup grants System Administrator and System Customizer because imports, plug-in steps, and related operations need broad rights; tighter roles must be tested against every enabled operation, including Solution Checker, Power Platform settings, app installs, and security assignments. Power Platform API calls need a tenant-scoped RBAC role for the service principal; see the [authentication reference](https://alm4dataverse.github.io/stable/config/github-secrets/#app-registration-permissions).

The **process owner** needs licenses, roles, connection access, and group membership under a stable service account, not an individual. Share target connections with it where flows need them. Guided setup can place the user in a business unit and assign roles from it; deployment reads only the owner UPN. See [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [why both users are needed](https://alm4dataverse.github.io/stable/faqs/#why-are-an-application-user-and-a-service-account-user-both-needed).

A **plug-in managed identity** is a runtime identity for code inside Dataverse, not the deployment identity. ALM4Dataverse replaces its application ID per environment and reports federated credential values for Entra ID; see [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/). The docs define no pooled multi-identity pipeline model: its pattern is one application identity and one process owner per environment, with optional per-solution owners and plug-in managed identities.

## Authentication methods for pipeline identities

```mermaid
sequenceDiagram
    autonumber
    participant CI as CI pipeline
    participant Entra as Entra ID
    participant DV as Dataverse

    CI->>Entra: Request token with secret or federated assertion
    Note over CI,Entra: Subject must match repository, environment, or service connection
    Entra-->>CI: Short-lived access token for Dataverse
    CI->>DV: Call WhoAmI and solution APIs
    CI->>DV: Apply settings, import, assign processes, activate
    DV-->>CI: Result and evidence
```

*Figure 3. A pipeline identity obtains a token from Microsoft Entra ID and acts as a Dataverse application user in the target environment.*

| Method | How it authenticates | Secret in CI | Rotation and expiry | Support and fit |
| --- | --- | --- | --- | --- |
| Workload identity federation (OIDC/WIF) | CI presents a short-lived signed token for an access token | None | No secret expiry; subject must stay exact | Preferred where available; GitHub and ALM4Dataverse Azure DevOps extension |
| Client secret | App registration password | Yes, scoped secret | Rotate before expiry; values not retrievable | Portable fallback; needed for Azure DevOps Build Tools task mode, available on GitHub |
| Certificate credential | CI signs an assertion with a registered private key | Private key or certificate secret | Certificate lifecycle and key protection | Entra and custom pipelines; guided setup offers WIF or client secret |
| Managed identity | Azure compute token from instance metadata | None | Platform-managed | Self-hosted agents or Azure compute automation; unavailable to hosted runners |

**Workload identity federation** trusts an external identity instead of a long-lived secret. GitHub jobs need `id-token: write` and a federated credential with issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange`, and a subject matching repository and environment; formats are immutable or legacy, and matching is case-sensitive. On Azure DevOps, use the issuer and subject shown by the service connection. See [Entra federated credential setup](https://alm4dataverse.github.io/stable/config/github-secrets/#entra-id-federated-credential-setup).

**Client secrets** are portable, but someone must track expiry, rotate before lapse, and update every environment and connection using the value; an unrotated secret can break a pipeline without source changes. Use separate secrets per environment, store them only in CI, and automate expiry reminders.

**Certificates** can be stronger than shared secrets when the private key is protected, but add key management; Entra accepts a signed assertion instead of a secret. **Managed identities** suit Azure infrastructure such as a self-hosted agent on an Azure VM, with no secret to store or rotate. Hosted runners cannot use managed identity, and pipeline managed identity differs from the Power Platform managed identity plug-ins use.

## Least privilege and per-environment isolation

Use a distinct application identity and process owner per environment to limit blast radius and keep production permissions with production only; setup warns when identities are reused until separated.

Start Dataverse roles from real needs; narrower roles must be validated against every enabled feature. Avoid Global Administrator and Power Platform Administrator for pipeline identities, and grant only the Power Platform API permissions and RBAC role operations require.

Provider permissions are separate. On Azure DevOps, authorize only pipelines needing each service connection and variable group, and use approvals and exclusive locks. On GitHub, scope secrets to environments and map only needed secrets through `secrets-json`; shared actions never enumerate all repository secrets. Anyone able to edit workflows, hooks, or `alm-config.psd1` on a deployment branch influences code run with deployment credentials, so apply branch protection, reviewers, and narrow write access. See [Pipeline access](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/#pipeline-access), [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations), and [Security, governance, and operations](security-governance.md).

## Rotation, revocation, and lifecycle

Workload identity federation needs no secret rotation, but repository or environment renames and subject changes can break a federated credential. Document each environment's issuer, subject, and audience, prefer one credential per environment, and remove unused ones to revoke access.

For client secrets, record expiry and ownership. Rotate by creating a new password credential, updating the matching environment secret or service connection, running a verification job, then removing the old credential after an overlap. If a secret leaks, create a replacement, revoke the exposed credential immediately, and review audit logs.

Also review certificate renewal for plug-in managed identities, Azure RBAC and Power Platform API assignments, and connection ownership when roles change. Transferring flow ownership may require sharing connections with a new service account and updating the target variable. Keep break-glass access separate.

## What still needs manual or per-environment preparation

| Task | Why it stays outside deployment | Practical approach |
| --- | --- | --- |
| Creating Power Platform connections | Connector sign-in and OAuth consent are often interactive; credentials are sensitive | Create per environment, share with process owner, record connection IDs |
| Sharing connections | Authorization tied to ownership and runtime needs | Include in provisioning; recheck on owner change |
| App users, roles, process-owner licensing | Need Dataverse or admin-center decisions, licenses, group membership | Provision once per environment, review and verify periodically |
| Admin consent and Power Platform API roles | Need elevated Entra or Power Platform permissions | Grant through controlled admin process; keep pipeline minimal |
| Security principals, roles, teams, profiles | Must exist before assignment rules run; names must match targets | Create via provisioning, solutions, data, or hooks; prefer Entra group teams |
| Key Vault access, backups, change windows | Azure administration, retention, cost, human accountability | Provision separately, confirm backups, configure provider approvals |

Guided setup can create or reuse the app registration and service connection, create the application user where permitted, store values, and configure hooks and settings. It does not create environments, connections, security principals, or app packages, and pipelines neither create users nor grant sharing.

## How common approaches handle settings and identities

| Approach | Settings and identity model | Strengths | Limitations and fit boundaries |
| --- | --- | --- | --- |
| Manual export and import | Import prompts for connections and variables; importer is often process owner | No setup; wizard guides entry | Hand re-entry, weak audit, wrong selections; fits prototypes, recovery, not production control |
| Built-in Dataverse Git integration | Source control covers unmanaged source; target settings and identity out of scope | Native maker source control | Not a deployment settings mechanism; needs a release path; fits source-control standardization |
| Power Platform Pipelines | Connections and variables validated upfront; admins can preconfigure connections; runs as maker or delegated service principal or stage owner | Low overhead, validation, approvals and sharing via delegated deployments | Managed targets, limited settings beyond connection references and variables, no custom `DeploymentSettings.json` in maker experience for stage-owner delegation, no data or hooks; fits maker-led single-solution apps |
| Custom Azure DevOps or GitHub pipelines | Settings JSON, PAC CLI, placeholders, or API scripts; identity via service connection, OIDC, secret, or certificate; hooks handle extra settings | Any scriptable settings mechanism; full control of secrets, rotation, approvals, evidence | You own discovery, secrets, ownership, sharing validation, and audit; fits bespoke CI needs |
| ALM4Dataverse | Provider variables and secrets hold connection IDs, variable values, service account UPN, and settings placeholders; deployment assigns owners, security, pre/post settings; WIF or secret per environment | Discovery, warnings, WIF, ownership, settings maps, security assignments, identity separation | Needs provider and Entra administration; connections and users are your responsibility; values live in provider stores; fits Git-based multi-solution delivery |

Power Platform Pipelines is strongest where manual import is weakest: connections and variables are validated upfront, admins can preconfigure connections, and delegated deployments let a service principal deploy with approval and sharing. Microsoft's docs note that a custom `DeploymentSettings.json` is not supported in the maker experience for stage-owner delegated deployments, and connection references without a value cannot be updated; deployed objects belong to the deploying identity.

Custom pipelines leave the model to you: render settings files at deploy rather than committing secrets, make post-import patches idempotent, and verify sharing. Manual import helps development, but production consistency depends on memory. Choose the lightest approach for your surface: in-product pipelines for one maker-led solution on managed environments; a provider pipeline or ALM4Dataverse for multi-solution releases with data and hooks.

## How ALM4Dataverse approaches this

ALM4Dataverse keeps target-specific values out of `alm-config.psd1` and generated pipeline files. Guided setup discovers connection references and environment-variable definitions in selected solutions and accepts values per environment: development, optional BUILD validation, and each target. Missing required values warn; non-sensitive values go to provider variables and sensitive values to provider secrets.

On GitHub, values live in environment variables and secrets; shared actions map variables to runtime names and pass only selected secrets through each stage's `secrets-json` input, with prefixed repository variables as fallback. On Azure DevOps, values live in the `Environment-<name>` variable group, with sensitive names in each stage's `secretVariables`. The ALM4Dataverse extension supports WIF and client secret; Build Tools task mode supports client secret only.

Connection references use `DataverseConnRef_<schema_name>` or JSON in `DATAVERSE_CONNECTION_REFS` (legacy alias `DATAVERSE_CONN_REFS`). Individual values apply first, JSON values override matching names, and newer JSON wins when both are non-empty; configure each reference once. Environment variables use `DataverseEnvVar_<schema_name>`, with sensitive values stored as secrets and mapped explicitly. Mapping order and aliases are documented in [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/#mapping-order-and-aliases), and the resolver skips null or empty values rather than using them to clear existing Dataverse values.

The process owner is `DataverseServiceAccountUpn` on Azure DevOps or `DATAVERSESERVICEACCOUNTUPN` in GitHub; a solution can override it with `serviceAccountUpnConfigKey`. Deployment assigns and activates processes for that user. Organization settings, OrgDbOrgSettings, and Power Platform settings apply before deployment and after `postDeploy`, letting settings such as unmanaged-customization lockdown relax during import and restore afterward. Placeholders such as `$(ENV_VAR)` and DotLiquid filters resolve from provider variables; missing variables fail deployment. Security assignments run after hooks and data without creating principals.

For property rules and setup steps, see [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/), and [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/).

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Connection reference record ID used instead of connection ID | Reference points nowhere and flows fail | Use connection ID from target connections; test flows after deployment |
| Connection not shared with process owner | Import validation or runtime execution fails | Share with service account and deployment identity; recheck on ownership change |
| Application user confused with process owner | Flows owned by service principal or disabled account | Supply a licensed user UPN per target and verify ownership and activation |
| Populated settings files committed with secrets | Plaintext credentials enter Git history | Commit keys only; render target files at deploy time |
| Setup permissions mistaken for runtime access, or over-scoped identity | Pipeline lacks roles, consent, or sharing, or a leak grants broad access | Verify as pipeline identity per environment; separate identities and least-privilege roles |
| Subject mismatch, expired or exposed secret | Login fails after rename, expires silently, or leaks in logs | Document subjects, track expiry, prefer WIF, never echo secrets, make hooks idempotent |

## References and custom-pipeline building blocks

### Deployment settings files, connections, and environment variables

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behavior.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `create-settings`, `import --settings-file`, `import --stage-and-upgrade`, and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — import task inputs including `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — interactive connection and environment-variable prompts during import.
- [Read and update environment settings](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/organization-table) — organization table columns and supported setting updates.
- [Environment database settings](https://learn.microsoft.com/en-us/power-platform/admin/environment-database-settings) — organization database settings and OrgDbOrgSettings context.
- [Environment Management Settings API](https://learn.microsoft.com/en-us/rest/api/power-platform/environmentmanagement/environment-management-settings) — Power Platform API settings for custom automation.

### Identities, federation, and application users

- [Quickstart: Register an application with Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app) — app registration, client and tenant IDs, and credential basics.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — short-lived token exchange and federated credential configuration.
- [Microsoft identity platform and the OAuth 2.0 client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow) — client secret and certificate assertion flows.
- [Certificate credentials for application authentication](https://learn.microsoft.com/en-us/entra/identity-platform/certificate-credentials) — certificate client assertions, registration, and rotation.
- [Managed identity overview for Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) — managed identities for plug-ins and app code, including federated credentials.
- [Manage application users in the Power Platform admin center](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — application users, security roles, and service principals in environments.
- [Create users in the Power Platform admin center](https://learn.microsoft.com/en-us/power-platform/admin/create-users) — user enablement criteria, licensing, security-group membership, and roles.
- [Power Platform API authentication](https://learn.microsoft.com/en-us/power-platform/admin/programmability-authentication-v2) — registering a service principal with Power Platform and acquiring API tokens.
- [Assign roles to service principals](https://learn.microsoft.com/en-us/power-platform/admin/programmability-tutorial-rbac-role-assignment) — tenant-scoped Power Platform RBAC roles for environment and app APIs.

### Provider secrets, variables, and environment protection

- [Configuring OpenID Connect in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — GitHub Actions OIDC setup, `id-token: write`, and Azure login.
- [OpenID Connect reference](https://docs.github.com/en/actions/reference/security/oidc) — OIDC token claims, subject formats, and security considerations.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) — repository, environment, and organization secret scoping.
- [Variables in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables) — repository, environment, and organization variables.
- [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — protection rules, required reviewers, secrets, and variables.
- [Create and use a service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — Azure DevOps service connection types, authorization, and pipeline permissions.
- [Use Azure DevOps variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) — secret variables, permissions, approvals, and exclusive lock checks.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — approval checks and pipeline control options for deployment stages.
- [Azure DevOps predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables) — build, release, and system variables for custom expressions.
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — permissions, environments, jobs, inputs, and secret context behavior.

### Power Platform Pipelines identities and configuration

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — connection and variable validation, preconfigured connections, object ownership, and deployment limitations.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployments, service principal roles, approval flows, and settings limitations.
- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — preflight validation and connection or environment-variable prompts.
- [Set up pipelines](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) and [platform host pipelines](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — host, stage, and pipeline prerequisites.
- [Extend pipelines](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) and [custom host pipelines](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — extensibility and alternative host configuration.

### ALM4Dataverse settings and identity documentation

- [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) — application identity and service account responsibilities, WIF versus client secret, and reuse warnings.
- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) — guided discovery and editing of connection references and environment variables per target.
- [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/) — runtime names, WIF setup, secret mapping, precedence, and credential flow.
- [Azure DevOps environment variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) — per-target values, connection reference maps, secrets, and checks.
- [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — Power Platform service connection setup, WIF and client secret modes, and best practices.
- [Organization and Power Platform settings setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/) and [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#organization-and-power-platform-settings) — placeholders, filters, scriptblocks, and pre- and post-deployment maps.
- [Security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) — role, column security profile, and team membership application after deployment.
- [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/) — per-environment application IDs and federated credentials for signed plug-ins.
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — deployment sequence, pre-deployment checklist, environment analysis, and recovery.
- [Rotate credentials and review access](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — operational credential review guidance.
- [Troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/#authentication-and-target-settings) — diagnosing authentication and target setting failures.

## Related reading

- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/)
- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/)
- [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/)
- [Azure DevOps environment variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/)
- [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/)
- [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/)
- [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/)
- [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Glossary](https://alm4dataverse.github.io/stable/concepts/glossary/)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
