---
description: "What Dataverse for Teams means for enterprise ALM in 2026: deprecation timeline, limits, migration to Dataverse and how to retire legacy team environments."
---

# Dataverse for Teams environments in ALM

Dataverse for Teams was a lightweight Dataverse environment created from inside Microsoft Teams, tied one-to-one to a team and intended for quick apps, flows and agents shared within that team. It is now **deprecated**. For anyone responsible for enterprise delivery, Dataverse for Teams is no longer a platform to design around; it's an inventory and migration problem.

As of December 2026, Microsoft's published timeline is:

- **Creation ended:** 15 November 2026. You can no longer create new Dataverse for Teams environments from Teams, including when creating a first app, flow or agent or installing a Teams app.
- **Suspension:** 15 September 2027. Environments that haven't been upgraded to Dataverse are suspended and their apps, flows, agents and data are no longer available.
- **Decommission:** 30 October 2027. Environments that aren't upgraded are decommissioned and their apps, flows, agents and data are no longer available.

Microsoft says suspended environments can still be upgraded before the decommission date, but relying on that is not a delivery plan. Upgrade the environments you need before 15 September 2027 to avoid suspension, and before 30 October 2027 at the latest. The Dataverse for Teams environments that aren't upgraded are the only thing affected; other Teams assets such as teams, channels, chats, SharePoint sites and files remain.

## Why Teams environments didn't fit normal ALM

Dataverse for Teams provided a useful subset of Dataverse for low-ceremony team apps, but it wasn't a full ALM target:

- **One environment per team, tied to the team lifecycle.** The environment was bound to the Microsoft 365 group for the team. Deleting the team deleted its environment automatically; reset wasn't available by default and the team owner could delete the environment. That lifecycle doesn't map cleanly to separate development, test and production environments.
- **A reduced feature set.** Dataverse for Teams supports canvas apps, cloud flows and Copilot Studio agents within Teams, but not model-driven apps, AI Builder, code apps or desktop flows. Power Apps component framework (PCF) controls aren't supported. Custom connectors are supported only when the app or flow runs in the Teams context and the connector points at an Azure API Management endpoint. Dataverse for Teams also didn't provide direct API access, which blocks many standard automation, monitoring and ALM tools.
- **Capacity and governance limits.** Each environment has a separate 2 GB combined database and file pool (roughly 1 million rows depending on data shape) that doesn't transfer to the tenant's Dataverse capacity pool. At 80% usage users see a warning; at 100% existing apps keep working but new apps, agents, flows and tables can't be created. Many standard Dataverse features — advanced data types, Dataverse search, mobile offline, managed data lake, webhooks and some export/integration features — aren't available.
- **Team-scoped sharing isn't environment promotion.** Sharing inside a team and one-click deployment inside Teams isn't the same as a managed solution pipeline with separate dev, test and production targets, connection references, approvals and evidence.

Dataverse for Teams did support basic solution and Teams app sharing, including exporting and importing Teams customisations between teams through the Power Apps Teams app. That's useful for copying a working app between teams, not a substitute for controlled multi-environment ALM. Treat it as a low-ceremony sharing mechanism, not a release process.

## Understand the move to Dataverse

Upgrading a Dataverse for Teams environment to Dataverse is Microsoft's supported way to preserve its apps, flows, agents and data. The upgrade unlocks the full Dataverse feature set, including environments with standard types, more capacity options, governance controls and normal solution-based ALM. After upgrade, apps, flows and agents built on Dataverse can still be used in Microsoft Teams; Dataverse is not an alternative to Teams, it's the fuller platform underneath.

Plan the upgrade as a migration project, not a button press:

1. **Inventory.** In the Power Platform admin centre, list every environment with type **Microsoft Teams**. Record the associated team, owners, size, last activity, apps, flows, agents, custom connectors and business criticality. Add owners outside IT; teams often know about apps that the platform team has never seen.
2. **Classify.** With the team owners, decide which environments to upgrade and which to retire. An unused demonstration app is often better archived than migrated. For each upgrade candidate, identify the business owner, users, dependencies and the value of keeping it.
3. **Check capacity and licensing.** Ensure the tenant has enough Dataverse capacity for the environments you upgrade; the Teams pool doesn't transfer. Confirm users of the apps, flows and agents have the appropriate Power Apps, Power Automate or Copilot Studio licences for standard Dataverse. Budget time for licence queries before the deadline, not during cutover.
4. **Upgrade selected environments.** Follow Microsoft's upgrade process before the decommission deadline. Treat upgrades in waves so support can help users through the change. If you need to delay, remember the September 2027 suspension makes apps unavailable even before decommission.
5. **Apply standard environment governance.** After upgrade, put the environment into your normal environment groups, data policies, security groups and Managed Environments where licensing allows. Check the environment type, region, security group, owners and backups; those controls don't configure themselves.
6. **Communicate and train.** Tell app owners and makers where their apps and flows moved and where to build new work. New apps, flows and agents should be created in standard Dataverse environments and added to Teams where needed, not in new Dataverse for Teams environments (which can no longer be created).

## Modernise the upgraded apps for ALM

An upgraded environment may still contain apps, flows and agents built under the old low-ceremony habits. Use the upgrade as a chance to put them on a sustainable delivery path:

