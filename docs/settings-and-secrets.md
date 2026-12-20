---
description: "How Power Platform environment-specific settings, values and secrets resolve per target, with ALM4Dataverse validation and custom pipeline capability notes."
---

# Environment-specific settings, values and secrets

Your release artefact should be the same everywhere. Your application can't be. Flows need environment-specific connections and endpoints, variable values differ between development and production, and some of those values are secrets that must never travel inside the artefact. Deployment settings bridge one immutable artefact and many targets.

This chapter explains the layers of target configuration, where environment-specific values come from, how deployment settings files work, how precedence and validation behave before an import changes anything, and how secrets and manual prerequisites are handled. For deployment identities, see [Deployment identities and credential lifecycle](deployment-identities.md). For creating and mapping target connections, see [Connections and connection references](connections-and-connection-references.md).

## Why target configuration needs a separate contract

Environment-specific configuration fails in predictable ways: a package or settings file embeds a development URL, connection ID or secret that reaches production; a connection reference binds to the wrong connection or lacks consent; a new environment variable is missing from target values so import fails midway; or plaintext settings, logs or artefacts retain credentials.

Connection references and environment variable definitions travel in a solution, but their target bindings and values generally can't. The solution moves, the values don't. Creating connections and granting consent remain environment administration. Keeping definitions in source and supplying values at deployment time makes a build reproducible without leaking development values into production.

## Three layers of target configuration

Target configuration isn't one shared settings file. It's three inputs that combine at deployment time.

![Three configuration sources resolving into one effective target configuration](assets/diagrams/configuration-layers.svg)

*Figure 1. Three inputs combine at deployment: the source-controlled baseline, the target environment overlay, and the runtime identity and secrets, resolved into an effective configuration that is never committed as one shared value set.*

The **source-controlled baseline** holds solution definitions, variable defaults, settings keys, asset definitions, organisation-setting maps and security rules. It describes what the application expects, not which environment it lives in.

The **environment overlay** supplies connection IDs, variable values, process-owner identity and environment settings for one target, in CI environment-scoped configuration such as GitHub environment variables or an Azure DevOps variable group, not Git.

The **runtime identity and secrets** layer adds the Dataverse application user and roles plus the pipeline credential; secrets stay in the secret store and reach only jobs that need them.

Resolving these layers in order, validating them and applying them at the right deployment step produces the effective target configuration.

## Environment-specific values and where they come from

| Value or setting | Defined in source | Supplied or created in target | Secret | Notes |
| --- | --- | --- | --- | --- |
| Solution components | Solution source and packages | Imported by deployment | No | Portable release content |
| Environment variable definitions and defaults | Solution definition | Managed definition; value is target customisation | Depends | Defaults safe, never production values |
| Environment variable values | Key or placeholder | Provider variable or secret | If sensitive | May use Key Vault |
| Connection references | Solution | Target connection ID | No | Connection must exist and be usable by owner |
| Connections and sharing | Not in source | Created and shared by an administrator or designated owner | Credential stays with connector | Deployment does not create or share |
| Process owner (service account) | Owner key or setting | Licensed Dataverse user UPN | No | Owns and activates flows; not deployment identity |
| Organisation and Power Platform settings | Pre- and post-deployment maps | Dataverse or Power Platform APIs | Via placeholders | Post-deployment maps restore tightened settings |
| Security assignments and Dynamics 365 apps | Rules and minimum versions | Principals and roles must exist; apps installed or upgraded | No | No principal creation; app install cannot be rolled back |

A **connection reference** is a solution component pointing to a connection; deployment supplies the target **connection ID**, not the Dataverse `connectionreference` record ID. The **process owner** is a licensed Dataverse user owning and activating flows, not the import identity. For creating, sharing and mapping target connections, see [Connections and connection references](connections-and-connection-references.md).

Import validates that referenced connections are usable by the connection reference owner, so target connections must belong to or be shared with the identity owning deployed processes. Supplying a connection ID neither creates nor shares a connection; plan connections, sharing, users, teams, roles and Key Vault access as provisioning.

