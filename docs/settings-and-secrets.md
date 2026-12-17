---
description: "How Dataverse deployment settings, connections, environment variables and secrets resolve into per-environment configuration, and how to validate it."
---

# Environment-specific settings, connections, and secrets

Your release artefact should be the same everywhere. Your application can't be. Flows need environment-specific connections and endpoints, variable values differ between development and production, and some of those values are secrets that must never travel inside the artefact. That's the gap deployment settings fill.

This page explains the layers that make up target configuration, where environment-specific values come from, how Microsoft's deployment settings files work, and how precedence and validation should behave before an import changes anything. For the wider picture, comparison and pitfalls, see [Dataverse deployment settings, connections, and identities](deployment-settings.md). For the identities that authenticate the deployment and own the flows afterwards, see [Deployment identities, authentication, and credential lifecycle](deployment-identities.md).

## Three layers of target configuration

Target configuration isn't one shared settings file. It's three inputs that combine at deployment time.

![Three configuration sources resolving into one effective target configuration](assets/diagrams/configuration-layers.svg)

*Figure 1. Three inputs combine at deployment: the source-controlled baseline, the target environment overlay, and the runtime identity and secrets, resolved into an effective configuration that is never committed as one shared value set.*

The **source-controlled baseline** holds solution definitions, variable defaults, deployment settings keys, asset definitions, organisation-setting maps and security rules. It's reviewed, versioned and packed into the artefact; it describes what the application expects, not which environment it lives in.

The **environment overlay** supplies connection IDs, variable values, process-owner identity and environment settings for one target, in CI environment-scoped configuration such as GitHub environment variables or an Azure DevOps variable group, not Git.

The **runtime identity and secrets** layer adds the Dataverse application user and roles plus the pipeline credential; secrets stay in the secret store and reach only jobs that need them.

Resolving these layers in order, validating them, and applying them at the right deployment step produces the effective target configuration, never committed as one shared value set.

## Environment-specific values and where they come from

| Value or setting | Defined in source | Supplied or created in target | Secret | Notes |
| --- | --- | --- | --- | --- |
| Solution components | Solution source and packages | Imported by deployment | No | Portable release content |
| Environment variable definitions and defaults | Solution definition | Managed definition; value is target customisation | Depends | Defaults safe, never production values |
| Environment variable values | Key or placeholder | Provider variable or secret | If sensitive | May use Key Vault |
| Connection references | Solution | Target connection ID | No | Connection must exist and be usable by owner |
| Connections and sharing | Not in source | Created and shared by admin or maker | Credential stays with connector | Deployment does not create or share |
| Process owner (service account) | Owner key or setting | Licensed Dataverse user UPN | No | Owns and activates flows; not deployment identity |
| Organisation and Power Platform settings | Pre- and post-deployment maps | Dataverse or Power Platform APIs | Via placeholders | Post-deployment maps restore tightened settings |
| Security assignments and Dynamics 365 apps | Rules and minimum versions | Principals and roles must exist; apps installed or upgraded | No | No principal creation; app install cannot be rolled back |

A **connection reference** is a solution component pointing to a connection; deployment supplies the target **connection ID**, not the Dataverse `connectionreference` record ID. The **process owner** is a licensed Dataverse user owning and activating flows, not the Entra application identity performing the import. For the complete sequence to create, share and map target connections before deployment, see [connections and connection references](connections-and-connection-references.md).

Import validates that referenced connections are usable by the connection reference owner, so target connections must belong to or be shared with the identity owning deployed processes. Supplying a connection ID neither creates nor shares a connection; plan connections, sharing, users, teams, roles and Key Vault access as provisioning.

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

> [!WARNING]
> **Deployment settings files are plaintext.** Keep the keys-and-defaults template in Git,
> render target values and secrets at deployment time, and validate every key before import.

The format is explicit, per-solution, usable with PAC CLI and Build Tools, validated during import and easy to diff. Because it's plaintext, render secret values at deploy time from CI secrets. One file describes one solution, while applications often contain several. It covers only connection references and environment variables: process ownership, connection sharing, organisation and Power Platform settings, security assignments, app prerequisites and infrastructure are outside scope, and a committed file drifts as the solution changes. A common pattern keeps a keys-and-defaults template in Git, renders the target file at deployment, and validates every key before import.

## Precedence and validation at deployment

Resolution should be predictable: the artefact supplies structure and defaults, the target overlay supplies values, and secrets supply sensitive values at runtime. An explicit target value overrides a solution default; existing values change only when deployment supplies one, and omitting a key needn't clear it. Missing placeholder variables fail unless a filter supplies a default. Ownership and security assignments are explicit steps, not inferred from packages.

![Configuration inputs from the artefact, target overlay and runtime identity resolved into an effective target configuration, validated, then applied before dependency-ordered solution import](assets/diagrams/deployment-configuration-flow.svg)

*Figure 2. Configuration resolution checks the baseline, target overlay, and identity before the deployment applies settings or imports solutions.*

Validate early; a half-failed deployment has already changed something. Discovery confirms every connection reference and variable has a target value; identity checks confirm the application user, roles, process owner, connections, sharing and Power Platform API permissions are usable. Import validates references against target connections; later steps verify principals and settings keys and types.

