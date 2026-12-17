---
description: "How to keep Power Platform environment URLs, settings, connection references, identities, and secrets out of release artifacts and source control."
---

# Environment settings, connections and secrets in ALM

A package should move unchanged between environments, while URLs, connection IDs,
environment variable values, client secrets and process-owner accounts differ by target.
Keeping definitions in source and supplying values at deployment time is what makes a
build reproducible without leaking credentials or development values into production.

## Why environment settings need a separate contract

Environment-specific configuration fails in predictable ways:

- A solution package or deployment settings file embeds a development URL, connection ID
  or secret, and the same value reaches production.
- A connection reference is present but bound to the wrong connection or missing a consent.
- A newly added environment variable is absent from the target settings file, so deployment
  fails midway through import.
- Plaintext deployment settings, logs or artifacts retain credentials or customer data.

Connection references and environment variable definitions can travel in a solution, but
their target bindings and values generally cannot. Some steps, such as creating
connections or consenting to them, remain environment administration.

## Techniques that work across tools

**Separate definitions from values.** Keep schemas, defaults and names in source. Supply
target URLs, connection IDs, application IDs and secrets from provider variable groups,
environments or secret stores at deployment time.

**Validate before importing.** Check that every required value and identity resolves for
the target before deployment starts. Prefer federated workload identities or managed
identities over stored client secrets, and grant least-privilege access for each target.

**Document manual prerequisites.** Record connections, consents, application users,
process owners and other steps that automation does not create. Give each item an owner,
rotation or expiry cadence and a recovery procedure.

**Keep secrets out of artifacts and logs.** Never package credentials, tokens or private
keys. Treat deployment settings as potentially sensitive and review what reaches build
logs, artifacts and reports. Use reserved or synthetic values in examples.

**Record evidence without values.** Capture which settings and identities were applied to
which environment, but avoid writing secret values or unnecessary personal data into
deployment records.

## How common approaches handle settings and secrets

| Approach | Where values live | Main boundary |
| --- | --- | --- |
| Manual deployment and settings files | Operator edits settings or environment values before import | Easy to expose secrets, apply the wrong target values or miss a new key |
| Built-in Power Platform Pipelines | Preconfigured connections, environment variables and deployment settings | Some configuration remains interactive; extensions require a custom host and flows |
| Custom Azure DevOps or GitHub pipelines | Provider variable groups, environments, secret stores and federated identities | Team owns variable schema, validation, rotation, logs and manual prerequisites |
| ALM4Dataverse | Target environment settings and secret stores, with generated deployment settings | Connections and some identities remain environment administration |

## How ALM4Dataverse approaches this

ALM4Dataverse keeps target-specific values in the CI provider's environment configuration
rather than in `alm-config.psd1`. Deployment reads the selected environment's variables
and secrets, checks required values and the target identity before importing, and records
what was applied. Guided setup discovers the selected solutions' connection references and
environment variables, lets you enter target values, and warns about missing required
values without displaying saved secret values. Managed identities, workload identity
federation and security assignments have dedicated configuration paths so identities stay
environment-specific. Environment Analysis previews settings and connection-reference
resolution without writing secret values to its report.

See [Deployment settings, connections and identities](../deployment-settings.md),
[ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/),
[Configure deployment settings in guided setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/),
[Configure authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and
[Adding Dataverse components: Organization-wide settings](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#organization-wide-settings).

## References and custom-pipeline building blocks

- [Deployment settings file](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) and [Use environment variables in solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) - settings and variable definitions.
- [Create a connection reference](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) and [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - target connection and identity prerequisites.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - settings generation and import options.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) and [Azure DevOps service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) - federated CI authentication.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [GitHub Actions secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions) - storing target values outside source.
- [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - process owners and app users may need licensing.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Security, governance and operations](../security-governance.md)