**Give every value class one home.** Before choosing a mechanism, decide where each class of value lives, because the home determines who can change it, how that change is reviewed and audited, how it rotates, and what happens when two copies disagree. Provider configuration is pipeline-managed and secret-capable, but invisible in a Git review. A repository file is reviewable and portable, but it lives in Git history forever and must never hold a secret. A central secret store rotates properly and controls access, at the cost of another dependency every deployment must reach. Any of those can be the right single source of truth for a given class; two homes for the same value in the same environment guarantee drift, because nothing reconciles them at deployment time. The implementation sections below show how ALM4Dataverse encodes whichever choice you make — the choice itself is the design decision.

## Deployment settings files

Microsoft's deployment settings format is a JSON file that pre-populates connection references and environment-variable values for automated import. Generate a template with `pac solution create-settings --solution-zip <path> --settings-file <file>`, fill in target values, and pass it to `pac solution import --settings-file <file>`, the Build Tools import task with `UseDeploymentSettingsFile` and `DeploymentSettingsFile`, or Microsoft's `import-solution@v1` action with `use-deployment-settings-file: true` and `deployment-settings-file`.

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

The example uses reserved placeholders; real values are the connection reference schema name, a target connection ID from **Data > Connections**, and the matching connector ID. Generated files usually start empty.

> [!WARNING]
> **Deployment settings files are plaintext.** Keep the keys-and-defaults template in Git,
> render target values and secrets at deployment time, and validate every key before import.

The format is explicit, per-solution, validated during import and easy to diff. It covers only connection references and environment variables: process ownership, connection sharing, organisation and Power Platform settings, security assignments, app prerequisites and infrastructure are outside scope. A common pattern keeps a keys-and-defaults template in Git, renders the target file at deployment, and validates every key before import. The populated file must never be committed, uploaded as a workflow artefact, or printed to logs.

## Precedence and validation at deployment

Resolution should be predictable: the artefact supplies structure and defaults, the target overlay supplies values, and secrets supply sensitive values at runtime. An explicit target value overrides a solution default; existing values change only when deployment supplies one, and omitting a key needn't clear it. Missing placeholder variables fail unless a filter supplies a default. Ownership and security assignments are explicit steps, not inferred from packages.

![Configuration inputs from the artefact, target overlay and runtime identity resolved into an effective target configuration, validated, then applied before dependency-ordered solution import](assets/diagrams/deployment-configuration-flow.svg)

*Figure 2. Configuration resolution checks the baseline, target overlay, and identity before the deployment applies settings or imports solutions.*

Validate early; a half-failed deployment has already changed something. Discovery confirms every connection reference and variable has a target value; identity checks confirm the application user, roles, process owner, connections, sharing and Power Platform API permissions are usable. Import validates references against target connections; later steps verify principals and setting types.

> [!TIP]
> **Validate before importing.** Resolve the effective configuration first and confirm every
> connection reference, environment variable, process owner, role and prerequisite is usable
> before a partial deployment can change the target.

Validation isn't atomic: import, app installation, settings, hooks and security assignments can partially complete before failure, so make hooks idempotent and record what ran. Deployment success isn't functional acceptance. In ALM4Dataverse, the preview Environment Analysis report compares supplied values privately without writing secret values to its report.

## Secrets, manual prerequisites and evidence

**Separate definitions from values.** Keep schemas, defaults and names in source. Supply target URLs, connection IDs, application IDs and secrets from provider variable groups, environments or secret stores at deployment time. For sensitive variables, prefer Key Vault references in the target with least-privilege access over raw values in provider variables.

**Keep secrets out of artefacts, settings files and logs.** Never package credentials, tokens or private keys. Treat deployment settings as sensitive and review what reaches build logs, artefacts and reports. Use reserved or synthetic values in examples.

