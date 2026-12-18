---
description: "How to choose a sustainable release cadence, run release trains and use feature flags safely in enterprise Power Platform ALM without hiding deployment risk."
---

# Release cadence, release trains and feature flags

Building a release and releasing a change are not the same event. You can deploy new code to production every day and still keep a feature switched off until the business is ready. Or you can batch changes onto a predictable release train and deploy them together. Both are valid delivery models, but they solve different problems. A team that confuses them ends up either shipping unfinished features because deployment was easy, or holding up urgent fixes because the train wasn't due for a fortnight.

This page covers the choices around release cadence, how release trains work when batching suits your team, and how feature flags decouple deployment from release in Power Platform apps, flows and agents. The implementation and comparison sections later show how ALM4Dataverse, the book's primary enterprise implementation route, applies these controls, and what custom Azure DevOps pipelines or GitHub Actions workflows would have to extend to match them. The aim is deliberate release control, not ceremony.

## Choose a cadence you can sustain

Release cadence is how often changes reach an environment, especially production. There's no universally correct rhythm, and copying another team's fortnightly train won't make your releases safer. Work out what your constraints actually are:

- **Change volume and risk.** A small internal app with one team may carry continuous small releases. A finance or case-management platform with many integrations, data migrations and regulatory checks may need more structured windows.
- **Test and acceptance capacity.** UAT and business sign-off are often the bottleneck, not deployment. A cadence the testers can't absorb becomes a backlog of half-tested builds.
- **Support and recovery capacity.** Releases need people available to watch them, answer questions and fix problems. Deploying late on a Friday because the pipeline finished is a scheduling decision, not a delivery outcome.
- **Environment availability.** Shared test and UAT environments, validation targets and desktop test machines impose limits. Serialise shared use or give streams separate targets.
- **Platform and dependency timing.** Microsoft service updates, connector/provider changes, Azure resources, third-party services and Dynamics 365 apps may change outside your release. Monitor platform release plans and test major updates in a non-production environment before they reach production.
- **Team workflow.** Trunk-based development with short-lived branches favours frequent small releases. Feature branches with isolated environments can integrate on a regular cadence; the longer branches live, the more integration and testing a train has to absorb.

Whatever you choose, make it predictable and write it down: when work must be ready, when the test window closes, when approvals are needed and who can call an off-cycle release. Predictability matters more than frequency.

## Run release trains deliberately

A release train groups changes into a scheduled release: work that misses the cutoff waits for the next train. It fits teams that benefit from batching — shared UAT cycles, coordinated business communications, several dependent apps releasing together, or controlled change windows — or where the cost of frequent production change outweighs the cost of waiting.

A healthy train has a small, explicit process:

1. **Admission.** Changes join the train only when they meet the entry criteria: reviewed source, a passing build, required tests, environment-specific settings and deployment evidence. Don't let unreviewed or untested changes ride along because the train leaves tomorrow.
2. **Cutoff and freeze.** At the cutoff, the candidate build is fixed. Changes after that are either excluded or handled as a documented exception with a new build and re-test. The train deploys one identified build, not whatever happens to be on a branch.
3. **Integration and acceptance.** Run the candidate through validation, test and UAT in the target-like environments. Check shared dependencies, data migrations, feature flag states and operational readiness alongside functional tests.
4. **Go/no-go.** Review evidence, known defects, rollback or forward-fix plans, support cover and communications. If it isn't ready, delaying the train or dropping a change is cheaper than a risky release.
5. **Deploy and observe.** Deploy the approved build with the same target settings and env-specific configuration used in rehearsal, then watch smoke tests, monitoring and support channels during a defined hypercare period.
6. **Close the loop.** Record what shipped, what was deferred, any exceptions and lessons for the next train. Update release notes and notify users.

Release trains can hide risk if they become too large: six months of changes is hard to test, hard to roll back and likely to be postponed as a whole. Keep batches small, open the train often enough that waiting isn't painful, and keep an explicit emergency path for hotfixes. A hotfix doesn't mean bypassing review, testing or approval; it means a narrower change, expedited review and explicit acceptance of the reduced scope. If a change is urgent often enough that it always jumps the train, the cadence may be wrong.

