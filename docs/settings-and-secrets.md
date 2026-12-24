---
description: "Point one Power Platform build at many targets: environment variables, connection references, sharing, secrets and the checks to run before an import."
---

# Settings, connections and secrets

Your release artefact should be the same everywhere. Your application cannot be. Flows need environment-specific connections and endpoints, variable values differ between development and production, and some of those values are secrets that must never travel inside the artefact. Deployment settings bridge one immutable artefact and many targets.

Environment-specific configuration fails in predictable ways. A package or settings file embeds a development URL, connection ID or secret that reaches production. A connection reference binds to the wrong connection or lacks consent. A new environment variable is missing from target values, so the import fails midway. Plaintext settings, logs or artefacts retain credentials.

![Three configuration sources resolving into one effective target configuration](assets/diagrams/configuration-layers.svg)

*Figure 1. Three inputs combine at deployment: the source-controlled baseline, the target environment overlay, and the runtime identity and secrets, resolved into an effective configuration that is never committed as one shared value set.*

## Which values change, and where they live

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

**Give every value class one home.** Decide where each class of value lives before choosing a mechanism. The home decides who can change the value, how the change is reviewed, how it rotates, and what happens when two copies disagree.

Platform configuration is pipeline-managed and can hold secrets, but a reviewer cannot see it in a pull request. A repository file is reviewable and portable, but it stays in Git history and must never hold a secret. A central secret store rotates properly and controls access, at the cost of a dependency every deployment must reach.

Any of these can be the right home for a given class. Two homes for the same value in one environment guarantee drift, because nothing reconciles them at deployment time.

## Connections

Most deployment failures that look like pipeline problems are connection problems. A solution imports successfully, but flows stay off, apps show missing data sources, or an agent can't call a tool because the target environment has no connection for the connection reference in the package. The pipeline moved definitions; it didn't create credentials, consent or sharing for the target environment.

| Term | What it is | Lives where | Travels in a solution? |
| --- | --- | --- | --- |
| **Connector** | The API wrapper that exposes operations for a service, such as SharePoint, Outlook, Dataverse or a custom connector | Platform and environment configuration | Connector definitions for custom connectors travel in their own solution; standard connectors don't |
| **Connection** | An authenticated binding between a user or identity and a connector, including consent, tokens, credentials or secrets | One environment only | No. Connections are environment-specific and aren't exported |
| **Connection reference** | A solution component with a logical name and connector ID that apps, flows and agents bind to instead of a hard-coded connection | Inside a solution, with environment-specific behaviour at deployment | Yes. The definition travels; each environment needs a target connection mapped to it |
| **Environment variable** | Key/value configuration such as a site URL, list name, endpoint or secret reference | Variable definition in the solution, value per environment | Definition travels; target value supplied at deployment |

A connection reference doesn't contain credentials, grant permissions, remove connector licensing, or make a flow secure. It's a pointer. Changing a connection only requires updating the reference rather than editing every action in every flow. Without a reference, an imported flow or app can keep a personal connection belonging to its author and fail or expose the wrong data in the target environment.

> [!IMPORTANT]
> **Create, authorise and share the target connection before deployment, then map it for that environment.** Deployment settings files and pipeline prompts can bind a connection reference to an existing connection; they don't create the connection, complete OAuth consent, share it with the process owner or make an unavailable service reachable.

### Prepare the target connection

Before the first import into each environment:

1. **Deploy the prerequisites.** A custom connector has to be there before anything can connect to it. Check that data policies allow the connector.
2. **Create the connection as the right identity.** Sign in as the account that should own it and complete consent. Many connectors need a person to do this, so put it in the runbook.
3. **Share it.** The process owner needs to use it, and so does anybody else who runs the app. An unshared connection can leave a flow switched off after a successful import.
4. **Record who renews it.** Use an account with an owner and a succession plan, not whoever happened to be free.
5. **Copy the right ID.** You want the ID of the connection from **Data > Connections**, not the ID of the connection reference record.
6. **Prove it can do the job.** Signing in isn't permission. Ask the receiving system whether this account can create the record you're about to send. That's the check Contoso [found out about on Monday](release-story.md#monday-morning).

### Common ways connections go wrong

- **Development connection ID copied to test or production.** The connection doesn't exist in the target or belongs to the wrong environment.
- **Connection exists but isn't shared.** Import may bind or validate differently depending on ownership; flows remain off or fail at runtime.
- **Wrong connector ID or duplicate connector names.** Two references for the same connector get swapped between sites, lists or tenants.
- **Custom connector imported after the consumer.** Azure can't resolve the connection reference during import; deploy the connector solution first.
- **Environment variable changed directly but flows still use the old value.** In Power Automate solution flows, direct environment-variable changes aren't picked up until the flow is saved or turned off and on again; prefer ALM import or re-publish affected flows.
- **Personal account owns the connection.** The flow works until the owning user leaves or consent expires; use owned service accounts or application identities and plan rotation.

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

## Validate before you import

Run a pre-deployment check that answers:

- Does every connection reference in the solution have a target connection ID and matching connector ID?
- Do those connections exist in the target environment and is the deployment identity or owning user allowed to use them?
- Is each connection shared with the process owner or identity that will run the flows, apps or agents?
- Are prerequisite custom connector solutions deployed and shared?
- Does every required environment variable have a target value, and do secret variables reference a secret in the target vault?
- Are DLP policies and target settings compatible with the connector?

Resolution should be predictable. The artefact supplies structure and defaults, the target overlay supplies values, and secrets supply sensitive values at runtime. An explicit target value overrides a solution default. Existing values change only when deployment supplies one, and omitting a key need not clear it. Missing placeholder variables fail unless a filter supplies a default. Ownership and security assignments are explicit steps, not inferred from packages.

### Follow one setting to the running flow

Suppose a solution defines `contoso_FinanceEndpoint`. Test supplies the address of the finance test system. Production must supply its own approved destination. Treat a missing entry as a failed prerequisite, an explicit blank as invalid for this required field and an old value left in the target as something to check, not a fallback. After deployment read the effective setting and send one controlled event. Record the schema name, source, target and match result without printing the endpoint or credentials.

## Secrets and evidence

**Separate definitions from values.** Keep schemas, defaults and names in source. Supply target URLs, connection IDs, application IDs and secrets from platform variable groups, environments or secret stores at deployment time. For sensitive variables, prefer Key Vault references in the target with least-privilege access over raw values in platform variables.

**Document manual prerequisites.** Record connections, consent, application users, process owners and other steps automation does not create, with an owner, rotation or expiry cadence and a recovery procedure. Authentication modes and credential lifecycle are covered in [Identities and access](deployment-identities.md).

**Record evidence without values.** Capture which settings and identities were applied where, and which settings template version was used, without writing secret values or unnecessary personal data into deployment records. A trail you can audit should not become a second copy of your secrets.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Enter values for each target](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/), or [read them from a repository file or Key Vault](https://alm4dataverse.github.io/stable/usage/environment-value-sources/). Values never go in `alm-config.psd1` or the build.

[Find and enter each target connection ID](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/). Use the ID of the connection, not of the connection reference record. Creating and sharing the connection stay with you.

## References and implementation resources

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, and sharing with users and flows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — variable types, default and current values, secret variables, and import behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, validation, and connection sharing.

## Related reading

- [Identities and access](deployment-identities.md): the accounts behind these connections.
- [Cloud flows](components/cloud-flows.md): what goes wrong when they run.
- [Custom connectors](components/custom-connectors.md): the extra steps they need.