**Document manual prerequisites.** Record connections, consent, application users, process owners and other steps automation doesn't create, with an owner, rotation or expiry cadence and a recovery procedure. Authentication modes and credential lifecycle are covered in [Deployment identities and credential lifecycle](deployment-identities.md).

**Record evidence without values.** Capture which settings and identities were applied where, and which settings template version was used, without writing secret values or unnecessary personal data into deployment records. A trail you can audit shouldn't become a second copy of your secrets.

## Pitfalls and controls

| Pitfall | Why it hurts | Control |
| --- | --- | --- |
| Connection reference record ID used instead of connection ID | Reference points nowhere and flows fail | Use connection ID from target connections; test flows after deployment |
| Connection not shared with process owner | Import validation or runtime execution fails | Share with service account and deployment identity; recheck on ownership change |
| Application user confused with process owner | Flows owned by service principal or disabled account | Supply a licensed user UPN per target and verify ownership and activation |
| Populated settings files committed with secrets | Plaintext credentials enter Git history | Commit keys only; render target files at deploy time |
| New environment variable missing from target values | Deployment fails partway through import | Discover required values from selected solutions and fail before import |
| Setup permissions mistaken for runtime access, or over-scoped identity | Pipeline lacks roles, consent or sharing, or a leak grants broad access | Verify as pipeline identity per environment; separate identities and least-privilege roles |
| Subject mismatch, expired or exposed secret | Login fails after rename, expires silently, or leaks in logs | Document subjects, track expiry, prefer WIF, never echo secrets |
| Repository values file drifts or holds secrets | Two sources of truth disagree at deployment, or credentials enter Git history | Keep secrets in the provider or Key Vault; separate values branch; never commit populated files |

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

Guided setup discovers selected solutions' connection references and environment-variable definitions and accepts values per environment: development, optional BUILD validation and each target; missing required values warn without showing saved secrets. Target-specific values stay out of `alm-config.psd1` and generated pipeline files. Azure DevOps uses `Environment-<name>` variable groups and a Power Platform service connection supporting workload identity federation or client secret (Build Tools task mode supports client secret only); GitHub uses environment variables and explicitly mapped secrets passed through each stage's `secrets-json` input, with OIDC or an application secret per the generated workflow.

**Where values come from is configurable.** `environmentValueSources` (v1.41.0 and later) lets each value class come from the provider, from a repository file on a named branch, or — for secrets — from Azure Key Vault under a naming convention, with per-environment overrides and `{environment}` / `{environmentPrefix}` placeholders managed by the `alm4d value-source` commands. Prefer the provider or Key Vault for anything sensitive: reserved variable names are rejected, Key Vault values are masked, and a repository values file needs its own branch discipline so it doesn't become a second, drifting source of truth. See [environment value sources](https://alm4dataverse.github.io/stable/setup/environment-value-sources/) and the [`alm4d value-source` reference](https://alm4dataverse.github.io/stable/cli/value-source/).

