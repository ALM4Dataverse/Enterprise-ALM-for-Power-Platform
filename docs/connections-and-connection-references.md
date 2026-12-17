---
description: "How to manage Power Platform connections and connection references in ALM: author for deployment, create and share target connections, map settings and verify."
---

# Connections and connection references in ALM

Most deployment failures that look like pipeline problems are connection problems. A solution imports successfully, but flows stay off, apps show missing data sources, or an agent can't call a tool because the target environment has no connection for the connection reference in the package. The pipeline moved definitions; it didn't create credentials, consent or sharing for the target environment.

This page distinguishes connectors, connections and connection references, then gives the standard procedure every environment needs before deployment. Treat it as a release prerequisite, not something to repair after users report failures. The implementation tabs show how each enterprise route renders the settings file and imports the solution with it.

## Connector, connection and connection reference

| Term | What it is | Lives where | Travels in a solution? |
| --- | --- | --- | --- |
| **Connector** | The API wrapper that exposes operations for a service, such as SharePoint, Outlook, Dataverse or a custom connector | Platform and environment configuration | Connector definitions for custom connectors travel in their own solution; standard connectors don't |
| **Connection** | An authenticated binding between a user or identity and a connector, including consent, tokens, credentials or secrets | One environment only | No. Connections are environment-specific and aren't exported |
| **Connection reference** | A solution component with a logical name and connector ID that apps, flows and agents bind to instead of a hard-coded connection | Inside a solution, with environment-specific behaviour at deployment | Yes. The definition travels; each environment needs a target connection mapped to it |
| **Environment variable** | Key/value configuration such as a site URL, list name, endpoint or secret reference | Variable definition in the solution, value per environment | Definition travels; target value supplied at deployment |

A connection reference doesn't contain credentials, grant permissions, remove connector licensing, or make a flow secure. It's a pointer. Changing a connection only requires updating the reference rather than editing every action in every flow. Without a reference, an imported flow or app can keep a personal connection belonging to its author and fail or expose the wrong data in the target environment.

> [!IMPORTANT]
> **Create, authorise and share the target connection before deployment, then map it for that environment.** Deployment settings files and pipeline prompts can bind a connection reference to an existing connection; they don't create the connection, complete OAuth consent, share it with the process owner or make an unavailable service reachable.

## The standard procedure

### 1. Build the solution against connection references

Create solution-aware flows, canvas apps and agents inside a custom solution, with a custom publisher and prefix. Use connection references for every connector. Use environment variables for values that change between environments, with the Secret data type and Key Vault for secrets. Give each reference a meaningful name so `Projects SharePoint Site` and `HR SharePoint Site` aren't confused when both use the same connector.

Existing components need inspection. A flow or canvas app moved into a solution from outside may still bind directly to a connection; some canvas app data sources must be removed and re-added to use the connection reference. The new Power Automate designer notes that a solution flow using connections instead of connection references isn't supported; export it in an unmanaged solution and re-import to update it. Check dependencies before export and add missing flows, variables and environment variables to the solution.

Custom connectors are a special case. They belong in their own solution and must be deployed before the solution containing the connection references or agents that use them; see [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md).

### 2. Export the solution and generate a settings template

Export the managed solution from the build or a selected unmanaged source package according to your pipeline. Generate a deployment settings template from the exact solution package:

```text
pac solution create-settings --solution-zip <solution.zip> --settings-file <settings.json>
```

The template lists each connection reference (logical name and connector ID) and environment variable with empty target values. Keep keys in source control, not populated target values.

### 3. Prepare the target environment and create the connection

For every environment, before the import:

1. **Deploy prerequisite solutions first.** A custom connector solution must be imported, its sharing and role assignments configured, and its target host and auth environment variables saved. Environment groups, DLP policies and security roles must permit the connector and any endpoints the app or flow needs.
2. **Create the connection in the target environment.** Open the maker portal for that environment, go to **Data > Connections**, create a connection for the connector, sign in as the intended identity and complete consent. Where the connector supports service-principal authentication, use a dedicated application identity with least privilege; many OAuth connectors still require an interactive user sign-in, so record it as a manual prerequisite. Never reuse a development connection or copy its ID to production.
3. **Check ownership and sharing.** Make sure the connection is owned by the intended identity and shared with the people or service identities that need it: the connection reference owner, the licensed process owner who will run flows, app users if applicable, and the deployment identity where it validates or activates components. Import validates that the connection is usable by the connection reference owner; a connection that isn't shared or lacks consent may leave flows inactive even though import succeeded.
4. **Set renewal and ownership.** Record who owns the credential or application registration, how consent is renewed, and what happens when an employee leaves or a secret expires. Use a service account or application identity with an owner, not a personal account with no succession plan.