- **Move components into purposeful solutions.** Review what sits in the default solution and create custom solutions with a clear publisher and prefix. Canvas apps get their own source-control and deployment considerations — see [Power Apps canvas apps in ALM](power-apps-canvas.md).
- **Convert flows to solution-aware flows.** Solution-aware cloud flows use connection references and environment variables, draft/publish behaviour and solution transport. Check old flows for direct personal connections and unsupported legacy designer features — see [Power Automate cloud flows in ALM](power-automate-cloud-flows.md).
- **Review Copilot Studio agents.** Check the harness, non-solution-aware settings, channels and sharing — see [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md) and the [harness quirks](copilot-harness-quirks.md).
- **Rebuild the connections.** Create and share target connections and map connection references for each environment; development connections tied to a personal account won't survive as a production pattern. See [Connections and connection references in ALM](connections-and-connection-references.md).
- **Tighten sharing and ownership.** A team-scoped app may have been shared with everyone in the team by default. Review app sharing, security roles, flow owners, connector sharing and service accounts, and move critical flows to owned service identities.
- **Validate the data and user journeys.** Check record counts, attachments, lookups, owners, security and the key user journeys after upgrade. Test with real roles, not just with broad authoring access.
- **Plan the next deployment path.** Decide whether upgraded apps should follow ALM4Dataverse, the primary enterprise route this book implements, or a custom Azure DevOps pipeline or GitHub Actions workflow where a specific provider control is needed; don't simply recreate the old one-off release habit in a bigger environment. [Choose a route](choose-a-route.md) compares the options.

## If you still have an active Teams environment

Until an environment is upgraded, treat it as frozen legacy:

- Don't start new strategic apps or agents there; creation is ending, and the environment has a fixed decommission date.
- Keep the team owner and platform team aligned on the environment lifecycle; deleting the team deletes the environment.
- Export any customisations or copy apps between Teams only for short-term sharing; record what exists and who uses it.
- Monitor capacity, avoid hitting the 2 GB limit, and put a dated owner on the migration plan.
- Don't build a new ALM process around Dataverse for Teams or expect full Dataverse tools to connect to it. Upgrade it to Dataverse first, then apply normal environment and solution delivery controls.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for standard Dataverse environments. ALM4Dataverse doesn't upgrade Dataverse for Teams environments or use them as deployment targets; its solution path needs the normal Dataverse environment and API access that Dataverse for Teams limits. Upgrade an environment to Dataverse first, then add the upgraded solutions to `alm-config.psd1` and bring the apps, flows, agents and data into your standard repositories, connection mapping and deployment process. There is no Teams-specific target configuration. See [environment roles and topology](environment-topology.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match the ALM4Dataverse baseline for upgraded environments.
Neither provider can deploy into a Dataverse for Teams environment, and neither route
upgrades environments: the admin centre and Microsoft's documented upgrade process remain the
mechanism in every approach. See [Tools and building blocks](tools-and-building-blocks.md)
for the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure Pipelines provides scheduled and triggered jobs, templates, environments with
approvals and checks, variable groups and Key Vault-backed groups, service connections,
pipeline artefacts, retention and deployment history, while Power Platform Build Tools tasks
and the Power Platform CLI provide solution export, pack, import and deployment settings for
standard Dataverse environments after upgrade. Azure Pipelines can't target a Dataverse for
Teams environment because it lacks a full Dataverse database and API surface and is bound to
a team's Microsoft 365 group, so a service connection to one isn't a supported deployment
path. Matching ALM4Dataverse after upgrade would mean building and maintaining its configured
solution ordering, numbered build-once artefacts, manifests, target settings mapping, hooks,
configuration data, ordered deployment steps, evidence reporting and drift comparison. For
the migration itself, any inventory of Teams environment types, owners, capacity, last
activity and upgrade status, reminder reporting, backup and verification tracking or cleanup
of old pipeline identities tied to a team or retired environment would be custom automation
you build and own; it isn't part of the ALM4Dataverse baseline either.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, scheduled workflows, reusable workflows, composite
actions, rulesets and CODEOWNERS, environments with protection rules and reviewers depending
on plan, secrets and variables, OpenID Connect federation, workflow artifacts, Releases and
run history, while Microsoft's Power Platform Actions and the Power Platform CLI provide
solution export, pack, import and deployment settings for standard Dataverse environments.
GitHub Actions can't import solutions into a Dataverse for Teams environment because it can't
meet the platform and API requirements of a standard Dataverse target. Matching the
ALM4Dataverse baseline for upgraded environments would mean building and maintaining the
same configured solution ordering, immutable numbered artefacts and manifests, target
settings mapping, hooks, configuration data, drift comparison, plan-aware approvals and
evidence reporting. Teams-specific inventory, scheduled reminders, migration tracking and
credential cleanup would again be extensions you own; after upgrade, apps that stay in Teams
still need to be added to Teams as a channel app alongside the standard Dataverse solution
deployment, and that remains an environment step.

## References and implementation resources

- [About the Microsoft Dataverse for Teams environment](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment) - environment lifecycle, capacity limits, upgrade process and decommission guidance.
- [Important changes (deprecations) coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) - Dataverse for Teams timeline, suspension and decommission dates.
- [Dataverse for Teams vs. Dataverse](https://learn.microsoft.com/en-us/power-apps/teams/data-platform-compare) - table feature differences, environment lifecycle, capacity and upgrade.
- [Known issues and limitations for Dataverse for Teams](https://learn.microsoft.com/en-us/power-apps/teams/known-issues-limitations) - unsupported components, connectors, controls and platform limits.
- [Establish governance policies to manage Microsoft Dataverse for Teams environments](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/teams-environment-strategy) - inventory, classify, capacity/licensing, upgrade and communication steps.
- [Microsoft Dataverse for Teams overview](https://learn.microsoft.com/en-us/power-apps/teams/overview-data-platform) - original scope, capacity and upgrade capability.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Environment roles and topology](environment-topology.md)
- [Power Apps canvas apps in ALM](power-apps-canvas.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
- [Securing the release supply chain](release-supply-chain.md)
- [Governance and operations](governance-and-operations.md)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
