---
description: "How to manage Power Automate cloud flows in enterprise ALM: solution-aware flows, connection references, environment variables, drafts, sharing and deployment."
---

# Power Automate cloud flows in ALM

Power Automate cloud flows are often the connective tissue of a Power Platform solution: approvals, integrations, scheduled jobs, child flows and processes triggered by Dataverse, SharePoint or a custom connector. Treat them as application components, not personal automations, and they become predictable to release. Leave them as non-solution flows and delivery depends on somebody remembering which connections, owners and environment values belong where.

This page covers cloud flows. Desktop flows and RPA have a separate [desktop flows and RPA guide](artifacts/desktop-flows-rpa.md); connection creation and mapping have a dedicated [connections and connection references guide](connections-and-connection-references.md). The implementation tabs show how each enterprise route promotes flows with target settings and verifies activation and ownership.

## Solution-aware flows versus non-solution flows

Microsoft draws a hard line between solution-aware cloud flows and non-solution cloud flows:

- **Solution-aware flows** are created in a Dataverse solution or added to one. They use **connection references** instead of direct connections, support **environment variables**, have drafts and publishing, and can be exported and promoted through solutions. You can own any number of solution-aware flows.
- **Non-solution flows** live outside solutions and use direct **connections**. You can own a maximum of 600 of them, they're tied to personal or direct connections, and some of them can't be added to a solution later. They aren't suitable for controlled multi-environment delivery.

When creating a new flow, the simplest reliable path is to open the solution first and choose **New > Automation > Cloud flow**. Existing non-solution flows can sometimes be added through **Add existing > Automation > Cloud flow**, but check dependencies and designer support. Moving a flow into a solution doesn't automatically fix every legacy connection or designer limitation.

Solution-aware flows require Dataverse and an environment version of 9.1.0.267 or later. That fits most modern environments; if you're inheriting an old environment, check the version before promising a flow promotion path.

## Latest designer and lifecycle quirks

Power Automate is modernising its designer and draft/publish behaviour. Several current quirks matter to ALM:

- **Drafts and publishing are part of the flow lifecycle.** Solution-aware flows can be saved as drafts even when they contain errors, and published when ready. Export the version you intend to release, not an unfinished draft, and verify publishing and activation state in the target environment after import. Older non-solution flows behave differently, so don't assume the same draft semantics apply.
- **New designer coverage is incomplete.** As of Microsoft's current documentation, flows with these triggers can't yet be opened in the new designer: **When a flow is run from business process flow** (Dataverse connector), **Microsoft 365 Compliance connector triggers**, **When Power Pages calls a flow**, and the PowerApps v1 trigger (use PowerAppsV2 instead). Comments aren't supported in the new designer; use action notes for new flows. The **Perform a changeset request** action group isn't supported. Flows using older non-OpenAPI connection formats need recreating or the classic designer.
- **Solution flows using direct connections aren't supported in the new designer.** Export the flow in an unmanaged solution and re-import it to update it to use connection references, or replace the connection binding before moving to the new designer. Inspect old flows for direct connections before assuming they're ALM-ready.
- **Some flows can't be added to solutions.** Microsoft's solution overview lists known limitations; check before planning a wholesale migration of personal flows into a solution. Build new flows in the solution from the start where possible.

## Connections, environment variables and ownership

Solution-aware flows bind connector actions to connection references. Do not edit a connection inside a flow action when you can change the connection reference mapping; the reference is what lets development, test and production use different connections without touching flow logic. Parent and child flows should generally stay in one solution because they can share the same connection reference.

The standard release procedure applies: create and share the target connection before deployment, capture its ID per environment, generate a deployment settings file, fill the target connection reference mappings and environment variable values, and validate before import. See [Connections and connection references in ALM](connections-and-connection-references.md).

Environment variables in solution-aware cloud flows work in triggers and actions for all variable types, but there are operational quirks:

- Changing an environment variable value directly in an environment doesn't update flows that are already running; the change is picked up only after the flow is saved or turned off and on again. Use ALM import or re-publish affected flows.
- The dynamic content selector can show environment variables unfiltered by data type, and if another browser tab adds a variable, reopen the designer to refresh the list.
- Environment variables are configuration definitions, not a secrets manager. Use Key Vault-backed Secret variables for credentials and avoid embedding secrets in ordinary variable defaults.

Flow ownership is environment-specific and affects delivery. A flow needs a licensed process owner with access to the data and connections it uses. On deployment, make sure the process owner is a stable service account or named team identity rather than an individual who may leave or lose the licence. If a flow owns child flows or depends on a shared connection, check that ownership and sharing survive the move. Flows can't be relied on to run under a disabled account just because the solution imported.

## What moves with a flow solution

A flow solution should carry everything the flow needs to work:

- The cloud flow definitions, including solution-aware drafts and published versions you intend to promote.
- Child flows or referenced flows kept in the same solution where practical.
- Connection references and environment variables, with environment-specific values supplied per target.
- Custom connector solutions deployed first if the flow uses custom connectors.
- Any Dataverse tables, environment variables or other solution components the flow depends on; use **Add required objects** or solution dependencies where necessary.

