---
description: "How Power Platform environment-specific settings, values and secrets resolve per target, with ALM4Dataverse validation and custom pipeline capability notes."
---

# Environment-specific settings, values and secrets

Your release artefact should be the same everywhere. Your application cannot be. Flows need environment-specific connections and endpoints, variable values differ between development and production, and some of those values are secrets that must never travel inside the artefact. Deployment settings bridge one immutable artefact and many targets.

Target configuration has layers: where environment-specific values come from, how deployment settings files work, how precedence and validation behave before an import changes anything, and how secrets and manual prerequisites are handled. For deployment identities, see [Deployment identities and credential lifecycle](deployment-identities.md). For creating and mapping target connections, see [Connections and connection references](connections-and-connection-references.md).

## Why target configuration needs a separate contract

Environment-specific configuration fails in predictable ways. A package or settings file embeds a development URL, connection ID or secret that reaches production. A connection reference binds to the wrong connection or lacks consent. A new environment variable is missing from target values, so the import fails midway. Plaintext settings, logs or artefacts retain credentials.

Connection references and environment variable definitions travel in a solution, but their target bindings and values generally cannot. The solution moves; the values do not. Creating connections and granting consent remain environment administration.

Keeping definitions in source and supplying values at deployment time makes a build reproducible without leaking development values into production.

## Three layers of target configuration

Target configuration is not one shared settings file. It is three inputs that combine at deployment time.

![Three configuration sources resolving into one effective target configuration](assets/diagrams/configuration-layers.svg)

*Figure 1. Three inputs combine at deployment: the source-controlled baseline, the target environment overlay, and the runtime identity and secrets, resolved into an effective configuration that is never committed as one shared value set.*

The **source-controlled baseline** holds solution definitions, variable defaults, settings keys, asset definitions, organisation-setting maps and security rules. It describes what the application expects, not which environment it lives in.

The **environment overlay** supplies connection IDs, variable values, process-owner identity and environment settings for one target. It lives in CI environment-scoped configuration such as GitHub environment variables or an Azure DevOps variable group, not in Git.

The **runtime identity and secrets** layer adds the Dataverse application user and roles plus the pipeline credential. Secrets stay in the secret store and reach only the jobs that need them.

Resolving these layers in order, validating them and applying them at the right deployment step produces the effective target configuration.

## Environment-specific values and where they come from

| Value or setting | Defined in source | Supplied or created in target | Secret | Notes |
| --- | --- | --- | --- | --- |
| Solution components | Solution source and packages | Imported by deployment | No | Portable release content |
| Environment variable definitions and defaults | Solution definition | Managed definition; value is target customisation | Depends | Defaults safe, never production values |
| Environment variable values | Key or placeholder | Platform variable or secret | If sensitive | May use Key Vault |
| Connection references | Solution | Target connection ID | No | Connection must exist and be usable by owner |
| Connections and sharing | Not in source | Created and shared by an administrator or designated owner | Credential stays with connector | Deployment does not create or share |
| Process owner (service account) | Owner key or setting | Licensed Dataverse user UPN | No | Owns and activates flows; not deployment identity |
| Organisation and Power Platform settings | Pre- and post-deployment maps | Dataverse or Power Platform APIs | Via placeholders | Post-deployment maps restore tightened settings |
| Security assignments and Dynamics 365 apps | Rules and minimum versions | Principals and roles must exist; apps installed or upgraded | No | No principal creation; app install cannot be rolled back |

A **connection reference** is a solution component pointing to a connection. Deployment supplies the target **connection ID**, not the Dataverse `connectionreference` record ID. The **process owner** is a licensed Dataverse user who owns and activates flows, not the import identity.

Import validates that referenced connections are usable by the connection reference owner, so target connections must belong to, or be shared with, the identity that owns deployed processes. Supplying a connection ID neither creates nor shares a connection. Plan connections, sharing, users, teams, roles and Key Vault access as provisioning.

**Give every value class one home.** Decide where each class of value lives before choosing a mechanism. The home decides who can change the value, how the change is reviewed, how it rotates, and what happens when two copies disagree.

Platform configuration is pipeline-managed and can hold secrets, but a reviewer cannot see it in a pull request. A repository file is reviewable and portable, but it stays in Git history and must never hold a secret. A central secret store rotates properly and controls access, at the cost of a dependency every deployment must reach.

Any of these can be the right home for a given class. Two homes for the same value in one environment guarantee drift, because nothing reconciles them at deployment time.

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

The example uses reserved placeholders. Real values are the connection reference schema name, a target connection ID from **Data > Connections**, and the matching connector ID. Generated files usually start empty.

> [!WARNING]
> **Deployment settings files are plaintext.** Keep the keys-and-defaults template in Git,
> render target values and secrets at deployment time, and validate every key before import.