Don't use long-lived `dev`, `test` and `prod` branches to represent train stages. Keep source on trunk or short-lived branches, build once from the merged commit, and promote that build through environments. Tags and release records identify the train; environment branches create false merge conflicts and make production's source ambiguous.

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

## Scaling release controls across repositories

A cadence or freeze is only dependable if every application follows it through the same controlled path. When each application repository copies or hand-builds its own release pipeline, provider and plugin upgrades and security fixes must be repeated across every copy, and release triggers, approval gates, hotfix admission and recorded flag state drift between applications. Release managers then chase inconsistent evidence across projects, and scarce platform expertise is spent maintaining divergent pipeline code instead of keeping the release path predictable.

ALM4Dataverse keeps each application repository thin: `alm-config.psd1` records its build, deployment and branch intent, the repository carries its solutions, data, assets and hooks, and small generated callers pin the shared implementation by `repository` and `ref`. One shared implementation is upgraded deliberately and applied through pinned versions, while ownership is split between platform and shared maintainers, who own the shared delivery code and cross-repository release controls, and application teams, who own their configuration, solution content and environment-level decisions. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) covers this operating model in depth.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the release, identity and evidence setup. ALM4Dataverse supports both release rhythms: promote one numbered build continuously, or deploy a selected build at a release-train checkpoint using provider schedules, approvals and tags. BUILD records the build identity and source tag, and DEPLOY promotes that identity with approval evidence. Environment variables and configuration data can carry flag settings per environment; treat a production flag change as its own controlled deployment so the approval and deployment report show who changed what.

It doesn't provide runtime feature flag evaluation, progressive rollout percentages, flag auditing or automatic flag retirement. If flags live in Dataverse configuration data, package and deploy their definitions like other configuration, control write access and auditing, and treat production flag changes as operational changes. For configuration delivery, see [Configuration and reference data](artifacts/configuration-reference-data.md) and [Environment settings, connections and secrets](artifacts/environment-settings-secrets.md). See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) for the boundary.

## Capability and extension comparison

ALM4Dataverse is the book's primary enterprise implementation route. The custom routes below are compared on the scheduling, promotion and configuration capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Pipelines provides branch triggers, schedules, release-quality tags, stages and environment gates, and Power Platform Build Tools provides data export and import tasks for configuration updates; feature values can also live in environment variables or an approved feature service. To match ALM4Dataverse, a custom pipeline would have to build and maintain schedule and tag triggers for release trains, a separate short-lived hotfix path through the same gates, exact-artefact promotion without rebuilding for a later train date, per-environment flag and configuration recording, flag update tasks with a tested emergency disable path, and consistent evidence across every repository that uses the pipeline.

### Custom GitHub Actions workflow

GitHub Actions provides scheduled, branch and tag triggers, deployment branch policies and environment protection, release records, and Power Platform actions; feature values can live in environment configuration, configuration data or a feature service. Scheduled GitHub workflows can be delayed or disabled after repository inactivity, so they cannot be the only safety control. To match ALM4Dataverse, a custom workflow would have to build and maintain cadence workflows and release-train or checkpoint selection, a restricted hotfix route through the production environment, exact-artefact promotion, recording of flag state, commit and deployment IDs, flag update logic with an emergency disable path, and the same control consistency across repositories alongside action pinning, secrets and runner limits.

## References and implementation resources

- [Power Platform release plans](https://learn.microsoft.com/en-us/power-platform/release-plan/) and [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) - planned platform waves, early access and deprecations to test before production.
- [Approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - gates, checks, reviewers and deployment windows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment-time configuration and settings files.
- [Feature management in Azure App Configuration](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) - a feature-flag service pattern for external, auditable runtime switches.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and evidence problems, and how thin application repositories with one shared implementation scale.
- [Approvals, promotion and recovery](approvals-recovery.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform branching strategies and environments](branching-strategies.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Configuration and reference data in ALM](artifacts/configuration-reference-data.md)
- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Power Automate desktop flows and RPA in ALM](artifacts/desktop-flows-rpa.md)
- [Glossary](glossary.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
