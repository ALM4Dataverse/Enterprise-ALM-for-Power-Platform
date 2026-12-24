---
description: "The ALM4Dataverse delivery lifecycle: setup, build, artefacts, pinning, target settings, identities, data, hooks, testing, approvals, cadence and recovery."
---

# Power Platform ALM delivery pipeline

## Follow build 184

Contoso's supplier onboarding app stores payment terms as free text. People type "30 days", "Net 30" and "30 EOM", then finance corrects them by hand. Finance wants a fixed list. It sounds like an afternoon's work.

Production runs build 171. Every export makes a new build, so by the time the change is ready the candidate is 184. The team keeps the old text column, adds a lookup to a new payment terms table and fills it in for 412 existing suppliers. A plug-in stops anyone approving a supplier without a term. The flow that sends approved suppliers to the finance system now sends the new value.

| Decision | What the team finds | Who decides |
| --- | --- | --- |
| Can we build? | The [form export, plug-in and payment terms rows](repository-structure.md) are reviewed together. The review covers everything since 171, not just the last commit. | Application reviewer |
| Is the data right? | [Rehearsing build 179](migration-rehearsal-and-reconciliation.md#why-build-179-was-rejected) leaves 23 suppliers without a term. The mapping ships in the package, so the fix needs a new build: 184. | Finance data owner |
| Will we overwrite anything? | Someone raised the approval limit directly in production. Deploying would put the old limit back. Correct the stored target value [before approval](approvals-and-promotion.md#what-id-put-in-the-approval-request). | Service owner |
| Can we go live? | [Tests](testing-validation.md#choose-checks-for-the-change-in-front-of-you) pass and all 412 suppliers reconcile. Approval names build 184 and production. | Service owner |
| It's green. Is it working? | On Monday, finance asks why no suppliers have arrived since Friday. [Find out what happened to each one](recovery.md#when-the-deployment-is-green-but-work-has-stopped) before sending anything again. | Service owner |

The old column stays for now. A [later release](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade) removes it, once nothing reads it. That's two releases for one request, and it's still quicker than recovering deleted data.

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