Connection references use `DataverseConnRef_<schema_name>` or JSON in `DATAVERSE_CONNECTION_REFS` (legacy alias `DATAVERSE_CONN_REFS`). Individual values apply first, JSON values override matching names, and newer JSON wins when both are non-empty; configure each reference once. Environment variables use `DataverseEnvVar_<schema_name>`, with sensitive values stored as secrets and mapped explicitly. Mapping order and aliases are documented in [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/#mapping-order-and-aliases), and the resolver skips null or empty values rather than using them to clear existing Dataverse values.

The process owner is `DataverseServiceAccountUpn` on Azure DevOps or `DATAVERSESERVICEACCOUNTUPN` in GitHub; a solution can override it with `serviceAccountUpnConfigKey`, and deployment assigns and activates processes for that user. Organisation settings, OrgDbOrgSettings and Power Platform settings apply before deployment and after `postDeploy`, letting settings such as unmanaged-customisation lockdown relax during import and restore afterwards. Placeholders such as `$(ENV_VAR)` and DotLiquid filters resolve from provider variables; missing variables fail deployment. Security assignments run after hooks and data without creating principals, and Environment Analysis previews settings and connection-reference resolution without writing secret values to its report. See [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) and [Organization and Power Platform settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route and provides guided per-environment value discovery, named variable and JSON mapping with documented precedence, secret-aware environment variables, process-owner resolution, organisation and Power Platform settings maps, placeholder resolution, identity configuration paths and security assignments. Custom Azure DevOps pipelines and custom GitHub Actions workflows can render deployment settings JSON and pass it to import tasks or actions, but must build and maintain discovery, template rendering, secret lookup, validation and output protection.

### Custom Azure DevOps pipeline

Azure Pipelines and Power Platform Build Tools provide environment-scoped variables, variable groups, Azure Key Vault integration, service connections supporting workload identity federation or client secret (Build Tools task mode supports client secret only), `PowerPlatformImportSolution@2` with `UseDeploymentSettingsFile` and `DeploymentSettingsFile`, and `PowerPlatformPublishCustomizations@2`. To match ALM4Dataverse you would build and maintain discovery of solution settings and per-environment values; readiness validation that required values and the target identity resolve before import; rendering of settings files from templates inside the deployment job so populated files never enter Git, artefacts or logs; handling for target connections, process owners, managed identity substitution and workload identity federation; records of the settings version applied without secret values; and a drift comparison equivalent to Environment Analysis. You still own manual prerequisites, including connections, consent, process owners and target Key Vault secrets.

### Custom GitHub Actions workflow

GitHub Actions provides environment-scoped variables and encrypted secrets, environments with protection rules and reviewers depending on plan, OpenID Connect federation, reusable workflows, artefacts, logs and secret masking, and Microsoft's `import-solution@v1` action with deployment settings inputs. To match ALM4Dataverse you would build and maintain per-environment variable and secret mapping into deployment stages, including explicit secret passing into reusable workflows; rendering of the settings file inside the deployment job so the populated file is never committed, uploaded or printed; validation before deployment that fails on missing variables or unresolved identities; target-specific Key Vault secret references in Dataverse secret environment variables with least-privilege vault access; identity configuration paths for managed identities, federated credentials and security assignments; records of applied settings without leaking secret values; a drift comparison equivalent to Environment Analysis; and plan-aware approval gates where required reviewers aren't available. Masking secret values in logs and pinning actions remain your responsibility, as do manual prerequisites such as connections, consent and process owners.

## References and implementation resources

### Deployment settings files, connections and environment variables

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `create-settings`, `import --settings-file`, and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — import task inputs including `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.
- [Read and update environment settings](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/organization-table) and [environment database settings](https://learn.microsoft.com/en-us/power-platform/admin/environment-database-settings) — organisation settings and OrgDbOrgSettings context.

### Provider secrets, variables and environment protection

- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [variables in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables) and [managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — secret and variable scoping, protection rules and required reviewers.
- [Create and use a service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) and [use Azure DevOps variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) — service connection types, secret variables, permissions and approvals.

### ALM4Dataverse settings and identity documentation

- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) and [GitHub secrets and variables reference](https://alm4dataverse.github.io/stable/config/github-secrets/) — guided discovery and editing per target, runtime names, secret mapping and precedence.
- [Azure DevOps environment variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) and [service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — per-target values, checks, and WIF versus client secret modes.
- [Organization and Power Platform settings setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/) and [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/#organization-and-power-platform-settings) — placeholders, filters, and pre- and post-deployment maps.

## Related reading

- [Connections and connection references](connections-and-connection-references.md)
- [Deployment identities and credential lifecycle](deployment-identities.md)
- [Building releases reproducibly](build-process.md)
- [Release artefacts, versions and evidence](artifact-management.md)
- [Data assets and hooks](data-assets-hooks.md)
- [Security roles and assignments](artifacts/security-roles-assignments.md)
- [Custom connectors and API integrations](artifacts/custom-connectors.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Release supply chain security](release-supply-chain.md)
- [Principles](principles.md)
- [Repository structure](repository-structure.md)
