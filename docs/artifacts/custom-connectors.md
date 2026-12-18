---
description: "How to package Power Platform custom connectors in a separate solution, deploy them first and configure per-environment hosts, authentication and secrets."
---

# Custom connectors and API integrations in ALM

A custom connector wraps an API so that Power Apps, Power Automate, Copilot Studio agents and other Power Platform components can call it using a familiar connector experience. It holds an API definition, security settings and policies, and it is a solution component. That last point is where most delivery problems start: a custom connector is not just another file in an app package. It needs its own solution, its own deployment order and a deliberate plan for the parts that differ between environments.

Get those right and custom connectors become ordinary managed dependencies. Get them wrong and imports fail with missing connectors, development endpoints leak into production, or every environment needs hand-editing after deployment.

ALM4Dataverse is the book's primary enterprise implementation route for custom connectors.
Custom Azure DevOps pipelines and custom GitHub Actions workflows are compared later on
native capability and what you would extend to match.

## Put custom connectors in their own solution

> [!IMPORTANT]
> **A custom connector belongs in a separate solution and must be deployed before any solution that uses it.** Microsoft's guidance is to import a separate solution containing only the custom connectors before importing the solution that contains the flows, apps or connection references that use them. Azure needs to register the connector before it can resolve a connection reference or flow that depends on it.

The failure is predictable. If you package a custom connector in the same solution as a canvas app or cloud flow, the import of that combined solution tries to register the connector while it is also registering the flows or connection references. Azure may fail the import or refuse to start it. The same problem appears when a connection reference points to a connector that was never imported into the target environment.

Treat the connector provider solution as the owner of the connector:

- Create the custom connector inside an unmanaged solution, or add the existing custom connector to a solution before export. A custom connector must be solution-aware before its connection references can be exported.
- Keep the connector in its own solution, separate from the solutions that contain apps, flows, agents and their connection references. Name it clearly, such as a connectors or shared API solution.
- Export and deploy that connector solution first. Then deploy each consuming solution. In a release package or a configured solution order, list the connector solution before every solution that uses it.
- Don't let consuming solutions quietly take ownership of the same connector. Adding "required objects" to an app solution can pull the connector into that solution too. One connector should have one owning solution; consuming solutions refer to it through connection references.

This is more than tidiness. Solution dependency metadata isn't complete for custom connectors: Microsoft documents that dependencies aren't logged. A package or pipeline can't reliably discover that a flow or app needs a connector unless you put the connector in the target environment first. Make the order explicit in your release process and test it in a clean environment.

### Other constraints worth knowing

- **Licensing and access.** Creating a solution custom connector requires a Dataverse or Dynamics 365 Customer Engagement licence and a security role that grants connector create access. Plan who can create and manage connectors in each environment.
- **No classic Solution Explorer.** Custom connectors aren't available in classic Solution Explorer. Manage them from the modern solutions experience or automation.
- **Role assignments don't travel.** Solution custom connectors are created without role assignments, and role assignments aren't maintained when connectors are exported or imported because they depend on users in each environment. After deployment, configure connector sharing and role-based security in the target. Until the connector is shared, other users generally see only its description, authentication mode and sharing details.
- **Connection references need a solution-aware connector.** Custom connectors used with connection references must be solution-aware before those connection references can be exported. The connector is the dependency; the connection reference belongs with the consuming app or flow solution.
- **Credentials and connections are recreated per environment.** Importing a connector doesn't carry over authenticated connections. Re-enter any credentials required by the connector and create or share the connections each environment needs.

> [!TIP]
> **Test deployment into an empty environment.** A clean target quickly exposes missing connector order, missing role assignments and environment variables that still hold development values. A target that already contains the connector will hide those mistakes.

## Configure a custom connector differently per environment

Four things usually change between development, test and production:

- The API **host, scheme or base URL**.
- **Authentication settings** such as OAuth client ID, client secret, login URL, refresh URL or an API key.
- The **connection** the consuming app or flow uses in that environment.
- **Connector sharing and role assignments**, plus the values the consuming app or flow passes to the API.

