---
description: "What custom connectors change about a Power Platform release: their own solution, deployed first, with a host, secrets and sharing for each environment."
---

# Custom connectors

## What to know first

> [!IMPORTANT]
> **A custom connector belongs in a separate solution and must be deployed before any solution that uses it.** Microsoft's guidance is to import a separate solution containing only the custom connectors before importing the solution that contains the flows, apps or connection references that use them. Azure needs to register the connector before it can resolve a connection reference or flow that depends on it.

The failure is predictable. If you package a custom connector in the same solution as a canvas app or cloud flow, the import of that combined solution tries to register the connector while it is also registering the flows or connection references. Azure may fail the import or refuse to start it.

## Give the connector one owner

- Create the custom connector inside an unmanaged solution, or add the existing custom connector to a solution before export. A custom connector must be solution-aware before its connection references can be exported.
- Keep the connector in its own solution, separate from the solutions that contain apps, flows, agents and their connection references. Name it clearly, such as a connectors or shared API solution.
- Export and deploy that connector solution first. Then deploy each consuming solution. In a release package or a configured solution order, list the connector solution before every solution that uses it.
- Don't let consuming solutions quietly take ownership of the same connector. Adding "required objects" to an app solution can pull the connector into that solution too. One connector should have one owning solution; consuming solutions refer to it through connection references.

- **Licensing and access.** Creating a solution custom connector requires a Dataverse or Dynamics 365 Customer Engagement licence and a security role that grants connector create access. Plan who can create and manage connectors in each environment.
- **No classic Solution Explorer.** Custom connectors aren't available in classic Solution Explorer. Manage them from the modern solutions experience or automation.
- **Role assignments don't travel.** Solution custom connectors are created without role assignments, and role assignments aren't maintained when connectors are exported or imported because they depend on users in each environment. After deployment, configure connector sharing and role-based security in the target. Until the connector is shared, other users generally see only its description, authentication mode and sharing details.
- **Connection references need a solution-aware connector.** Custom connectors used with connection references must be solution-aware before those connection references can be exported. The connector is the dependency; the connection reference belongs with the consuming app or flow solution.
- **Credentials and connections are recreated per environment.** Importing a connector doesn't carry over authenticated connections. Re-enter any credentials required by the connector and create or share the connections each environment needs.

## Change the host and credentials per environment

- The API **host, scheme or base URL**.
- **Authentication settings** such as OAuth client ID, client secret, login URL, refresh URL or an API key.
- The **connection** the consuming app or flow uses in that environment.
- **Connector sharing and role assignments**, plus the values the consuming app or flow passes to the API.

Create environment variable definitions in the same connector solution as the custom connector. Use a meaningful publisher-prefixed schema name and one variable per value, for example `contoso_OrdersApiHost`, `contoso_OrdersApiClientId`, `contoso_OrdersApiClientSecret` and `contoso_OrdersApiTokenUrl`. Then reference them from the connector's **General** and **Security** settings with the syntax:

```text
@environmentVariables("contoso_OrdersApiHost")
```

Microsoft's current documentation supports environment variable references for custom connector properties such as Host, Base URL, Client ID, Client Secret, Login URL and Refresh URL. Use them wherever the connector would otherwise hard-code an environment value:

- **Host and Base URL** point at the target environment's API instance or gateway.
- **OAuth or Entra ID settings** use the target environment's application registration, client ID, secret and token endpoints. Separate app registrations per environment are safer than sharing one across all environments.
- **API keys or other secrets** should be supplied through secret variables rather than stored in the connector definition or source control.

Environment variables aren't supported in custom connector actions, triggers or policies. They configure the connector's host and security layer, not arbitrary operation inputs.

If an operation needs an environment-specific query parameter, tenant identifier or policy value, pass it as an operation input from the calling app or flow using that application's own environment configuration, or use a stable façade such as Azure API Management with environment-specific backends. Don't hide environment values in the operation definition.

### Keep secrets in Key Vault

For OAuth client secrets and API keys, create the environment variable with the **Secret** data type and an **Azure Key Vault** secret store reference. A secret environment variable with a plain Text data type isn't encrypted and shouldn't hold a client secret.

The target environment's variable value should be a reference to a secret in that environment's Key Vault, not the secret itself, and the Dataverse service principal needs read access to the vault secret.

### Resave the connector after a value changes

Custom connector environment variable values are resolved when the connector is created or updated. Changing an environment variable's value doesn't automatically rewrite an existing connector: the connector needs to be saved or updated before it uses the new value.

After a host change, the connector owner checks the saved definition in the target and resaves it if required. Have the process owner call a harmless operation through the consuming flow. Confirm the request reached the intended host under the expected identity. A successful test in the connector editor alone doesn't prove the binding used by the flow.

## Deploy in this order

1. Deploy the connector solution first with its target environment variable values.
2. Configure connector sharing and role assignments in the target, and create an authenticated connection to the connector. This may involve an interactive consent step; document who completes it and treat it as an environment prerequisite.
3. Share the connection with the process owner or application identities that need it. Deployment validates that a connection is usable by the connection reference owner; supplying a connection ID doesn't create or share it.
4. Deploy the consuming solution with a deployment settings file that supplies the target `ConnectionReferences` and any consuming-solution environment variables. Keep connection IDs per environment in platform configuration, not in Git.
5. Run a smoke test through the consuming app, flow or agent to prove the connector, connection and target host work together.

![Release order showing the custom connector solution deployed with target values before consuming apps, flows and agents verify their connection](../assets/diagrams/connector-deployment-order.svg)

*Figure 1. Deploy the connector solution first, bind environment-specific values, then deploy consuming solutions and verify authentication.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Bind connections for each target](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/), with the connector's solution listed before the solutions that use it. Creating, consenting to and sharing the connection stay manual.

## References and implementation resources

- [Create custom connectors in solutions](https://learn.microsoft.com/en-us/connectors/custom-connectors/customconnectorssolutions) - solution custom connectors, import order, credential re-entry, role assignments and known limitations.
- [Use environment variables in solution custom connectors](https://learn.microsoft.com/en-us/connectors/custom-connectors/environment-variables) - `@environmentVariables(...)` syntax, supported fields, Key Vault secrets, save-time behaviour and removing values from solutions.

## Related reading

- [Settings, connections and secrets](../settings-and-secrets.md): bind the connection.
- [Solutions](../solutions.md): order dependent solutions.
- [Many repositories](../scaling-across-repositories.md#share-a-base-solution-between-repositories): share one connector between applications.