The format is explicit, per-solution, validated during import and easy to diff. It covers only connection references and environment variables. Process ownership, connection sharing, organisation and Power Platform settings, security assignments, app prerequisites and infrastructure are outside its scope.

A common pattern keeps a keys-and-defaults template in Git, renders the target file at deployment, and validates every key before import. The populated file must never be committed, uploaded as a workflow artefact, or printed to logs.

## Precedence and validation at deployment

Resolution should be predictable. The artefact supplies structure and defaults, the target overlay supplies values, and secrets supply sensitive values at runtime. An explicit target value overrides a solution default. Existing values change only when deployment supplies one, and omitting a key need not clear it. Missing placeholder variables fail unless a filter supplies a default. Ownership and security assignments are explicit steps, not inferred from packages.

![Configuration inputs from the artefact, target overlay and runtime identity resolved into an effective target configuration, validated, then applied before dependency-ordered solution import](assets/diagrams/deployment-configuration-flow.svg)

*Figure 2. Configuration resolution checks the baseline, target overlay, and identity before the deployment applies settings or imports solutions.*

Validate early; a half-failed deployment has already changed something. Discovery confirms that every connection reference and variable has a target value. Identity checks confirm that the application user, roles, process owner, connections, sharing and Power Platform API permissions are usable. Import validates references against target connections; later steps verify principals and setting types.

> [!TIP]
> **Validate before importing.** Resolve the effective configuration first and confirm every
> connection reference, environment variable, process owner, role and prerequisite is usable
> before a partial deployment can change the target.

Validation is not atomic. Import, app installation, settings, hooks and security assignments can partially complete before failure, so make hooks idempotent and record what ran. Deployment success is not functional acceptance. In ALM4Dataverse, the preview Environment Analysis report compares supplied values privately without writing secret values to its report.

## Secrets, manual prerequisites and evidence

**Separate definitions from values.** Keep schemas, defaults and names in source. Supply target URLs, connection IDs, application IDs and secrets from platform variable groups, environments or secret stores at deployment time. For sensitive variables, prefer Key Vault references in the target with least-privilege access over raw values in platform variables.

**Keep secrets out of artefacts, settings files and logs.** Never package credentials, tokens or private keys. Treat deployment settings as sensitive and review what reaches build logs, artefacts and reports. Use reserved or synthetic values in examples.

**Document manual prerequisites.** Record connections, consent, application users, process owners and other steps automation does not create, with an owner, rotation or expiry cadence and a recovery procedure. Authentication modes and credential lifecycle are covered in [Deployment identities and credential lifecycle](deployment-identities.md).

**Record evidence without values.** Capture which settings and identities were applied where, and which settings template version was used, without writing secret values or unnecessary personal data into deployment records. A trail you can audit should not become a second copy of your secrets.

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
| Repository values file drifts or holds secrets | Two sources of truth disagree at deployment, or credentials enter Git history | Keep secrets in the platform or Key Vault; separate values branch; never commit populated files |

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse has powerful configurable sources for configuration data.

Values can come from GitHub environments or Azure DevOps variable groups named after the environment, from a repository file for reviewable non-secrets, or from Azure Key Vault for rotation. Guided setup discovers the environment variables and connection references in your selected solutions and collects a value for each target; sensitive values go to GitHub or Azure DevOps secrets, never `alm-config.psd1` or the artefact.

At DEPLOY it resolves and validates the full set before changing anything.

To configure this, add a value for every environment variable and connection reference for each target in guided setup's environment-values editor, or choose a repository file or Key Vault source. For more information see [environment value sources](https://alm4dataverse.github.io/stable/usage/environment-value-sources/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Target binding in a custom pipeline is a deployment-settings file rendered per target and passed to import. The file is generated from the solution, filled from platform variables at run time, and never committed or uploaded.

```yaml
# Azure DevOps
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-$(EnvironmentName)'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
    UseDeploymentSettingsFile: true
    DeploymentSettingsFile: '$(Pipeline.Workspace)/settings/$(EnvironmentName).json'
```

GitHub Actions uses `microsoft/powerplatform-actions/import-solution@<full-commit-sha>` with `environment-url`, `solution-file`, `use-deployment-settings-file` and `deployment-settings-file`. Generate the keys-and-defaults template with `pac solution create-settings`, keep that template in Git, and render values into the target copy in a step that never echoes them.

The format covers connection references and environment variables only. Process ownership, organisation settings, security assignments and secrets need your own steps around the import. That assembly is the route's real cost.

## References and implementation resources

### Deployment settings files, connections and environment variables

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.
- [pac solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — `create-settings`, `import --settings-file`, and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — import task inputs including `UseDeploymentSettingsFile` and `DeploymentSettingsFile`.
- [Read and update environment settings](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/organization-table) and [environment database settings](https://learn.microsoft.com/en-us/power-platform/admin/environment-database-settings) — organisation settings and OrgDbOrgSettings context.

### Platform secrets, variables and environment protection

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
