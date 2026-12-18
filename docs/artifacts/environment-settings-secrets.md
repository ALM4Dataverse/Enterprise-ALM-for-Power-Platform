---
description: "How to keep Power Platform environment URLs, settings, connection references, identities and secrets out of release artefacts and source control."
---

# Environment settings, connections and secrets in ALM

A package should move unchanged between environments, while URLs, connection IDs,
environment variable values, client secrets and process-owner accounts differ by target.
Keeping definitions in source and supplying values at deployment time is what makes a
build reproducible without leaking credentials or development values into production. It's
also what lets you promote the same artefact through every stage and trust the result.
ALM4Dataverse is the primary enterprise implementation route this book uses for that
contract; custom Azure DevOps pipelines and custom GitHub Actions workflows are compared
later on native capability and what you would extend to match.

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

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

Target-specific values live in the CI provider's environment configuration rather than in
`alm-config.psd1`. Deployment reads the selected environment's variables and secrets, checks
required values and the target identity before importing, and records what was applied, so it
fails before an import rather than partway through one. Azure DevOps uses
`Environment-<name>` variable groups and a Power Platform service connection that supports
workload identity federation or client secret, while Build Tools task mode supports client
secret only; GitHub uses environment variables and explicitly mapped secrets passed through
each stage's `secrets-json` input, with OIDC or an application secret according to the
generated workflow.

Guided setup discovers the selected solutions' connection references and environment
variables, lets you enter target values, and warns about missing required values without
displaying saved secret values. Managed identities, workload identity federation and security
assignments have dedicated configuration paths so identities stay environment-specific.
Environment Analysis previews settings and connection-reference resolution without writing
secret values to its report.

See [Deployment settings, connections and identities](../deployment-settings.md),
[ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/),
[Configure deployment settings in guided setup](https://alm4dataverse.github.io/stable/setup/configuration-settings/),
[Configure authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and
[Adding Dataverse components: Organization-wide settings](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#organization-wide-settings).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides variable groups and Key Vault-backed variable groups, environments with
approvals and checks, service connections supporting workload identity federation or client
secret (though Power Platform Build Tools task mode supports client secret only), pipeline
artefacts and logs. The Power Platform CLI can generate deployment settings templates from a
solution, and `PowerPlatformImportSolution@2` can import with a deployment settings file.
Those pieces store and inject values, but the provider doesn't determine which solution
settings each target requires or validate them before deployment. To match the
ALM4Dataverse baseline you would have to build and maintain discovery of connection
references and environment variables in selected solutions and capture of per-environment
values into provider variables and secrets; readiness validation that every required value
and the target identity resolves before import, failing the job if a connection reference or
environment variable is missing; rendering of deployment settings files from committed
templates inside the deployment job so populated files never enter Git, artefacts or logs;
handling for target connections, process owners, managed identity substitution and
credential reporting, workload identity federation and security assignments; records of the
target and settings version applied without secret values; and a drift comparison equivalent
to the Environment Analysis preview of settings and connection-reference resolution. You
still own manual prerequisites such as creating and consenting connections, application
users and process owners, and storing secret environment variables as Key Vault references in
the target rather than raw values.

### Custom GitHub Actions workflow

GitHub Actions provides environment variables and encrypted secrets, environments with
protection rules and reviewers (depending on plan), OpenID Connect federation, reusable
workflows, artefacts, logs and secret masking. The Power Platform CLI generates deployment
settings templates, and `import-solution@v1` can import with a deployment settings file.
Those primitives don't resolve or validate a target's required solution settings for you. To
match the ALM4Dataverse baseline you would have to build and maintain per-environment
variable and secret mapping into deployment stages, including explicit secret passing into
reusable workflows and workflows; rendering of the deployment settings file from a committed
template inside the deployment job so the populated file is never committed or uploaded;
validation before deployment that fails on missing variables or unresolved identities;
target-specific Key Vault secret references in Dataverse secret environment variables with
least-privilege vault access, never raw values in Git, logs or artefacts; dedicated identity
configuration paths for managed identities, federated credentials and security assignments;
records of which settings and identities were applied without leaking secret values; a drift
comparison equivalent to the Environment Analysis preview; and plan-aware approval gates where
required reviewers aren't available. Masking secret values in logs and pinning actions remain
your responsibility, as do manual prerequisites such as connections, consent, application
users and process owners.

## References and implementation resources

- [Deployment settings file](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) and [Use environment variables in solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) - settings and variable definitions.
- [Create a connection reference](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) and [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - target connection and identity prerequisites.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - settings generation and import options.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) and [Azure DevOps service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) - federated CI authentication.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [GitHub Actions secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions) - storing target values outside source.
- [Managed environments licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) - process owners and app users may need licensing.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Custom connectors and API integrations](custom-connectors.md)
- [Connections and connection references](../connections-and-connection-references.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Security, governance and operations](../security-governance.md)
