---
description: "Feature flags in Power Platform ALM: separate deployment from release, choose a mechanism, test both paths, expire flags, and plan rollback honestly."
---

# Feature flags in Power Platform ALM

A feature flag buys you one thing: the ability to deploy code that is present but inactive, and activate behaviour later, for the right audience, without another deployment. That decoupling is powerful precisely because deployment and release carry different risks. Deployment risk is technical — does the package install, do settings resolve, does the old path still work? Release risk is human — are users trained, migrated, communicated with, ready? Conflating them forces every release to wait for the slowest of the two, or ships unfinished behaviour because the pipeline made it easy.

A flag is not a substitute for testing, approval or a recovery plan, and it cannot roll back schema or data. Treat it as a small temporary product with an owner, an audience rule, both paths tested, and a removal date. This chapter covers the mechanisms available in Power Platform and the discipline that keeps flags from becoming permanent, unaudited configuration. For the cadence that decides when builds ship at all, see [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md).

## Use feature flags to separate deploy from release

Feature flags let you deploy code that is present but inactive, then turn behaviour on for the right audience at the right time. They're valuable when business readiness, training, migration or phased rollout shouldn't block a release, or when you want an emergency off switch for new behaviour. They are not a substitute for testing, and they don't make bad code safe.

Power Platform doesn't provide one universal runtime feature-flag service across canvas apps, model-driven apps, flows and agents. Choose an implementation that matches the components and the change:

| Mechanism | Good for | Boundaries |
| --- | --- | --- |
| Environment variables and deployment settings | Target URLs, endpoints, connection values and deployment rings where each environment is the stage | Resolved at deployment or component start, not a live per-user switch after deployment; values still need validating |
| Dataverse configuration table | Runtime flags shared by apps, model-driven forms, flows and agents, with rows per environment, audience, team or user | You own schema, cache/refresh, access control, audit, validation and cleanup; reads must handle cache latency and failure safely |
| External feature management service (for example Azure App Configuration) | Central flags across several apps and services, targeted rollout, audit and change history | Adds a dependency, identity, network path and cost; apps, flows and connectors must call it and handle outages |
| Component-level config or custom switches | A single app or flow with a simple on/off need | Duplicates logic, drifts between components and becomes hard to audit if overused |

A Dataverse configuration table is often the most natural fit for a Power Platform-only solution: users with the right role can maintain flag rows in the environment, and apps and flows can read them. If you take that route, treat the table as production configuration data. Restrict write access, enable auditing or change history, record who changed a flag and why, and validate values before they affect users. Cache flag values in the app or flow only with a deliberate refresh strategy; a stale cache can keep a disabled feature alive or hide an emergency off switch.

### Design flags that can be retired

Every flag adds branching paths, test combinations and explanation debt. Treat a flag as a small temporary product with a lifecycle:

- **One owner, one purpose and a default.** Name the flag for the behaviour or audience, not the ticket. State what the default is if the flag can't be read. For a new risky feature, the safe default is usually off; for an operational kill switch, document what off means and how users are affected.
- **Decide the audience before you build it.** An environment-wide flag is enough for many releases. Per-user, per-team, region or percentage rollouts need a deterministic rule that doesn't change on every read, and personal data or sensitive segments shouldn't sit in a flag table. Keep audience rules simple enough to explain to support staff.
- **Test both sides.** Exercise enabled and disabled paths in unit, integration and UAT checks where both are reachable. Don't ship a flag whose off path has never been run in the target environment.
- **Keep flags independent of schema and data.** A flag can switch new behaviour off, but it can't roll back a column, table change or data migration. Make schema changes additive and backward-compatible for at least one release, and avoid removing old columns while older apps or flows may still read them.
- **Change flags through a controlled path.** In production, turning a flag on or off is an operational change. Use an approved admin path, a change record or an audited deployment/config step rather than letting anyone edit a production row ad hoc. Keep an audit trail of who flipped what and when.
- **Set an expiry and remove it.** Record a removal date or release number. When the feature is fully adopted, delete the flag and the dead branch. Flags that live for years become permanent config, confuse new developers and make emergency decisions harder.

### Rollout patterns that work well

- **Deploy dark, then enable by ring.** Deploy a build with the flag off, verify the deployment and the disabled path, then enable it for internal users or a pilot audience before wider rollout. Watch errors, support tickets and business measures during each step.
- **Use flags for phases, not as your only gate.** A flag doesn't replace testing, UAT, approvals or a recovery plan. It gives you a safer way to expose tested behaviour gradually and to stop it if something goes wrong.
- **Keep operational kill switches separate from release flags.** A long-lived switch that disables an integration or expensive process is an operational control and needs an owner, documentation and regular testing. Don't mix it with rollout flags that are meant to be removed.
- **Plan the rollback story.** Turning a flag off stops the new behaviour, but it doesn't undo records created, emails sent or data migrated while it was on. Decide how those side effects are handled, and keep forward-fix and environment recovery options ready.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse doesn't evaluate flags at runtime, roll out percentages or retire them for you. What it does is carry flag *values* like other target configuration: environment variables and declarative configuration data deploy per environment with the build, and a production flag change made as its own controlled deployment leaves approval and deployment evidence showing who changed what. If flags live in a Dataverse configuration table, package their definitions like other configuration data, restrict write access, enable auditing, and treat production flips as operational changes with a record. See [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) and [Environment-specific settings, connections, and secrets](settings-and-secrets.md).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Neither provider supplies a Power Platform feature-flag service; the comparison is about recording and controlling flag state around either route.

### Custom Azure DevOps pipeline

Azure Pipelines provides schedules, stages, environment gates and variable groups, and Power Platform Build Tools provides data import for configuration updates. To match the baseline you'd build and maintain the flag discipline around them: per-environment flag values recorded with each deployment, an approved path for production flips with audit, a tested emergency-disable route, expiry reminders tied to releases, and consistent evidence across repositories. The flag mechanism itself — table, environment variables or external service — is your design choice in both routes.

### Custom GitHub Actions workflow

GitHub Actions provides scheduled and manual workflows, environment protection and deployment records, and Power Platform actions for configuration data. Matching the baseline means the same surrounding controls: flag state committed to the deployment record, controlled production changes rather than ad-hoc edits, emergency disable rehearsed, and retirement owned. Scheduled workflows can be delayed or disabled after inactivity, so they cannot be the only safety control for time-based flag expiry or rollback.

## References and implementation resources

- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment-time configuration that can carry environment-wide flag values.
- [Feature management in Azure App Configuration](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) - a feature-flag service pattern for external, auditable runtime switches.
- [Power Platform release plans](https://learn.microsoft.com/en-us/power-platform/release-plan/) - platform timing that flag schedules must respect.

## Related reading

- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

