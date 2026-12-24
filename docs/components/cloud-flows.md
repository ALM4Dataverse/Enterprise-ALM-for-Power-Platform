---
description: "What cloud flows change about a Power Platform release: solution-aware flows, designer limits, ownership, stale values and duplicate or missing runs."
---

# Cloud flows

## What to know first

- Create flows inside a solution. Some that start outside can't be added later.
- Bind every action to a connection reference, never directly to a connection.
- A flow runs as its owner. Use a stable, licensed account, not a person who might leave.

## Solution-aware or not

- **Solution-aware flows** are created in a Dataverse solution or added to one. They use **connection references** instead of direct connections, support **environment variables**, have drafts and publishing, and can be exported and promoted through solutions. You can own any number of solution-aware flows.
- **Non-solution flows** live outside solutions and use direct **connections**. You can own a maximum of 600 of them, they're tied to personal or direct connections, and some of them can't be added to a solution later. They aren't suitable for controlled multi-environment delivery.

## Designer and format limits

- **Drafts and publishing are part of the flow lifecycle.** Solution-aware flows can be saved as drafts even when they contain errors, and published when ready. Export the version you intend to release, not an unfinished draft, and verify publishing and activation state in the target environment after import. Older non-solution flows behave differently, so don't assume the same draft semantics apply.
- **New designer coverage is incomplete.** As of Microsoft's current documentation, flows with these triggers can't yet be opened in the new designer: **When a flow is run from business process flow** (Dataverse connector), **Microsoft 365 Compliance connector triggers**, **When Power Pages calls a flow**, and the PowerApps v1 trigger (use PowerAppsV2 instead). Comments aren't supported in the new designer; use action notes for new flows. The **Perform a changeset request** action group isn't supported, and flows using older non-OpenAPI connection formats need recreating or the classic designer.
- **Solution flows using direct connections aren't supported in the new designer.** Export the flow in an unmanaged solution and re-import it to update it to use connection references, or replace the connection binding before moving to the new designer. Inspect old flows for direct connections before assuming they're ALM-ready.
- **Source format matters.** Microsoft supports modern flows only in its YAML solution format. If your tools export XML, as ALM4Dataverse does, take one of your own flows through export, build and import before you rely on that route.
- **Some flows can't be added to solutions.** Microsoft's solution overview lists known limitations; check before planning a wholesale migration of personal flows into a solution. Build new flows in the solution from the start where possible.

## In each target

- Changing an environment variable value directly in an environment doesn't update flows that are already running; the change is picked up only after the flow is saved or turned off and on again. Use ALM import or re-publish affected flows.
- The dynamic content selector can show environment variables unfiltered by data type, and if another browser window adds a variable, reopen the designer to refresh the list.
- Environment variables are configuration definitions, not a secrets manager. Use Key Vault-backed Secret variables for credentials and avoid embedding secrets in ordinary variable defaults.

If a flow owns child flows or depends on a shared connection, check that ownership and sharing survive the move. Flows can't be relied on to run under a disabled account just because the solution imported.

These don't travel with the flow:

- Connections, consent and credentials.
- Flow run history, analytics, test results and monitoring configuration in the source environment.
- Environment-specific trigger URLs, webhook endpoints, callback URLs or app links hard-coded into flow logic.
- Sharing and owner assignments. Confirm these separately in each environment.

HTTP-triggered flows deserve special care. Calling a flow's request URL from another app or integration creates an environment-specific URL and usually a secret; don't hard-code it in source or another solution. Use environment variables or secure configuration injected at deployment, and remember that moving a solution doesn't migrate external calling applications or stored webhook subscriptions.

Flows do real things on their first run. Point test at test mailboxes, test lists and test endpoints before you import anything that could switch one on.

## When the notification doesn't arrive

| Symptom | First check | Proof of repair |
| --- | --- | --- |
| No run | Activation, trigger filters and subscription | Trigger it with a fresh test record and find its run |
| Run under the wrong account | Owner, licence and connection identity | Confirm the expected identity in the destination audit trail |
| Failed connector action | Consent, sharing, policy and reference binding | Verify a receipt at the destination |
| Two messages | Duplicate active flows, repeated triggers or a retry after a timeout | Match the source record to exactly one delivery receipt |

Don't replay a failed run until you know whether the destination accepted the first request.

![Solution-aware cloud flow release showing definitions, connection references and environment variables in the solution, with connections, activation, ownership and monitoring applied per target](../assets/diagrams/cloud-flow-release-view.svg)

*Figure 1. The solution carries the flow definition and references; each environment supplies connections, activation and ownership, then verifies run behaviour.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Bind connections and set the process owner](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/). DEPLOY fails if a flow can't be turned on. It can't tell you whether the first real run will work.

## References and implementation resources

- [Overview of solution-aware flows](https://learn.microsoft.com/en-us/power-automate/overview-solution-flows) - prerequisites, creation and adding existing flows.
- [Drafts and versioning for solution-aware cloud flows](https://learn.microsoft.com/en-us/power-automate/drafts-versioning) - draft and published flow versions.
- [Use environment variables in Power Automate solution cloud flows](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables-power-automate) - supported usage and refresh limitations.

## Related reading

- [Settings, connections and secrets](../settings-and-secrets.md): prepare the connections.
- [The release that went wrong](../release-story.md): a flow that failed after a perfect deployment.
- [Governance and operations](../governance-and-operations.md#when-nothing-fails-but-nothing-arrives): notice when work stops.
