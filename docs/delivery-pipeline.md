---
description: "The Power Platform ALM delivery pipeline: reproducible builds, release artefacts, settings and identities, data, assets, hooks, testing and recovery."
---

# Power Platform ALM delivery pipeline

This is where source turns into a controlled release. In application lifecycle management
(ALM), the delivery pipeline covers the practical mechanics: building a package once,
keeping target values and identities out of it, handling the data and assets a solution
doesn't carry, checking the result and knowing how to recover if a release goes wrong. Each
topic has a hub page plus focused detail pages, so you can read the overview or jump
straight to the part you need. The shared setup, identity and approval patterns for all
three routes are in [standard implementation setup by approach](implementation-setup.md);
each chapter's implementation tabs build on that baseline.

## Builds and release artefacts

- [Builds, packages and release artefacts](build-and-artifacts.md) is the hub, covering build
  design, the implementation tabs and the pitfalls to watch.
- [Building releases reproducibly](build-process.md) covers build inputs and triggers,
  build identities, the build sequence, validation and dependency pinning.
- [Managing release artefacts](artifact-management.md) covers what a release artefact
  contains, build versus solution versions, package kinds, storage, retention and
  promotion.
- [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package
  dependencies, pinned versus unpinned versions, repeatability and supply-chain risk.

## Deployment settings and identities

A release artefact should be reusable across environments, which means target values and
credentials must stay outside it.

- [Deployment settings, connections and identities](deployment-settings.md) is the hub,
  covering implementation tabs, ALM4Dataverse details and common pitfalls.
- [Settings, values and secrets](settings-and-secrets.md) covers the layers of
  environment-specific configuration, deployment settings files, precedence and
  validation.
- [Deployment identities and authentication](deployment-identities.md) covers application
  users, service accounts, authentication methods, least privilege, rotation and manual
  prerequisites.
- [Connections and connection references](connections-and-connection-references.md) covers
  connector, connection and reference differences, and the required create, share, map and
  verify procedure before deployment.

## Data, assets and hooks

Solutions don't carry everything. This group covers the rest of the system without turning
the pipeline into a pile of ad-hoc scripts.

- [Data, assets and hooks](data-assets-hooks.md) is the hub, explaining what belongs in a
  release package and linking to every artefact guide.
- [Data movement principles](data-movement-principles.md) covers declarative, imperative
  and ETL choices, ordering, idempotency, retry safety, privacy and ownership.
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
  covers migration scope, mapping, rehearsal, cutover, reconciliation and evidence.
- [Data, assets and hooks by approach](data-assets-approaches.md) compares how
  ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows handle
  data, assets and hooks, with manual processes and Power Platform Pipelines as comparison
  context.

## Artefact guides

The artefact guides give each type of release content its own focused chapter, covering
the challenge, techniques that work across tools and implementation tabs for ALM4Dataverse,
custom Azure DevOps pipelines and custom GitHub Actions workflows:

- [Solutions and packages](artifacts/solutions-and-packages.md)
- [Custom connectors and API integrations](artifacts/custom-connectors.md)
- [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md)
- [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md)
- [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md)
- [Power Apps Code Apps](artifacts/code-apps.md)
- [Power Pages sites](artifacts/power-pages-sites.md)
- [Azure infrastructure](artifacts/azure-infrastructure.md)
- [SharePoint templates and site artefacts](artifacts/sharepoint-templates.md)
- [Configuration and reference data](artifacts/configuration-reference-data.md)
- [Environment settings, connections and secrets](artifacts/environment-settings-secrets.md)
- [Security roles, teams and assignments](artifacts/security-roles-assignments.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md)

## Platform guides

Platform-specific guides cover the quirks that affect release design once a component type
has its own authoring, source or runtime model.

- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md) covers environments,
  solutions, source control, deployment, channels, evaluation and quality gates.
- [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md)
  captures the latest harness rename, upgrade copies, read-only managed agents, model
  windows, billing, export limitations and code-first preview caveats.