Separate definitions from values. The connector's actions, triggers, policies and definition should be the same everywhere; environment-specific values should be supplied at deployment or generated from environment configuration. The main mechanism is **environment variables used by the custom connector**.

### Use environment variables for host and security fields

Create environment variable definitions in the same connector solution as the custom connector. Use a meaningful publisher-prefixed schema name and one variable per value, for example `contoso_OrdersApiHost`, `contoso_OrdersApiClientId`, `contoso_OrdersApiClientSecret` and `contoso_OrdersApiTokenUrl`. Then reference them from the connector's **General** and **Security** settings with the syntax:

```text
@environmentVariables("contoso_OrdersApiHost")
```

Microsoft's current documentation supports environment variable references for custom connector properties such as Host, Base URL, Client ID, Client Secret, Login URL and Refresh URL. Use them wherever the connector would otherwise hard-code an environment value:

- **Host and Base URL** point at the target environment's API instance or gateway.
- **OAuth or Entra ID settings** use the target environment's application registration, client ID, secret and token endpoints. Separate app registrations per environment are safer than sharing one across all environments.
- **API keys or other secrets** should be supplied through secret variables rather than stored in the connector definition or source control.

Environment variables aren't supported in custom connector actions, triggers or policies. They configure the connector's host and security layer, not arbitrary operation inputs. If an operation needs an environment-specific query parameter, tenant identifier or policy value, pass it as an operation input from the calling app or flow using that application's own environment configuration, or use a stable façade such as Azure API Management with environment-specific backends. Don't hide environment values in the operation definition.

### Keep secrets in Key Vault

For OAuth client secrets and API keys, create the environment variable with the **Secret** data type and an **Azure Key Vault** secret store reference. A secret environment variable with a plain Text data type isn't encrypted and shouldn't hold a client secret. The target environment's variable value should be a reference to a secret in that environment's Key Vault, not the secret itself, and the Dataverse service principal needs read access to the vault secret.

That keeps secret material out of the solution, source control, build artefacts and deployment logs. Rotate client credentials deliberately, give each environment its own credentials where possible and record who owns renewing them.

### Leave the values out of the exported solution

Environment variable definitions should travel with the connector solution, but target values should be supplied for each environment. In development, keep the working value locally and remove the current value from the solution before export so the development value isn't packaged for other environments. If a default or existing value is already present in the solution or target, an interactive import won't prompt for a new one.

For automated deployment, use a deployment settings file. Generate a template for the connector solution with:

```text
pac solution create-settings --solution-zip <connector-solution.zip> --settings-file <connector-settings.json>
```

Fill in the `EnvironmentVariables` values for the target environment, then pass the file to import:

```text
pac solution import --path <connector-solution.zip> --environment <target> --settings-file <connector-settings.json> --publish-changes
```

Keep the keys-and-defaults template in Git and render the real values at deployment from the provider's environment-scoped variables and secrets. For a Secret variable, the value in the settings file is the target environment's Key Vault secret reference, not the raw secret. Never commit populated settings files containing secrets or real tenant values.

### Resave the connector after values change

Custom connector environment variable values are resolved when the connector is created or updated. Changing an environment variable's value doesn't automatically rewrite an existing connector: the connector needs to be saved or updated before it uses the new value.

Account for that in deployment and verification. After importing the connector solution with target values, open and save the connector where the platform requires it, or have an explicit post-deployment step and check. Your smoke test should call an operation against the target host and confirm the response, rather than relying on import success alone.

### Wire up connections and connection references

The connector definition and its environment values are only half the configuration. Apps, flows and agents don't call the connector definition directly; they use a connection reference that points to an authenticated connection in the environment.