Connections can't generally be created, consented or shared by the solution import itself. Plan them as environment prerequisites or automate the subset your connector and organisation support.

### 4. Capture target values and render the deployment settings

Get the target connection ID from the connection's URL in **Data > Connections** (the ID is the GUID after the connector path, not the connection reference record ID or logical name). Capture target environment-variable values separately from CI environment configuration or a secret store. Keep both out of Git.

Fill the deployment settings for that environment. A minimal example with reserved placeholders looks like:

```json
{
  "ConnectionReferences": [
    {
      "LogicalName": "contoso_sharedsharepointonline_projects",
      "ConnectorId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
      "ConnectionId": "<target-connection-id>"
    }
  ],
  "EnvironmentVariables": [
    {
      "SchemaName": "contoso_ProjectsSiteUrl",
      "Value": "https://contoso.example.test/sites/uat"
    }
  ]
}
```

The `ConnectorId` must match the connector for that reference, and the `ConnectionId` must belong to the same environment and connector. A deployment settings file is plaintext: generate it from a keys template plus provider environment variables and secrets at deploy time, never commit populated files containing real IDs or secrets. Different environments need different settings files or rendered documents.

### 5. Validate before importing

Run a pre-deployment check that answers:

- Does every connection reference in the solution have a target connection ID and matching connector ID?
- Do those connections exist in the target environment and is the deployment identity or owning user allowed to use them?
- Is each connection shared with the process owner or identity that will run the flows, apps or agents?
- Are prerequisite custom connector solutions deployed and shared?
- Does every required environment variable have a target value, and do secret variables reference a secret in the target vault?
- Are DLP policies and target settings compatible with the connector?

For comparison, platform-native Power Platform Pipelines performs upfront connection and variable validation and lets administrators preconfigure connections; a custom pipeline should do equivalent checks before changing the target. Failing early is much cheaper than a half-imported solution with inactive flows.

### 6. Deploy with the settings file

Pass the rendered deployment settings with the solution import:

```text
pac solution import --path <solution.zip> --environment <target> --settings-file <settings.json> --publish-changes
```

With Power Platform Build Tools, use the Import Solution task with `UseDeploymentSettingsFile` and `DeploymentSettingsFile`; with Microsoft's GitHub Actions, use `use-deployment-settings-file` and `deployment-settings-file` in `import-solution@v1`. In a manual import, the wizard prompts you to map connections and supply variable values; a mapping prompt doesn't replace creating or sharing the connection. Interactive imports may not prompt for values that already exist in the environment or have defaults. If you are considering Power Platform Pipelines instead of one of the three implementation routes, note that stage-owner delegation has limitations with custom deployment settings files.

After import, confirm that connection references are bound to the intended connections and that dependent flows are switched on and published as required. Importing a solution doesn't prove that an external service is reachable or that consent hasn't expired.

### 7. Verify in the target and record evidence

Open the target environment and check each connection reference and environment variable value. Run a controlled smoke test for every connector: trigger the flow and inspect run history, open the app and perform one data operation, or invoke the agent tool and confirm the result against the actual record or service. Check that the connection owner is the intended service identity and that failure notifications reach someone who can act.

Record which target, solution version, connection references, connection IDs and environment variable values were applied. Evidence should identify the settings without copying secrets. If a connection has been shared with the wrong identity or points at a development service, correct it before handing over to users.

## Common ways connections go wrong