- [Power Apps canvas apps in ALM](power-apps-canvas.md) covers solution packaging, YAML
  source control, publication, connections, testing and format limits.
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md) covers solution-aware
  flows, connection references, environment variables, drafts, designer limits and
  deployment checks.
- [Dataverse for Teams environments in ALM](dataverse-for-teams.md) covers the deprecation
  timeline, limitations, upgrade to Dataverse and modernising legacy team environments.
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md) covers Microsoft's
  managed app runtime, Git-backed projects, deployment targets, approvals, shared
  connections and ALM4Dataverse CMR automation.

## Testing, approvals and recovery

- [Testing and validation](testing-validation.md) is the hub for what validation and
  testing prove, implementation tabs and where ALM4Dataverse fits.
- [Testing and validation strategy](testing-strategy.md) covers the test portfolio, test
  data, shared environments, where checks run and what ALM can't prove.
- [Approvals, promotion and recovery](approvals-recovery.md) is the hub for promoting a
  build, gate design, deployment evidence and recovery.
- [Approvals and promotion](approvals-and-promotion.md) covers ordered environments,
  approval gates, change windows, hotfixes and deployment evidence.
- [Recovery](recovery.md) covers backups, restore, disaster recovery, rollback limits and
  what evidence you need to retain and communicate.
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
  covers choosing cadence, running release trains and using feature flags safely.

## How the stages connect

The order matters. A build should be produced once and retained before anything is
promoted. Target settings and identities are resolved for each environment before import,
not baked into the package. Assets, hooks and mappings are applied in the right order around solution imports and customisation
publishing. Checks happen before promotion where they can, and post-deployment smoke
tests prove the result works. Approval gates sit before deployment, and recovery plans are
tested before you need them.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [standard ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline); for this page: ALM4Dataverse implements this pipeline as shared Azure DevOps and GitHub automation driven by `alm-config.psd1`. BUILD creates one numbered immutable artefact and records its identity and dependency locks. DEPLOY resolves target settings and identities, deploys configured infrastructure and solutions in dependency order, applies data, assets and hooks in sequence, and records what reached the environment. IMPORT rebuilds and installs unmanaged packages into development. Environment Analysis (**PREVIEW**) adds a read-only comparison before deployment and explicitly marks areas it can't assess. The work still depends on your configuration, identities, tests and recovery plan; the [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page explains the split.

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline); for this page: keep an export or development stage, a build stage that packs a numbered artefact, and deployment stages for each target. The deployment stage downloads the exact build artefact and applies rendered deployment settings. Use Power Platform Build Tools or `pac` scripts for export, unpack, pack, checker, import, upgrade, publish, data, portal and backup operations. Split export, build and deploy identities and pipelines so a production deployment needs only read access to the artefact and the target service connection. Custom hooks and asset deployment are explicit numbered steps in the same artefact, not scripts on an operator's laptop.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline); for this page: use a workflow for export or pull-request validation, a build workflow that produces an immutable artefact or GitHub Release, and deployment workflows that promote that artefact to each target. Use `microsoft/powerplatform-actions` for solution, data, portal and backup steps or `pac` CLI scripts for finer control. Upload the artefact with `actions/upload-artifact` or attach it to a Release; deployment jobs download that exact artefact, render deployment settings from environment variables and secrets, import, upgrade and verify. Keep hooks, infrastructure and data steps in the same release flow with their own evidence.

## References and implementation resources

- [Builds and release artefacts](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) - ALM4Dataverse build and deployment behaviour.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - settings, modules, assets, hooks and data.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for build, deployment and validation.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - scripted export, build and deployment commands for either provider.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - platform-native pipeline context and limits.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.

## Related reading

- [Foundations](foundations.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Builds, packages and release artefacts](build-and-artifacts.md)
- [Approvals, promotion and recovery](approvals-recovery.md)