What doesn't travel:

- Connections, consent and credentials.
- Flow run history, analytics, test results and monitoring configuration in the source environment.
- Environment-specific trigger URLs, webhook endpoints, callback URLs or app links hard-coded into flow logic.
- Sharing and owner assignments. Confirm these separately in each environment.

HTTP-triggered flows deserve special care. Calling a flow's request URL from another app or integration creates an environment-specific URL and usually a secret; don't hard-code it in source or another solution. Use environment variables or secure configuration injected at deployment, and remember that moving a solution doesn't migrate external callers or stored webhook subscriptions.

## Testing and deployment

Flows can cause real side effects on their first run: sending emails, posting to SharePoint, updating finance records or calling paid APIs. Test safely:

1. **Validate in the development environment.** Use the flow checker and Solution Checker where applicable; check missing connections, invalid expressions, disabled steps, deprecated actions and unsupported designer features.
2. **Use test connections and data.** Point test and validation environments at test mailboxes, sites, lists, tables and API endpoints. Never let a validation import activate a flow that emails real customers.
3. **Run controlled test cases.** Trigger the flow with representative inputs, inspect run history and confirm the actual record or external system changed as expected. Test failure paths, retries and approval actions.
4. **Deploy the managed solution** with target connection references and environment variables rendered for the environment. Confirm the flow is on, its owner is the correct licensed identity, and its connections are shared and consented.
5. **Smoke test in the target.** Trigger the flow once, check run history and verify the record or message. Watch for flows left in draft or off after import, and check that environment variables took the target values.

Remember the evaluation gap: a successful import or a green flow checker doesn't prove a scheduled or event-triggered flow will work at 2 a.m. or handle a real payload. Add target smoke tests and meaningful alerts.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for solution export, build and deployment order. Cloud flows travel inside the configured solutions; list any custom connector solution before flow solutions that use them. Deployment applies target connections, environment values, process ownership and activation after import. Set the process-owner service account through `DataverseServiceAccountUpn`, or a per-solution `serviceAccountUpnConfigKey`; it must be a licensed Dataverse user with access to the flow's data and connections.

    ALM4Dataverse doesn't create or share connections, complete consent, author flow logic, run flow tests, manage drafts or monitor run history and alerts. Connections remain an environment prerequisite, and a target smoke test remains part of the release. See [connections and connection references](connections-and-connection-references.md), [deployment settings](deployment-settings.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline) for build, deployment settings and promotion stages. Keep cloud flows solution-aware and deploy custom connector solutions first; legacy flows using direct connections need fixing before promotion. In the deployment settings file, map target connection references and environment variables, then verify after import that each flow is on and owned by its intended licensed process owner.

    Changing an environment variable value outside ALM isn't picked up by running flows until the flow is saved or turned off and on, so prefer redeploying the solution. Add a smoke test that triggers each flow and checks run history; a successful import doesn't prove that a scheduled or event trigger works.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](implementation-setup.md#custom-github-actions-workflow-baseline) for solution workflows, environment values and deployment settings. Put cloud flows in solution-aware form with connection references instead of direct connections, use environment variables with Key Vault-backed Secret variables for target values, and deploy custom connector solutions first.

    After import, confirm the flow is enabled, the process owner is the right licensed identity and connections are shared and consented. Trigger each flow once with safe test data and inspect run history. Changing an environment variable directly doesn't refresh running flows until they are saved or re-enabled, so redeploy or re-publish as part of the release.

## References and implementation resources

- [Understand the benefits of solution-aware cloud flows](https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/understand-benefits-solution-aware-flows) - connections versus connection references, environment variables and ownership limits.
- [Overview of solution-aware flows](https://learn.microsoft.com/en-us/power-automate/overview-solution-flows) and [Create a cloud flow in a solution](https://learn.microsoft.com/en-us/power-automate/create-flow-solution) - prerequisites, creation and adding existing flows.
- [Explore the cloud flows designer](https://learn.microsoft.com/en-us/power-automate/flows-designer) - current designer limitations, drafts and publishing, unsupported triggers and action groups.
- [Drafts and versioning for solution-aware cloud flows](https://learn.microsoft.com/en-us/power-automate/drafts-versioning) - draft and published flow versions.
- [Use environment variables in Power Automate solution cloud flows](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables-power-automate) - supported usage and refresh limitations.
- [Work with cloud flows using code](https://learn.microsoft.com/en-us/power-automate/manage-flows-with-code) and [Limits of automated, scheduled, and instant flows](https://learn.microsoft.com/en-us/power-automate/limits-and-config) - programmatic management and ownership limits.
- [Connections and connection references in ALM](connections-and-connection-references.md) - target connection procedure and deployment settings.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - settings files and import options.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for automated flow solution build and deployment.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Power Automate desktop flows and RPA in ALM](artifacts/desktop-flows-rpa.md)
- [Power Apps canvas apps in ALM](power-apps-canvas.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