- **Development connection ID copied to test or production.** The connection doesn't exist in the target or belongs to the wrong environment.
- **Connection exists but isn't shared.** Import may bind or validate differently depending on ownership; flows remain off or fail at runtime.
- **Wrong connector ID or duplicate connector names.** Two references for the same connector get swapped between sites, lists or tenants.
- **Custom connector imported after the consumer.** Azure can't resolve the connection reference during import; deploy the connector solution first.
- **Environment variable changed directly but flows still use the old value.** In Power Automate solution flows, direct environment-variable changes aren't picked up until the flow is saved or turned off and on again; prefer ALM import or re-publish affected flows.
- **Personal account owns the connection.** The flow works until the owning user leaves or consent expires; use owned service accounts or application identities and plan rotation.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

    Guided setup discovers connection references and environment variables in the selected solutions and accepts target values per environment. Deployment validates resolved settings and the target identity before changing the environment, applies connection references during solution import, and records what was applied without writing secret values.

    ALM4Dataverse doesn't create connections, complete consent, share connections or rotate credentials for you. Make target connections and sharing an explicit environment prerequisite, and use provider permission controls on deployment identities. See [settings, values and secrets](settings-and-secrets.md), [deployment settings, connections and identities](deployment-settings.md), [configuration settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Create and share the target connection in the target environment before deployment; pipeline code can't consent or share it. Render a deployment settings file in the deployment job from the environment's variable group and Key Vault-backed secrets, passing the connection ID, site URL and output path as environment variables and failing when one is empty.

    ```powershell
    $settings = @{
        ConnectionReferences = @(
            @{
                LogicalName = 'contoso_sharedsharepointonline_projects'
                ConnectorId = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
                ConnectionId = $env:CONTOSO_PROJECTS_CONNECTION_ID
            }
        )
        EnvironmentVariables = @(
            @{ SchemaName = 'contoso_ProjectsSiteUrl'; Value = $env:CONTOSO_PROJECTS_SITE_URL }
        )
    } | ConvertTo-Json -Depth 6
    $settings | Set-Content -Path $env:SETTINGS_PATH -Encoding utf8
    ```

    Then deploy with `PowerPlatformImportSolution@2`, `UseDeploymentSettingsFile: true` and `DeploymentSettingsFile: $(Build.ArtifactStagingDirectory)/settings.json`, then run `PowerPlatformPublishCustomizations@2` afterwards. Validate that every connection ID resolves in the target and is shared with the process owner before import; fail the job early if a variable is missing.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline).

    Create and share the target connection first, then store its ID as a GitHub environment variable and generate the deployment settings file in the deployment job. Keep the template in source control and get connection IDs from **Data > Connections** in the target environment, not from the connection reference record. Pass environment values through `env` rather than interpolating them directly into a PowerShell script, and fail when a required value is empty.

    ```yaml
    - name: Render deployment settings
      shell: pwsh
      env:
        CONNECTION_ID: ${{ vars.PROJECTS_CONNECTION_ID }}
        SITE_URL: ${{ vars.PROJECTS_SITE_URL }}
      run: |
        if ([string]::IsNullOrWhiteSpace($env:CONNECTION_ID) -or [string]::IsNullOrWhiteSpace($env:SITE_URL)) {
          throw 'PROJECTS_CONNECTION_ID and PROJECTS_SITE_URL must be set for this environment.'
        }
        $settings = @{
          ConnectionReferences = @(@{
            LogicalName = 'contoso_sharedsharepointonline_projects'
            ConnectorId = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
            ConnectionId = $env:CONNECTION_ID
          })
          EnvironmentVariables = @(@{
            SchemaName = 'contoso_ProjectsSiteUrl'
            Value = $env:SITE_URL
          })
        } | ConvertTo-Json -Depth 6
        $settings | Set-Content release/settings.json -Encoding utf8
    - uses: microsoft/powerplatform-actions/import-solution@v1
      with:
        environment-url: ${{ vars.POWERPLATFORM_URL }}
        app-id: ${{ secrets.PP_APP_ID }}
        client-secret: ${{ secrets.PP_CLIENT_SECRET }}
        tenant-id: ${{ secrets.PP_TENANT_ID }}
        solution-file: release/solution.zip
        use-deployment-settings-file: true
        deployment-settings-file: release/settings.json
        publish-changes: true
    ```

    Never expose the rendered settings file as an uploaded artefact or log it; it contains target identifiers and may contain secret references.

## References and implementation resources

- [Connection references overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — connection references, connections, sharing and binding behaviour.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings JSON, `pac solution create-settings`, obtaining target IDs and Build Tools import.
- [Use environment variables in Power Platform solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) — definitions, values, secret variables and import behaviour.
- [Import, update and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — interactive import prompts and connection mapping.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, import, settings files and related commands.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — `UseDeploymentSettingsFile` and import task inputs.
- [Create custom connectors in solutions](https://learn.microsoft.com/en-us/connectors/custom-connectors/customconnectorssolutions) — custom connector dependency order, sharing and role assignments.

## Related reading

- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Power Apps canvas apps in ALM](power-apps-canvas.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Glossary](glossary.md)
- [Configuration settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/)
- [Dataverse environment values](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
