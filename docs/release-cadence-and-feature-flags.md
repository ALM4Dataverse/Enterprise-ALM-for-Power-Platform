---
description: "How to choose a sustainable release cadence and run release trains deliberately in enterprise Power Platform ALM without hiding deployment risk."
---

# Release cadence, release trains and feature flags

Building a release and releasing a change are not the same event. You can deploy new code to production every day and still keep a feature switched off until the business is ready. Or you can batch changes onto a predictable release train and deploy them together. Both are valid delivery models, but they solve different problems. A team that confuses them ends up either shipping unfinished features because deployment was easy, or holding up urgent fixes because the train wasn't due for a fortnight.

This page covers the choices around release cadence and how release trains work when batching suits your team. Feature flags — decoupling deployment from release in Power Platform apps, flows and agents — are covered in [Feature flags in Power Platform ALM](feature-flags.md). The implementation and comparison sections later show how ALM4Dataverse, the guide's primary enterprise implementation route, applies these controls, and what custom Azure DevOps pipelines or GitHub Actions workflows would have to extend to match them. The aim is deliberate release control, not ceremony.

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

Deploying code and releasing behaviour are different events, with different risks and different owners. [Feature flags in Power Platform ALM](feature-flags.md) covers separating them safely — mechanisms, audience rules, expiry and rollback honesty — while this chapter covers the rhythm that decides when anything ships at all.


## Scaling release controls across repositories

A cadence or freeze is only dependable if every application follows it through the same controlled path. When each application repository copies or hand-builds its own release pipeline, provider and plugin upgrades and security fixes must be repeated across every copy, and release triggers, approval gates, hotfix admission and recorded flag state drift between applications. Release managers then chase inconsistent evidence across projects, and scarce platform expertise is spent maintaining divergent pipeline code instead of keeping the release path predictable.

ALM4Dataverse keeps each application repository thin: `alm-config.psd1` records its build, deployment and branch intent, the repository carries its solutions, data, assets and hooks, and small generated callers pin the shared implementation by `repository` and `ref`. One shared implementation is upgraded deliberately and applied through pinned versions, while ownership is split between platform and shared maintainers, who own the shared delivery code and cross-repository release controls, and application teams, who own their configuration, solution content and environment-level decisions. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) covers this operating model in depth.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for the release, identity and evidence setup. ALM4Dataverse supports both release rhythms: promote one numbered build continuously, or deploy a selected build at a release-train checkpoint using provider schedules, approvals and tags. BUILD records the build identity and source tag, and DEPLOY promotes that identity with approval evidence. Flag values travel as environment variables and configuration data under the same controls; the flag discipline itself is covered in [Feature flags in Power Platform ALM](feature-flags.md).

It doesn't choose your cadence, hold your trains or make your go/no-go judgement: scheduling, admission criteria, hypercare and hotfix acceptance stay with your team. For configuration delivery, see [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) and [Environment-specific settings, connections, and secrets](settings-and-secrets.md). See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) for the boundary.

## Capability and extension comparison

ALM4Dataverse is the guide's primary enterprise implementation route. The custom routes below are compared on the scheduling and promotion capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse. Feature-flag capability is compared in [Feature flags in Power Platform ALM](feature-flags.md).

### Custom Azure DevOps pipeline

Azure Pipelines provides branch triggers, schedules, release-quality tags, stages and environment gates, and Power Platform Build Tools provides data export and import tasks for configuration updates. To match ALM4Dataverse, a custom pipeline would have to build and maintain schedule and tag triggers for release trains, a separate short-lived hotfix path through the same gates, exact-artefact promotion without rebuilding for a later train date, and consistent evidence across every repository that uses the pipeline.

### Custom GitHub Actions workflow

GitHub Actions provides scheduled, branch and tag triggers, deployment branch policies and environment protection, release records, and Power Platform actions. Scheduled GitHub workflows can be delayed or disabled after repository inactivity, so they cannot be the only safety control. To match ALM4Dataverse, a custom workflow would have to build and maintain cadence workflows and release-train or checkpoint selection, a restricted hotfix route through the production environment, exact-artefact promotion with commit and deployment IDs recorded, and the same control consistency across repositories alongside action pinning, secrets and runner limits.

## References and implementation resources

- [Power Platform release plans](https://learn.microsoft.com/en-us/power-platform/release-plan/) and [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) - planned platform waves, early access and deprecations to test before production.
- [Approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) - gates, checks, reviewers and deployment windows.
- [Environment variables overview](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment-time configuration and settings files.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Feature flags in Power Platform ALM](feature-flags.md)
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and evidence problems, and how thin application repositories with one shared implementation scale.
- [Power Platform ALM delivery pipeline](delivery-pipeline.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Automate desktop flows and RPA in ALM](artifacts/desktop-flows-rpa.md)
- [Glossary](glossary.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