> [!TIP]
> **Validate before importing.** Resolve the effective configuration first and confirm every
> connection reference, environment variable, process owner, role and prerequisite is usable
> before a partial deployment can change the target.

Validation isn't atomic: import, app installation, settings, hooks and security assignments can partially complete before failure, so make hooks idempotent and record what ran. Deployment success isn't functional acceptance. The preview Environment Analysis report compares supplied values privately.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse keeps target-specific values out of `alm-config.psd1` and generated pipeline files. Guided setup discovers connection references and environment-variable definitions in selected solutions and accepts values per environment: development, optional BUILD validation, and each target. Missing required values warn; non-sensitive values go to provider variables and sensitive values to provider secrets.

    On GitHub, values live in environment variables and secrets; shared actions map variables to runtime names and pass only selected secrets through each stage's `secrets-json` input, with prefixed repository variables as fallback. On Azure DevOps, values live in the `Environment-<name>` variable group, with sensitive names in each stage's `secretVariables`. The ALM4Dataverse extension supports WIF and client secret; Build Tools task mode supports client secret only.

    Connection references use `DataverseConnRef_<schema_name>` or JSON in `DATAVERSE_CONNECTION_REFS` (legacy alias `DATAVERSE_CONN_REFS`). Individual values apply first, JSON values override matching names, and newer JSON wins when both are non-empty; configure each reference once. Environment variables use `DataverseEnvVar_<schema_name>`, with sensitive values stored as secrets and mapped explicitly. Mapping order and aliases are documented in [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/#mapping-order-and-aliases), and the resolver skips null or empty values rather than using them to clear existing Dataverse values.

    The process owner is `DataverseServiceAccountUpn` on Azure DevOps or `DATAVERSESERVICEACCOUNTUPN` in GitHub; a solution can override it with `serviceAccountUpnConfigKey`. Deployment assigns and activates processes for that user. Organisation settings, OrgDbOrgSettings, and Power Platform settings apply before deployment and after `postDeploy`, letting settings such as unmanaged-customisation lockdown relax during import and restore afterwards. Placeholders such as `$(ENV_VAR)` and DotLiquid filters resolve from provider variables; missing variables fail deployment. Security assignments run after hooks and data without creating principals.

=== "Custom Azure DevOps pipeline"

    Use Azure DevOps **variable groups** for non-sensitive target values and **Azure Key Vault-linked variable groups** or secret variables for credentials. Scope each variable group to its environment, authorise only the deployment pipeline, and render a per-target deployment settings file in the job from those variables and secrets. Keep the template and key names in source control; never commit populated values or logs containing them.

    ```yaml
    - task: AzureKeyVault@2
      inputs:
        azureSubscription: contoso-keyvault-connection
        KeyVaultName: contoso-alm-kv
        SecretsFilter: 'PP-CLIENT-SECRET'
    - task: PowerPlatformImportSolution@2
      inputs:
        authenticationType: PowerPlatformSPN
        PowerPlatformSPN: contoso-prod
        SolutionInputFile: $(Pipeline.Workspace)/release/ContosoCore_managed.zip
        UseDeploymentSettingsFile: true
        DeploymentSettingsFile: $(Pipeline.Workspace)/release/settings.json
        PublishChanges: true
    ```

    Mask secrets, avoid passing them in command-line arguments where possible, and rotate them deliberately. Connection creation, consent and sharing remain target prerequisites.

=== "Custom GitHub Actions workflow"

    Use GitHub **environment variables** for non-sensitive values and **environment secrets** for credentials, scoped so only deployment jobs can read them. Render deployment settings in the job from a committed template; don't upload the rendered file as an artefact or print it. Microsoft's Power Platform Actions accept `app-id`, `client-secret` and `tenant-id`; for secretless federation use `pac` CLI with GitHub OIDC and a federated Entra credential.

    ```yaml
    - name: Write deployment settings
      shell: pwsh
      env:
        CONNECTION_ID: ${{ vars.CONTOSO_PROJECTS_CONNECTION_ID }}
        SITE_URL: ${{ vars.CONTOSO_PROJECTS_SITE_URL }}
      run: |
        $settings = Get-Content settings.template.json -Raw | ConvertFrom-Json
        $settings.ConnectionReferences[0].ConnectionId = $env:CONNECTION_ID
        ($settings.EnvironmentVariables | Where-Object SchemaName -eq 'contoso_ProjectsSiteUrl').Value = $env:SITE_URL
        $settings | ConvertTo-Json -Depth 6 | Set-Content release/settings.json -Encoding utf8
    ```

    Only jobs that need `id-token: write` should request it, and secrets should be scoped to protected branches and the specific environment.

## References and implementation resources

### Deployment settings files, connections, and environment variables

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `create-settings`, `import --settings-file`, `import --stage-and-upgrade`, and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — import task inputs including `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.

### ALM4Dataverse settings documentation

- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) — guided discovery and editing of connection references and environment variables per target.
- [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/) — runtime names, WIF setup, secret mapping, precedence, and credential flow.
- [Azure DevOps environment variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) — per-target values, connection reference maps, secrets, and checks.
- [Organization and Power Platform settings setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/) and [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#organization-and-power-platform-settings) — placeholders, filters, scriptblocks, and pre- and post-deployment maps.

## Related reading

- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Custom connectors and API integrations](artifacts/custom-connectors.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/)
- [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/)
