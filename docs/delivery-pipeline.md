---
description: "The ALM4Dataverse delivery lifecycle: setup, build, artefacts, pinning, target settings, identities, data, hooks, testing, approvals, cadence and recovery."
---

# Power Platform ALM delivery pipeline

This is where source turns into a controlled release. In application lifecycle management (ALM), the delivery pipeline covers the practical mechanics: building a package once, keeping target values and identities out of it, handling the data and assets a solution doesn't carry, checking the result and knowing how to recover if a release goes wrong. This section follows the **ALM4Dataverse** delivery lifecycle stage by stage on Azure DevOps or GitHub Actions, the primary enterprise route this guide uses and recommends.

The lifecycle starts from the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) in [Standard ALM4Dataverse implementation setup](implementation-setup.md). Every chapter adds the configuration, operations and limits for its stage, followed by a capability and extension comparison for custom Azure DevOps pipelines and custom GitHub Actions workflows. Use the stages below in order when you're setting up a new delivery path, or jump straight to the stage that matches the problem in front of you.

## Setup and build

A build turns reviewed source into one immutable, numbered package that every later stage promotes unchanged. Get the build inputs, identity and retention right before anything reaches a target.

- [Standard ALM4Dataverse implementation setup](implementation-setup.md) is the shared baseline for setup, identity, configuration, packaging, approval and evidence. Start here when you begin an application repository or review one someone else built.
- [Build process](build-process.md) covers build inputs and triggers, build identities, the build sequence, validation and dependency pinning.
- [Artefact management](artifact-management.md) covers what a release artefact contains, build versus solution versions, package kinds, storage, retention and promotion.
- [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package dependencies, pinned versus unpinned versions, repeatability and supply-chain risk.

## Target configuration and identities

A release artefact should be reusable across environments, so target values, connections, credentials and role assignments must stay outside it or be applied deliberately for each target.

- [Settings and secrets](settings-and-secrets.md) covers the layers of environment-specific configuration, deployment settings files, precedence, validation and keeping sensitive values in provider secrets.
- [Connections and connection references](connections-and-connection-references.md) covers connector, connection and reference differences, and the create, share, map and verify procedure before deployment.
- [Deployment identities](deployment-identities.md) covers application users, service accounts, authentication methods, least privilege, rotation and manual prerequisites.
- [Security roles, teams and assignments](artifacts/security-roles-assignments.md) covers shipping role definitions in solutions and assigning principals, teams and column security per environment.

## Data, configuration and hooks

Solutions carry schema and behaviour, not business records or every supporting script. This group covers the rest of the system without turning the pipeline into a pile of ad-hoc steps.

- [Data, assets and hooks](data-assets-hooks.md) is the hub for what belongs in a release package beyond solutions, including configuration and reference data, custom connectors, Fabric and Power BI workspaces, Azure modules, SharePoint templates and custom automation.
- [Data migration and reconciliation](data-migration-and-reconciliation.md) covers migration scope, mapping, rehearsal, cutover, reconciliation and evidence.
- [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md) covers proving a migration before cutover: known baselines, timed loads, layered reconciliation and an owned exception register.
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) covers custom pre- and post-deployment scripts, their ordering, retry safety, identity and limits.

## Quality, release and recovery

Checks, gates and recovery plans prove that the build that was reviewed is the build that reached the target and that you can respond when something goes wrong.

- [Testing and validation](testing-validation.md) is the hub for what validation and testing prove, covering the test portfolio, test data, shared environments, Solution Checker, deployment validation and what ALM can't prove.
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) covers the fast code-level layer underneath that hub: fake-based unit tests for plug-ins and clients, compile-time Roslyn analyzers and package-time Solution Checker as pull-request gates, and what each check can't prove.
- [Test data, validation environments and quality gates](test-data-and-quality-gates.md) covers the operating discipline: deterministic fixtures, isolating shared validation environments, and placing each gate where its risk sits.
- [Approvals and promotion](approvals-and-promotion.md) covers promoting one build through ordered environments, approval gates, change windows, hotfixes, timeouts, retries and deployment evidence.
- [Release cadence and feature flags](release-cadence-and-feature-flags.md) covers choosing cadence and running release trains deliberately.
- [Feature flags in Power Platform ALM](feature-flags.md) covers separating deployment from release: mechanisms, audience rules, expiry and honest rollback.
- [Recovery](recovery.md) covers backups, restore, disaster recovery, rollback limits and what evidence you need to retain and communicate.

## How the stages connect

The order matters. A build should be produced once and retained before anything is promoted. Target settings and identities are resolved for each environment before import, not baked into the package. Assets, hooks and mappings are applied in the right order around solution imports and customisation publishing. Checks happen before promotion where they can, and post-deployment smoke tests prove the result works. Approval gates sit before deployment, and recovery plans are tested before you need them.

Scale changes who owns that pipeline code. A bespoke custom pipeline in one repository can be manageable, but dozens of repositories each with a copied or bespoke pipeline become many large codebases to maintain: controls and evidence drift, every tooling upgrade and security fix is repeated, and scarce platform expertise is duplicated. ALM4Dataverse keeps each application repository thin — configuration, unpacked solutions, optional assets, data and hooks, and small generated callers pinned to a shared repository and `ref` — so platform owners can upgrade one shared implementation deliberately across applications while application teams own their repositories, values and hooks. [Scaling ALM across repositories and projects](scaling-across-repositories.md) covers that challenge and ownership split in depth.

## Related sections

- [Components and platforms](components-and-platforms.md) provides playbooks for how specific components and platform surfaces change this release contract, including solutions and packages, connectors, plug-ins, web resources, canvas apps, cloud flows, desktop flows, Power Pages, Code Apps, Copilot Studio agents and Copilot Managed Runtime apps.
- [Adjacent technologies](adjacent-technologies.md) covers Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates that travel through the same release package and ordered deployment path.

## References and implementation resources

- [Builds and release artefacts](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) - ALM4Dataverse build and deployment behaviour.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - settings, modules, assets, hooks and data.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) - guided setup for Azure DevOps and GitHub callers.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider tasks and actions for build, deployment and validation.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - scripted export, build and deployment commands for either provider.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team still owns.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider runner, approval, storage and plan-cost differences.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Foundations](foundations.md)
- [Components and platforms](components-and-platforms.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Operations, security and governance](operations.md)
- [Reference](reference.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Recovery](recovery.md)
