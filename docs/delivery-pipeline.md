---
description: "The ALM4Dataverse delivery lifecycle: setup, build, artefacts, pinning, target settings, identities, data, hooks, testing, approvals, cadence and recovery."
---

# Power Platform ALM delivery pipeline

## Follow build 184

Contoso's case team adds a resolution category to a form. A plug-in records it, a cloud flow sends a customer notification and a report counts closed cases by category. Production runs build 183. The change has one release number but several ways to fail.

| Decision | What the team records | Who decides |
| --- | --- | --- |
| Can we build? | The [form export and plug-in source](repository-structure.md) are reviewed together. The [build](build-process.md) produces the managed solution and report definition from that commit. | Application reviewer |
| Can 184 replace 183? | The first [upgrade rehearsal](migration-rehearsal-and-reconciliation.md) finds cases assigned to the wrong team. Correct the rehearsal input and rerun from a clean baseline. | Data owner |
| Can we go live? | [Tests](testing-validation.md) show one notification per closure and the right totals. [Approval](approvals-and-promotion.md) names 184, its digest and the production target. | Service owner |
| The import timed out. Retry? | [Solution history](approvals-and-promotion.md#deployment-execution-is-not-deployment-success) shows an active operation. Hold the next run. | Incident lead |
| Can we reopen? | [Reconcile the outcome](recovery.md#when-build-184-times-out), including the delivery receipt and [refreshed report](adjacent/fabric-and-power-bi.md). | Service owner |

The input corrected here is a test fixture outside the package. If the defect is in shipped code, data or scripts, reject 184 and build a new candidate. Never quietly replace the contents of 184.

## Build and retain the release

A build turns reviewed source into one immutable, numbered package that every later stage promotes unchanged. Get the build inputs, identity and retention right before anything reaches a target.

- [Build process](build-process.md) covers build inputs and triggers, build identities, the build sequence, validation and dependency pinning.
- [Artefact management](artifact-management.md) covers what a release artefact contains, build versus solution versions, package kinds, storage, retention and promotion.
- [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package dependencies, pinned versus unpinned versions, repeatability and supply-chain risk.

## Target configuration and identities

A release artefact should be reusable across environments, so target values, connections, credentials and role assignments must stay outside it or be applied deliberately for each target.

- [Settings and secrets](settings-and-secrets.md) covers the layers of environment-specific configuration, deployment settings files, precedence, validation and keeping sensitive values in platform secrets.
- [Connections and connection references](connections-and-connection-references.md) covers connector, connection and reference differences, and the create, share, map and verify procedure before deployment.
- [Deployment identities](deployment-identities.md) covers application users, service accounts, authentication methods, least privilege, rotation and manual prerequisites.
- [Security roles, teams and assignments](artifacts/security-roles-assignments.md) covers shipping role definitions in solutions and assigning principals, teams and column security per environment.

## Data, configuration and hooks

Solutions carry schema and behaviour, not business records or every supporting script. This group covers the rest of the system without turning the pipeline into a pile of ad-hoc steps.

- [Data, assets and hooks](data-assets-hooks.md) is the hub for what belongs in a release package beyond solutions, including configuration and reference data, custom connectors, Fabric and Power BI workspaces, Azure modules, SharePoint templates and custom automation.
- [Data migration and reconciliation](data-migration-and-reconciliation.md) covers data ownership, mapping, schema changes and choice of migration tooling.
- [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md) covers proving a migration before cutover: known baselines, timed loads, layered reconciliation and an owned exception register.
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) covers custom pre- and post-deployment scripts, their ordering, retry safety, identity and limits.

## Quality, release and recovery

Checks, gates and recovery plans prove that the build that was reviewed is the build that reached the target and that you can respond when something goes wrong.

- [Testing and validation](testing-validation.md) is the hub for what validation and testing prove, covering the test portfolio, test data, shared environments, Solution Checker, deployment validation and what ALM can't prove.
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) covers the fast code-level layer underneath that hub: fake-based unit tests for plug-ins and clients, compile-time Roslyn analysers and package-time Solution Checker as pull-request gates, and what each check can't prove.
- [Test data, validation environments and quality gates](test-data-and-quality-gates.md) covers the operating discipline: deterministic fixtures, isolating shared validation environments, and placing each gate where its risk sits.
- [Approvals and promotion](approvals-and-promotion.md) covers promoting one build through ordered environments, approval gates, change windows, hotfixes, timeouts, retries and deployment evidence.
- [Release cadence, trains and hotfixes](release-cadence-and-feature-flags.md) covers choosing cadence and running release trains deliberately.
- [Feature flags in Power Platform ALM](feature-flags.md) covers separating deployment from release: mechanisms, audience rules, expiry and honest rollback.
- [Recovery](recovery.md) covers backups, restore, disaster recovery, rollback limits and what evidence you need to retain and communicate.

## Composing the delivery steps

- [Composing delivery actions: YAML, PAC CLI and PowerShell](composing-delivery-actions.md) compares pipeline YAML, PAC CLI scripts and PowerShell with the ALM4Dataverse PowerShell module for loops, conditions and complex actions, with pros, cons and a worked composition.

## Related sections

- [Components and platforms](components-and-platforms.md) provides playbooks for how specific components and platform surfaces change this release contract, including solutions and packages, connectors, plug-ins, web resources, canvas apps, cloud flows, desktop flows, Power Pages, Code Apps, Copilot Studio agents and Copilot Managed Runtime apps.
- [Adjacent technologies](adjacent-technologies.md) covers Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates that travel through the same release package and ordered deployment path.

## References and implementation resources

- [Builds and release artefacts](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) - ALM4Dataverse build and deployment behaviour.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - settings, modules, assets, hooks and data.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) - guided setup for Azure DevOps and GitHub.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions for build, deployment and validation.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - scripted export, build and deployment commands for either platform.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team still owns.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - platform runner, approval, storage and plan-cost differences.

## Related reading

- [Building releases reproducibly](build-process.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
