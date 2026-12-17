---
description: "The Power Platform ALM delivery pipeline: reproducible builds, release artefacts, settings and identities, data, assets, hooks, testing and recovery."
---

# Power Platform ALM delivery pipeline

This is where source turns into a controlled release. The delivery pipeline covers the
practical mechanics: building a package once, keeping target values and identities out of
it, handling the data and assets a solution doesn't carry, checking the result and knowing
how to recover if a release goes wrong. Each topic has a hub page plus focused detail
pages, so you can read the overview or jump straight to the part you need.

## Builds and release artefacts

- [Builds, packages and release artefacts](build-and-artifacts.md) is the hub, covering how
  the common approaches compare, where ALM4Dataverse fits and the pitfalls to watch.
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
  covering approach comparisons, ALM4Dataverse details and common pitfalls.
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
- [Data and asset approaches](data-assets-approaches.md) compares how manual processes,
  built-in pipelines, custom pipelines and ALM4Dataverse handle data, assets and hooks.

## Artefact guides

The artefact guides give each type of release content its own focused chapter, covering
the challenge, techniques that work across tools, approach comparison and ALM4Dataverse
details:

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

## Testing, approvals and recovery

- [Testing and validation](testing-validation.md) is the hub for what validation and
  testing prove, how the approaches compare and where ALM4Dataverse fits.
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

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse implements this pipeline as shared Azure DevOps and GitHub automation driven
by `alm-config.psd1`. BUILD creates one numbered immutable artefact and records its
identity and dependency locks. DEPLOY resolves target settings and identities, deploys
configured infrastructure and solutions in dependency order, applies data, assets and
hooks in sequence, and records what reached the environment. IMPORT rebuilds and installs
unmanaged packages into development. Environment Analysis (preview) adds a read-only
comparison before deployment and explicitly marks areas it can't assess. The work still
depends on your configuration, identities, tests and recovery plan; the
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
page explains the split.

</aside>

## References and custom-pipeline building blocks

- [Builds and release artefacts](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) - ALM4Dataverse build and deployment behaviour.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - settings, modules, assets, hooks and data.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - built-in and provider automation options.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.

## Related reading

- [Foundations](foundations.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Builds, packages and release artefacts](build-and-artifacts.md)
- [Approvals, promotion and recovery](approvals-recovery.md)
