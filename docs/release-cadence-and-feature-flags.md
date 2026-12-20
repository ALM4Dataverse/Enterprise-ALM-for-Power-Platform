---
description: "How to choose a sustainable release cadence and run release trains deliberately in enterprise Power Platform ALM without hiding deployment risk."
---

# Release cadence, release trains and feature flags

Building a release and releasing a change are not the same event. You can deploy new code to production every day and still keep a feature switched off until the business is ready. Or you can batch changes onto a predictable release train and deploy them together.

Both are valid delivery models, but they solve different problems. A team that confuses them ends up either shipping unfinished features because deployment was easy, or holding up urgent fixes because the train wasn't due for a fortnight.

Feature flags — decoupling deployment from release in Power Platform apps, flows and agents — have their own page: [Feature flags in Power Platform ALM](feature-flags.md). The choices around release cadence, and how release trains work when batching suits your team, are set out here. The aim is deliberate release control, not ceremony.

## Choose a cadence you can sustain

Release cadence is how often changes reach an environment, especially production. There's no universally correct rhythm, and copying another team's fortnightly train won't make your releases safer. Work out what your constraints actually are:

- **Change volume and risk.** A small internal app with one team may carry continuous small releases. A finance or case-management platform with many integrations, data migrations and regulatory checks may need more structured windows.
- **Test and acceptance capacity.** UAT and business sign-off are often the bottleneck, not deployment. A cadence the testers can't absorb becomes a backlog of half-tested builds.
- **Support and recovery capacity.** Releases need people available to watch them, answer questions and fix problems. Deploying late on a Friday because the pipeline finished is a scheduling decision, not a delivery outcome.
- **Environment availability.** Shared test and UAT environments, validation targets and desktop test machines impose limits. Serialise shared use or give streams separate targets.
- **Platform and dependency timing.** Microsoft service updates, connector and platform changes, Azure resources, third-party services and Dynamics 365 apps may change outside your release. Monitor platform release plans and test major updates in a non-production environment before they reach production.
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

Release trains can hide risk if they become too large: six months of changes is hard to test, hard to roll back and likely to be postponed as a whole. Keep batches small, open the train often enough that waiting isn't painful, and keep an explicit emergency path for hotfixes.

A hotfix doesn't mean bypassing review, testing or approval; it means a narrower change, expedited review and explicit acceptance of the reduced scope. If a change is urgent often enough that it always jumps the train, the cadence may be wrong.

Don't use long-lived `dev`, `test` and `prod` branches to represent train stages. Keep source on trunk or short-lived branches, build once from the merged commit, and promote that build through environments. Tags and release records identify the train; environment branches create false merge conflicts and make production's source ambiguous.

Deploying code and releasing behaviour are different events, with different risks and different owners. [Feature flags in Power Platform ALM](feature-flags.md) covers separating them safely — mechanisms, audience rules, expiry and rollback honesty. The cadence decides when anything ships at all.

## Scaling release controls across repositories

A cadence or freeze is only dependable if every application follows it through the same controlled path. When each application repository copies or hand-builds its own release pipeline, platform and plugin upgrades and security fixes must be repeated across every copy. Release triggers, approval gates, hotfix admission and recorded flag state then drift between applications.

Release managers chase inconsistent evidence across projects, and scarce platform expertise goes on maintaining divergent pipeline code instead of keeping the release path predictable.

ALM4Dataverse keeps each application repository thin: `alm-config.psd1` records its build, deployment and branch intent, the repository carries its solutions, data, assets and hooks, and small generated workflow and pipeline files pin the shared implementation by `repository` and `ref`. One shared implementation is upgraded deliberately and applied through pinned versions.

Ownership is split between platform maintainers, who own the shared delivery code and cross-repository release controls, and application teams, who own their configuration, solution content and environment-level decisions. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) sets out this operating model.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports both continuous and release-train cadences with one build identity recorded once in `alm-config.psd1` during guided setup: promote numbered builds continuously, or select one at a train checkpoint using GitHub or Azure DevOps schedules, approvals and tags, with identity and approval evidence recorded. Flag values are ordinary target configuration, as [feature flags](feature-flags.md) describes.

To configure this, set each branch's build, deployment and release intent in `alm-config.psd1` during guided setup. Admission, cutoff, hypercare and hotfix rules are your documented team decision, held in platform schedules and release records rather than invented in pipelines. For more information see [deploying](https://alm4dataverse.github.io/stable/usage/deploying/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Cadence is scheduling plus selection: promote the same artefact continuously, or deploy a chosen build at train checkpoints.

```yaml
# GitHub Actions — scheduled train candidate, or dispatch a specific build to promote
on:
  schedule: [{ cron: '0 2 * * 1-5' }]
  workflow_dispatch:
    inputs: { build_run_id: { required: true } }
jobs:
  deploy:
    environment: PROD
    runs-on: windows-latest
    steps:
      - uses: actions/download-artifact@<full-commit-sha>
        with:
          name: ContosoCore
          run-id: ${{ inputs.build_run_id }}
          github-token: ${{ secrets.GITHUB_TOKEN }}
      - uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
        with:
          environment-url: ${{ vars.DATAVERSE_URL }}
          app-id: ${{ vars.POWERPLATFORM_CLIENT_ID }}
          tenant-id: ${{ vars.POWERPLATFORM_TENANT_ID }}
          client-secret: ${{ secrets.POWERPLATFORM_CLIENT_SECRET }}
          solution-file: ./ContosoCore.zip
```

```yaml
# Azure DevOps — scheduled train; the job promotes the named build, not a rebuild
schedules:
- cron: '0 2 * * 1-5'
  displayName: Nightly train
  branches: { include: [main] }
  always: true
trigger: none
steps:
- task: DownloadBuildArtifacts@2
  inputs:
    artifactBuildId: $(trainBuildId)
    artifactName: ContosoCore
    downloadPath: $(Pipeline.Workspace)
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/ContosoCore/ContosoCore.zip'
```

Hotfixes need their own expedited path through the same gates: a narrower change, not a bypass. Schedules are not safety controls; GitHub disables scheduled workflows after inactivity in some repositories, so a train that must run needs a human-owned dispatch habit behind it.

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
