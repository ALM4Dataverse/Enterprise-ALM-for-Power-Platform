---
description: "Compare how Power Platform approaches resolve environment-specific settings, connections, owners and deployment identities, with pitfalls and references."
---

# Dataverse deployment settings, connections, and identities

A release artefact travels unchanged from development to test and production, but the application inside it can't be entirely environment-neutral. Flows need environment-specific connections and endpoints, deployed cloud flows need a licensed owner that remains after the job finishes, and secrets must never travel inside the artefact.

**Deployment settings** bridge one immutable artefact and many targets: connection IDs, environment-variable values, process ownership, organisation and Power Platform settings, and the deployment identity. Get this wrong and you get the classic "it worked in test" failures: flows pointing at a development SharePoint site, sitting owned by a disabled maker, or failing because a secret expired. This page is the hub. It compares how common approaches handle settings and identities, adds an ALM4Dataverse footnote, and lists pitfalls and controls. Two companion pages take the technical detail:

- [Environment-specific settings, connections, and secrets](settings-and-secrets.md) covers the three layers of target configuration, where environment-specific values come from, deployment settings files, and precedence and validation at deployment.
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md) covers identities for deployment, ownership and runtime, authentication methods for pipeline identities, least privilege and per-environment isolation, rotation and revocation, and what still needs manual or per-environment preparation.

## How common approaches handle settings and identities

| Approach | Settings and identity model | Strengths | Limitations and fit boundaries |
| --- | --- | --- | --- |
| Manual export and import | Import prompts for connections and variables; importer is often process owner | No setup; wizard guides entry | Hand re-entry, weak audit, wrong selections; fits prototypes, recovery, not production control |
| Built-in Dataverse Git integration | Source control covers unmanaged source; target settings and identity out of scope | Native maker source control | Not a deployment settings mechanism; needs a release path; fits source-control standardisation |
| Power Platform Pipelines | Connections and variables validated upfront; admins can preconfigure connections; runs as maker or delegated service principal or stage owner | Low overhead, validation, approvals and sharing via delegated deployments | Managed targets, limited settings beyond connection references and variables, no custom `DeploymentSettings.json` in maker experience for stage-owner delegation, no data or hooks; fits maker-led single-solution apps |
| Custom Azure DevOps or GitHub pipelines | Settings JSON, PAC CLI, placeholders, or API scripts; identity via service connection, OIDC, secret, or certificate; hooks handle extra settings | Any scriptable settings mechanism; full control of secrets, rotation, approvals, evidence | You own discovery, secrets, ownership, sharing validation and audit; fits bespoke CI needs |
| ALM4Dataverse | Provider variables and secrets hold connection IDs, variable values, service account UPN and settings placeholders; deployment assigns owners, security, pre/post settings; WIF or secret per environment | Discovery, warnings, WIF, ownership, settings maps, security assignments, identity separation | Needs provider and Entra administration; connections and users are your responsibility; values live in provider stores; fits Git-based multi-solution delivery |

Power Platform Pipelines is strongest where manual import is weakest: connections and variables are validated upfront, admins can preconfigure connections, and delegated deployments let a service principal deploy with approval and sharing. Microsoft's docs note that a custom `DeploymentSettings.json` isn't supported in the maker experience for stage-owner delegated deployments, and connection references without a value can't be updated; deployed objects belong to the deploying identity.

Custom pipelines leave the model to you: render settings files at deploy rather than committing secrets, make post-import patches idempotent, and verify sharing. Manual import helps development, but production consistency depends on memory. Choose the lightest approach for your surface: in-product pipelines for one maker-led solution on managed environments; a provider pipeline or ALM4Dataverse for multi-solution releases with data and hooks. The detail behind these differences is in [Environment-specific settings, connections, and secrets](settings-and-secrets.md) and [Deployment identities, authentication, and credential lifecycle](deployment-identities.md).

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse keeps target-specific values out of `alm-config.psd1` and generated pipeline files. Guided setup discovers connection references and environment-variable definitions in selected solutions and accepts values per environment: development, optional BUILD validation, and each target. Missing required values warn; non-sensitive values go to provider variables and sensitive values to provider secrets. On GitHub, values live in environment variables and secrets, and shared actions pass only selected secrets through each stage's `secrets-json` input. On Azure DevOps, values live in the `Environment-<name>` variable group, with sensitive names in each stage's `secretVariables`. The ALM4Dataverse extension supports WIF and client secret; Build Tools task mode supports client secret only.

Deployment assigns and activates processes for the configured process owner, applies organisation settings, OrgDbOrgSettings and Power Platform settings before deployment and after `postDeploy` so settings such as unmanaged-customisation lockdown can relax during import and restore afterwards, resolves placeholders from provider variables with missing variables failing deployment, and runs security assignments after hooks and data without creating principals. [Environment-specific settings, connections, and secrets](settings-and-secrets.md) documents the provider keys, mapping order, aliases and placeholder rules; [Deployment identities, authentication, and credential lifecycle](deployment-identities.md) covers the identities, permissions and credential lifecycle.

For property rules and setup steps, see [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/), and [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/).

</aside>

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Connection reference record ID used instead of connection ID | Reference points nowhere and flows fail | Use connection ID from target connections; test flows after deployment |
| Connection not shared with process owner | Import validation or runtime execution fails | Share with service account and deployment identity; recheck on ownership change |
| Application user confused with process owner | Flows owned by service principal or disabled account | Supply a licensed user UPN per target and verify ownership and activation |
| Populated settings files committed with secrets | Plaintext credentials enter Git history | Commit keys only; render target files at deploy time |
| Setup permissions mistaken for runtime access, or over-scoped identity | Pipeline lacks roles, consent or sharing, or a leak grants broad access | Verify as pipeline identity per environment; separate identities and least-privilege roles |
| Subject mismatch, expired or exposed secret | Login fails after rename, expires silently, or leaks in logs | Document subjects, track expiry, prefer WIF, never echo secrets, make hooks idempotent |

## References and custom-pipeline building blocks

### Deployment settings files, connections, and environment variables

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `create-settings`, `import --settings-file`, `import --stage-and-upgrade`, and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — import task inputs including `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.
- [Import, update, and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — interactive connection and environment-variable prompts during import.
- [Read and update environment settings](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/organization-table) — organization table columns and supported setting updates.
- [Environment database settings](https://learn.microsoft.com/en-us/power-platform/admin/environment-database-settings) — organisation database settings and OrgDbOrgSettings context.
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
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) — repository, environment, and organisation secret scoping.
- [Variables in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables) — repository, environment, and organisation variables.
- [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — protection rules, required reviewers, secrets, and variables.
- [Create and use a service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — Azure DevOps service connection types, authorisation, and pipeline permissions.
- [Use Azure DevOps variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) — secret variables, permissions, approvals, and exclusive lock checks.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) — approval checks and pipeline control options for deployment stages.
- [Azure DevOps predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables) — build, release, and system variables for custom expressions.
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — permissions, environments, jobs, inputs, and secret context behaviour.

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

- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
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
- [Glossary](glossary.md)
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/)
