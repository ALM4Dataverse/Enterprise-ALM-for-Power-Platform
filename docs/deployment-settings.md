---
description: "How Power Platform deployment settings resolve environment-specific connection IDs, variable values, process owners and identities, with pitfalls and controls."
---

# Dataverse deployment settings, connections, and identities

A release artefact travels unchanged from development to test and production, but the application inside it can't be entirely environment-neutral. Flows need environment-specific connections and endpoints, deployed cloud flows need a licensed owner that remains after the job finishes, and secrets must never travel inside the artefact.

**Deployment settings** bridge one immutable artefact and many targets: connection IDs, environment-variable values, process ownership, organisation and Power Platform settings, and the deployment identity. Get this wrong and you get the classic "it worked in test" failures: flows pointing at a development SharePoint site, sitting owned by a disabled or departed user account, or failing because a secret expired. This page is the hub. It opens implementation tabs for settings and identities across the three enterprise routes, then lists pitfalls and controls. Two companion pages take the technical detail:

- [Environment-specific settings, connections, and secrets](settings-and-secrets.md) covers the three layers of target configuration, where environment-specific values come from, deployment settings files, and precedence and validation at deployment.
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md) covers identities for deployment, ownership and runtime, authentication methods for pipeline identities, least privilege and per-environment isolation, rotation and revocation, and what still needs manual or per-environment preparation.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    Guided setup discovers connection references and environment-variable definitions in selected solutions and accepts values per environment: development, optional BUILD validation and each target; missing required values warn. Target-specific values stay out of `alm-config.psd1` and generated pipeline files.

    Deployment assigns and activates processes for the configured process owner, and applies organisation settings, OrgDbOrgSettings and Power Platform settings before deployment and after `postDeploy`, so settings such as unmanaged-customisation lockdown can relax during import and restore afterwards. It resolves placeholders from provider variables, failing deployment when variables are missing, and runs security assignments after hooks and data without creating principals. [Environment-specific settings, connections, and secrets](settings-and-secrets.md) documents provider keys, mapping order, aliases and placeholders; [Deployment identities, authentication, and credential lifecycle](deployment-identities.md) covers identities, permissions and credential lifecycle.

    For property rules and setup steps, see [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) and [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Commit a deployment settings template generated from the exact solution zip with `pac solution create-settings --solution-zip <zip> --settings-file settings.template.json`. In the deployment job, render target settings from the environment's variable group and Key Vault secrets into `settings.json`, then import with the deployment settings file rather than letting the task prompt interactively.

    ```yaml
    - task: PowerPlatformImportSolution@2
      inputs:
        authenticationType: PowerPlatformSPN
        PowerPlatformSPN: contoso-test
        SolutionInputFile: $(Pipeline.Workspace)/release/ContosoCore_managed.zip
        UseDeploymentSettingsFile: true
        DeploymentSettingsFile: $(Pipeline.Workspace)/release/settings.json
    ```

    Run `PowerPlatformPublishCustomizations@2` after import to publish customisations, and use `PowerPlatformApplySolutionUpgrade@2` when upgrading a solution imported as a holding solution. Fail early if a connection reference or environment variable has no target value; capture connection IDs from **Data > Connections** in the target environment, not from the connection-reference record. Validate that connections are created, consented and shared before deployment.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Render a deployment settings file per target in the deployment job from a committed template plus GitHub environment variables and secrets. Import it with `use-deployment-settings-file: true` and `deployment-settings-file: release/settings.json` in `import-solution@v1`; keep the rendered file out of Git and out of uploaded workflow artefacts.

    The settings file must cover every `ConnectionReferences` entry (logical name, connector ID and target connection ID) and every non-default `EnvironmentVariables` entry. Create and share target connections before the job; deployment can't consent or grant access. Add a validation step that fails if a referenced variable or secret is empty, and use the same template in a pre-deployment check and in deployment to avoid drift.

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Connection reference record ID used instead of connection ID | Reference points nowhere and flows fail | Use connection ID from target connections; test flows after deployment |
| Connection not shared with process owner | Import validation or runtime execution fails | Share with service account and deployment identity; recheck on ownership change |
| Application user confused with process owner | Flows owned by service principal or disabled account | Supply a licensed user UPN per target and verify ownership and activation |
| Populated settings files committed with secrets | Plaintext credentials enter Git history | Commit keys only; render target files at deploy time |
| Setup permissions mistaken for runtime access, or over-scoped identity | Pipeline lacks roles, consent or sharing, or a leak grants broad access | Verify as pipeline identity per environment; separate identities and least-privilege roles |
| Subject mismatch, expired or exposed secret | Login fails after rename, expires silently, or leaks in logs | Document subjects, track expiry, prefer WIF, never echo secrets, make hooks idempotent |

## References and implementation resources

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

### Power Platform Pipelines context

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — connection and variable validation, preconfigured connections, object ownership, and deployment limitations.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployments, service principal roles, approval flows, and settings limitations.
- [Run pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — preflight validation and connection or environment-variable prompts.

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
