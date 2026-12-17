---
description: "How to keep Power Platform environment URLs, settings, connection references, identities and secrets out of release artefacts and source control."
---

# Environment settings, connections and secrets in ALM

A package should move unchanged between environments, while URLs, connection IDs,
environment variable values, client secrets and process-owner accounts differ by target.
Keeping definitions in source and supplying values at deployment time is what makes a
build reproducible without leaking credentials or development values into production. It's
also what lets you promote the same artefact through every stage and actually trust the
result.

## Why environment settings need a separate contract

Environment-specific configuration fails in predictable ways:

- A solution package or deployment settings file embeds a development URL, connection ID
  or secret, and the same value reaches production.
- A connection reference is present but bound to the wrong connection or missing a consent.
- A newly added environment variable is absent from the target settings file, so deployment
  fails midway through import.
- Plaintext deployment settings, logs or artefacts retain credentials or customer data.

Connection references and environment variable definitions can travel in a solution, but
their target bindings and values generally can't. That's the trap: the solution moves, but
the values don't. Some steps, such as creating connections or consenting to them, remain
environment administration. No pipeline is going to click through a consent prompt for you.
For the complete create, share, map and verify procedure, see
[connections and connection references](../connections-and-connection-references.md).

## Techniques that work across tools

**Separate definitions from values.** Keep schemas, defaults and names in source. Supply
target URLs, connection IDs, application IDs and secrets from provider variable groups,
environments or secret stores at deployment time. The definition is the same everywhere;
only the value changes.

**Validate before importing.** Check that every required value and identity resolves for
the target before deployment starts. Prefer federated workload identities or managed
identities over stored client secrets, and grant least-privilege access for each target.
Failing before the import is a lot cheaper than failing halfway through it.

**Document manual prerequisites.** Record connections, consents, application users,
process owners and other steps that automation doesn't create. Give each item an owner,
rotation or expiry cadence and a recovery procedure. If a human has to do something before
a release works, write it down.

**Keep secrets out of artefacts and logs.** Never package credentials, tokens or private
keys. Treat deployment settings as potentially sensitive and review what reaches build
logs, artefacts and reports. Use reserved or synthetic values in examples.

**Record evidence without values.** Capture which settings and identities were applied to
which environment, but avoid writing secret values or unnecessary personal data into
deployment records. You want a trail you can audit, not a second copy of your secrets.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse keeps target-specific values in the CI provider's environment configuration
    rather than in `alm-config.psd1`. Deployment reads the selected environment's variables
    and secrets, checks required values and the target identity before importing, and records
    what was applied. In other words, it fails early if something's missing rather than
    finding out partway through an import.

    Guided setup discovers the selected solutions' connection references and environment
    variables, lets you enter target values, and warns about missing required values without
    displaying saved secret values. Managed identities, workload identity federation and
    security assignments have dedicated configuration paths so identities stay
    environment-specific. Environment Analysis previews settings and connection-reference
    resolution without writing secret values to its report.

    See [Deployment settings, connections and identities](../deployment-settings.md),
    [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/),
    [Configure deployment settings in guided setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/),
    [Configure authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and
    [Adding Dataverse components: Organization-wide settings](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#organization-wide-settings).

=== "Custom Azure DevOps pipeline"

    Use Azure DevOps variable groups for non-sensitive target values, Key Vault-linked groups for secrets and one group per environment. Commit only a deployment settings template generated from the solution; render the settings file in the deployment job and pass it to `PowerPlatformImportSolution@2` with `UseDeploymentSettingsFile: true`. Fail the job if a required connection reference or environment variable is missing.

    Create and share connections before deployment; the pipeline supplies the target connection ID but doesn't create consent or sharing. For secret environment variables, store the Key Vault secret reference in the target environment, not the raw value in Git or logs. Record which target and settings version were applied without logging secrets.

=== "Custom GitHub Actions workflow"

    Use GitHub environment variables and secrets scoped to each target. Render the deployment settings file from a committed template inside the deployment job and pass it to `import-solution@v1` with `use-deployment-settings-file: true`; never commit or upload the rendered file. Prefer one environment per target so secrets can't leak across test and production jobs.

    Create, consent and share target connections before deployment, and store only the connection ID in environment configuration. Use Key Vault-backed secret environment variables in Dataverse for secrets, with target-specific secret references and least-privilege vault access. Add a validation step for missing variables and mask secret values in logs.

## References and implementation resources

- [Deployment settings file](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) and [Use environment variables in solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) - settings and variable definitions.
- [Create a connection reference](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) and [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - target connection and identity prerequisites.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - settings generation and import options.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) and [Azure DevOps service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) - federated CI authentication.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [GitHub Actions secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions) - storing target values outside source.
- [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - process owners and app users may need licensing.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Custom connectors and API integrations](custom-connectors.md)
- [Connections and connection references](../connections-and-connection-references.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Security, governance and operations](../security-governance.md)
