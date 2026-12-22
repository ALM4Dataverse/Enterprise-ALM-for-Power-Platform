---
description: "Feature flags in Power Platform ALM: separate deployment from release, choose a mechanism, test both paths, expire flags, and plan rollback honestly."
---

# Feature flags in Power Platform ALM

A feature flag buys you one thing: the ability to deploy code that is present but inactive, and activate behaviour later, for the right audience, without another deployment. That decoupling is powerful precisely because deployment and release carry different risks.

Deployment risk is technical — does the package install, do settings resolve, does the old path still work? Release risk is human — are users trained, migrated, communicated with, ready? Conflating them forces every release to wait for the slowest of the two, or ships unfinished behaviour because the pipeline made it easy.

A flag is not a substitute for testing, approval or a recovery plan, and it cannot roll back schema or data. Treat it as a small temporary product with an owner, an audience rule, both paths tested, and a removal date.

The mechanisms below run from Power Platform configuration to external flag services; the cadence that decides when builds ship at all is in [Release cadence, trains and hotfixes](release-cadence-and-feature-flags.md).

## Use feature flags to separate deploy from release

Feature flags let you deploy code that is present but inactive, then turn behaviour on for the right audience at the right time. They help when business readiness, training, migration or phased rollout shouldn't block a release, or when you want an emergency off switch for new behaviour.

Power Platform doesn't provide one universal runtime feature-flag service across canvas apps, model-driven apps, flows and agents. Choose an implementation that matches the components and the change:

| Mechanism | Good for | Boundaries |
| --- | --- | --- |
| Environment variables and deployment settings | Target URLs, endpoints, connection values and deployment rings where each environment is the stage | Resolved at deployment or component start, not a live per-user switch after deployment; values still need validating |
| Dataverse configuration table | Runtime flags shared by apps, model-driven forms, flows and agents, with rows per environment, audience, team or user | You own schema, cache/refresh, access control, audit, validation and cleanup; reads must handle cache latency and failure safely |
| External feature management service (for example Azure App Configuration) | Central flags across several apps and services, targeted rollout, audit and change history | Adds a dependency, identity, network path and cost; apps, flows and connectors must call it and handle outages |
| Component-level config or custom switches | A single app or flow with a simple on/off need | Duplicates logic, drifts between components and becomes hard to audit if overused |

A Dataverse configuration table is often the most natural fit for a Power Platform-only solution: users with the right role can maintain flag rows in the environment, and apps and flows can read them. Treat the table as production configuration data. Restrict write access, enable auditing or change history, record who changed a flag and why, and validate values before they affect users.

Cache flag values in the app or flow only with a deliberate refresh strategy; a stale cache can keep a disabled feature alive or hide an emergency off switch.

### Design flags that can be retired

Every flag adds branching paths, test combinations and explanation debt. Treat a flag as a small temporary product with a lifecycle:

- **One owner, one purpose and a default.** Name the flag for the behaviour or audience, not the ticket. State what the default is if the flag can't be read. For a new risky feature, the safe default is usually off; for an operational kill switch, document what off means and how users are affected.
- **Decide the audience before you build it.** An environment-wide flag is enough for many releases. Per-user, per-team, region or percentage rollouts need a deterministic rule that doesn't change on every read, and personal data or sensitive segments shouldn't sit in a flag table. Keep audience rules simple enough to explain to support staff.
- **Test both sides.** Exercise enabled and disabled paths in unit, integration and UAT checks where both are reachable. Don't ship a flag whose off path has never been run in the target environment.
- **Keep flags independent of schema and data.** A flag can switch new behaviour off, but it can't roll back a column, table change or data migration. Make schema changes additive and backward-compatible for at least one release, and avoid removing old columns while older apps or flows may still read them.
- **Change flags through a controlled path.** In production, turning a flag on or off is an operational change. Use an approved admin path, a change record or an audited deployment/config step rather than letting anyone edit a production row ad hoc. Keep an audit trail of who flipped what and when.
- **Set an expiry and remove it.** Record a removal date or release number. When the feature is fully adopted, delete the flag and the dead branch. Flags that live for years become permanent config, confuse new developers and make emergency decisions harder.

Try switching the feature off while the app is open. Compare the stored value with the behaviour of an existing session, a fresh session and the next flow run. Record how long each takes to change and whether a restart is needed. If the release skips an unchanged solution, verify that the separate setting update ran. A switch that takes an hour to take effect can't meet a five-minute emergency target.

### Rollout patterns that work well

- **Deploy dark, then enable by ring.** Deploy a build with the flag off, verify the deployment and the disabled path, then enable it for internal users or a pilot audience before wider rollout. Watch errors, support tickets and business measures during each step.
- **Use flags for phases, not as your only gate.** A flag doesn't replace testing, UAT, approvals or a recovery plan. It gives you a safer way to expose tested behaviour gradually and to stop it if something goes wrong.
- **Keep operational kill switches separate from release flags.** A long-lived switch that disables an integration or expensive process is an operational control and needs an owner, documentation and regular testing. Don't mix it with rollout flags that are meant to be removed.
- **Plan the rollback story.** Turning a flag off stops the new behaviour, but it doesn't undo records created, emails sent or data migrated while it was on. Decide how those side effects are handled, and keep forward-fix and environment recovery options ready.

![Feature flag lifecycle from reviewed source through one built artefact, staged exposure by ring, monitoring and retirement of the flag](assets/diagrams/feature-flag-rollout.svg)

*Figure 1. Flags separate deployment from exposure: the same build reaches every target, then controlled enablement by audience decides who sees the behaviour.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives you controlled feature toggles through target configuration rather than a runtime flag service. At DEPLOY it applies each flag's environment-variable value per target, or carries it as configuration data with its own rows, and packages definitions through `data` in `alm-config.psd1`. A production flip then lands as a controlled, evidenced deployment.

To configure this, set each flag's value in guided setup's environment-values editor (or in `alm-config.psd1`), or add its rows under `data` during guided setup. ALM4Dataverse evaluates no percentages, audits no flips and retires nothing for you: ownership, both-path testing, expiry dates and the emergency-off path stay yours. For more information see [environment value sources](https://alm4dataverse.github.io/stable/usage/environment-value-sources/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Use an Azure DevOps variable group or GitHub environment variable as the input to an authorised settings job. Validate the value against the permitted choices and reject an absent required flag. Pass it as data rather than interpolating the value into script source.

If you change a flag without a new package, use a separately reviewed configuration operation. Record who requested it, the old and new effective values and the time the behaviour changed. Don't rely on a solution import that might be skipped.

## References and implementation resources

- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment-time configuration that can carry environment-wide flag values.
- [Feature management in Azure App Configuration](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) - a feature-flag service pattern for external, auditable runtime switches.
- [Power Platform release plans](https://learn.microsoft.com/en-us/power-platform/release-plan/) - platform timing that flag schedules must respect.

## Related reading

- [Environment-specific settings, values and secrets](settings-and-secrets.md)
- [Release cadence, trains and hotfixes](release-cadence-and-feature-flags.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