1. Deploy the connector solution first with its target environment variable values.
2. Configure connector sharing and role assignments in the target, and create an authenticated connection to the connector. This may involve an interactive consent step; document who completes it and treat it as an environment prerequisite.
3. Share the connection with the process owner or application identities that need it. Deployment validates that a connection is usable by the connection reference owner; supplying a connection ID doesn't create or share it.
4. Deploy the consuming solution with a deployment settings file that supplies the target `ConnectionReferences` and any consuming-solution environment variables. Keep connection IDs per environment in provider configuration, not in Git.
5. Run a smoke test through the consuming app, flow or agent to prove the connector, connection and target host work together.

If several environments use the same custom connector, expect a separate connection and usually separate connector sharing per environment. A connector defined once should not mean one connection shared across development, test and production.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

List the separate custom connector solution before every consuming solution in `solutions`,
and keep the connector out of consuming solutions. Guided setup discovers connection
references and environment variables in selected solutions and accepts per-environment
values: use them for the connector solution's host and security variables, and use the
consuming solution's connection references for target connections. See
[configuration settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/)
and [deployment settings](https://alm4dataverse.github.io/stable/usage/deploying/).

ALM4Dataverse doesn't create connections, configure connector sharing or role assignments, or
resave custom connectors after deployment. Key Vault access, connections, sharing and smoke
tests remain part of environment preparation and the runbook. Check
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
for the boundaries.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps pairs with Power Platform Build Tools and the Power Platform CLI for the
solution mechanics: `PowerPlatformImportSolution@2` can import a solution with a deployment
settings file, so the settings file supplies the target values for environment variables
referenced with `@environmentVariables(...)` in the connector definition and for consuming
connection references, while variable groups, Key Vault-backed groups and service
connections hold environment values and credentials. The task doesn't know about connector
solution ordering or custom connector save-time behaviour. To match the ALM4Dataverse
baseline you would have to build and maintain pipeline ordering that places the connector
solution before every consuming solution, discovery and validation of connection references
and environment variables for each target, rendering of per-environment settings for the
connector's host and security variables and consuming connection mappings, and checks for
missing required values before import. You would still own connector sharing, role
assignments, connection creation and consent, Key Vault access, resaving or verifying the
connector after its values change, operation smoke tests against the target host, and
evidence of deployment order.

### Custom GitHub Actions workflow

GitHub Actions pairs with Microsoft's Power Platform Actions and the Power Platform CLI:
`import-solution@v1` imports solution packages, and environments, variables, secrets and
OpenID Connect supply per-target values and credentials, with reusable workflows or
separate workflows sequencing jobs. To match the ALM4Dataverse baseline you would have to
build and maintain cross-workflow ordering that mirrors connector-before-consumer
dependencies, separate version pinning for the connector solution, discovery and validation
of required environment variables and connection references per environment, rendering of
target deployment settings files for connector host and security variables and consuming
connection mappings without committing secrets, and a recorded deployment order in the run
evidence. As with Azure DevOps, connector sharing, role assignments, connection creation and
consent, Key Vault access, resaving after variable changes and target-host smoke tests remain
runbook steps you own, because importing the connector doesn't bring credentials or sharing.

## References and implementation resources

- [Create custom connectors in solutions](https://learn.microsoft.com/en-us/connectors/custom-connectors/customconnectorssolutions) - solution custom connectors, import order, credential re-entry, role assignments and known limitations.
- [Use environment variables in solution custom connectors](https://learn.microsoft.com/en-us/connectors/custom-connectors/environment-variables) - `@environmentVariables(...)` syntax, supported fields, Key Vault secrets, save-time behaviour and removing values from solutions.
- [Use environment variables in Power Platform solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) - environment variable definitions, values, secret stores and deployment behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment settings files, `pac solution create-settings`, connection sharing and validation.
- [Create a connection reference](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) - connection references, connections and sharing with apps, flows and owners.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - solution export, import, settings generation and deployment commands.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Settings, values and secrets](../settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](../deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Azure infrastructure in ALM](../adjacent/azure-infrastructure.md)
- [Testing and validation](../testing-validation.md)
- [Security, governance and operations](../security-governance.md)
- [Approvals, promotion and recovery](../approvals-recovery.md)
- [Glossary](../glossary.md)
- [Configuration settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
