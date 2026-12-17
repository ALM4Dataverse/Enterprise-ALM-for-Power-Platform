---
description: "Annotated reference map of official Microsoft, Azure DevOps, GitHub and identity sources for building and running custom Power Platform ALM pipelines."
---

# Power Platform ALM references and custom-pipeline building blocks

Building a custom Power Platform pipeline means stitching together official tools, APIs, provider features and standards. This page is the full annotated reference map for that work. Every link here is a primary source used by the rest of the fieldbook.

Use it as a lookup rather than a reading list. If you're deciding what a stage has to do, start with the [lifecycle stages reference](lifecycle-stages-reference.md). If you're checking a specific control before security review, use the [checklist](custom-pipeline-checklist.md). The [reference map hub](custom-pipeline-reference.md) explains what a custom pipeline must own, a minimum-viable blueprint and the fit boundaries. The groups below follow the concerns you'll meet as you build: ALM concepts first, then the CLI and packaging APIs, build and provider automation, Dataverse and asset APIs, identity and admin, testing and migration, and finally provider and standards references.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse builds on these primitives as shared automation templates and scripts wrapped in conventions. Configuration lives in `alm-config.psd1`, and guided setup generates the provider files and shared repository structure. The [reference map hub](custom-pipeline-reference.md#how-alm4dataverse-approaches-this) maps each lifecycle stage to the ALM4Dataverse mechanism and its documentation, and the [checklist](custom-pipeline-checklist.md#how-alm4dataverse-approaches-this) covers the permission, secret and recovery behaviour built into its generated files. It's one maintained framework among several, and its shared automation is a dependency you update and review.

</aside>

## References and custom-pipeline building blocks

Each group below covers one concern in the lifecycle. Links open official documentation, and each annotation says what you'll find there.

### Power Platform ALM concepts and Microsoft guidance

Start here for Microsoft's own framing of ALM, solutions, environments and the built-in pipeline options. These are the references behind the trade-offs discussed across the fieldbook.

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/overview-alm) — entry point to Microsoft's ALM concepts, scenarios, and tooling guidance.
- [Solution concepts](https://learn.microsoft.com/power-platform/alm/solution-concepts-alm) — managed versus unmanaged solutions, publishers, and layering fundamentals.
- [Solution layers](https://learn.microsoft.com/power-platform/alm/solution-layers-alm) — how unmanaged and managed layers combine and what overrides what.
- [How managed solutions are merged](https://learn.microsoft.com/power-platform/alm/how-managed-solutions-merged) — merge behaviour to understand before planning upgrades and rollback.
- [Use source control with solution files](https://learn.microsoft.com/power-platform/alm/use-source-control-solution-files) — unpacked solution source and the Solution Packager workflow.
- [Solution YAML source control format](https://learn.microsoft.com/power-platform/alm/solution-source-control-yaml-format) — YAML-based solution representation for source control scenarios.
- [Organise solutions](https://learn.microsoft.com/power-platform/alm/organize-solutions) — guidance on segmenting solutions by lifecycle and dependency.
- [Environment strategy](https://learn.microsoft.com/power-platform/alm/environment-strategy-alm) — recommended environment roles and promotion paths.
- [Use DevOps for automated ALM](https://learn.microsoft.com/power-platform/alm/use-devops-automated-alm) — Microsoft's scenario for automated pipelines with solutions.
- [Source control integration overview](https://learn.microsoft.com/power-platform/alm/git-integration/overview) — built-in Git integration as an alternative or complement to custom export.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/power-platform/alm/pipelines) — built-in pipelines, prerequisites, approvals, and extension points.
- [Solution checker rules and usage](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker) — running static analysis from the maker portal or PowerShell.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/power-platform/guidance/alm-accelerator/overview) — historical accelerator reference for migration planning.
- [Power Pages ALM white paper](https://learn.microsoft.com/power-pages/guidance/white-papers/application-lifecycle-management) — deeper lifecycle guidance for Power Pages sites.

### Power Platform CLI, packaging and checker APIs

These are the building blocks your scripts will call for solution operations, packaging, data movement and static analysis. Pin the CLI and tooling versions in your pipeline and record them in the manifest.

- [Microsoft Power Platform CLI introduction](https://learn.microsoft.com/power-platform/developer/cli/introduction) — installation, authentication, and command execution basics.
- [PAC CLI command groups](https://learn.microsoft.com/power-platform/developer/cli/reference/) — index of all command reference groups.
- [pac solution](https://learn.microsoft.com/power-platform/developer/cli/reference/solution) — export, import, pack, unpack, clone, check, create-settings, upgrade, publish, and version commands.
- [pac auth](https://learn.microsoft.com/power-platform/developer/cli/reference/auth) — authentication profiles for interactive and pipeline use.
- [pac admin](https://learn.microsoft.com/power-platform/developer/cli/reference/admin) — environment, backup, restore, application user, and service principal administration.
- [pac env](https://learn.microsoft.com/power-platform/developer/cli/reference/env) — environment listing, settings, selection, and diagnostics.
- [pac data](https://learn.microsoft.com/power-platform/developer/cli/reference/data) — configuration data export and import commands.
- [pac package](https://learn.microsoft.com/power-platform/developer/cli/reference/package) — package creation, compilation, and deployment commands.
- [pac test](https://learn.microsoft.com/power-platform/developer/cli/reference/test) — test runner command group.
- [pac tool](https://learn.microsoft.com/power-platform/developer/cli/reference/tool) — launches bundled tools such as Configuration Migration, Package Deployer, and plug-in registration.
- [pac pages](https://learn.microsoft.com/power-platform/developer/cli/reference/pages) — Power Pages site download, upload, clone, and code-site commands.
- [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool) — unpacking and packing solution zip files.
- [Package Deployer](https://learn.microsoft.com/power-platform/alm/package-deployer-tool) — deploying packages that combine solutions and custom code.
- [Configuration Migration tool](https://learn.microsoft.com/power-platform/alm/configure-and-deploy-tools) — capturing and moving configuration data with schemas.
- [Manage solutions using PowerShell](https://learn.microsoft.com/power-platform/alm/powershell-api) — administration, deployment, and checker PowerShell modules.
- [Power Apps checker web API overview](https://learn.microsoft.com/power-platform/alm/checker-api/overview) — authentication, rulesets, and report format for automated analysis.
- [Checker API: invoke analysis](https://learn.microsoft.com/power-platform/alm/checker-api/analyze) — submitting a solution for checker analysis.
- [Checker API: check status](https://learn.microsoft.com/power-platform/alm/checker-api/check-status) — polling analysis progress and retrieving results.
- [Checker API: upload file](https://learn.microsoft.com/power-platform/alm/checker-api/upload-file) — uploading solution content for analysis.
- [Checker API: retrieve rulesets](https://learn.microsoft.com/power-platform/alm/checker-api/retrieve-rulesets) — listing available rulesets for policy choices.

### Build Tools, GitHub Actions and provider automation

When you'd rather use provider tasks than raw CLI calls, these first-party Azure DevOps tasks and GitHub actions are the place to start.

- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/power-platform/alm/devops-build-tools) — Azure DevOps extension overview, prerequisites, and permissions.
- [Microsoft Power Platform Build Tools tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks) — task reference for export, import, pack, checker, environment, data, and portal tasks.
- [Power Platform Build Tools on Marketplace](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.PowerPlatform-BuildTools) — extension installation and version information.
- [Pre-populate connection references and environment variables](https://learn.microsoft.com/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings file workflow for automated imports.
- [Use GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/devops-github-actions) — getting started with Microsoft's Power Platform actions.
- [Available GitHub Actions for development](https://learn.microsoft.com/power-platform/alm/devops-github-available-actions) — solution, package, portal, and action catalogue reference.
- [Available GitHub Actions for administration](https://learn.microsoft.com/power-platform/alm/devops-github-available-administrative-actions) — environment creation, backup, restore, reset, and deletion actions.
- [microsoft/powerplatform-actions repository](https://github.com/microsoft/powerplatform-actions) — action sources, releases, and usage examples.
- [OIDC and federated identity credentials with GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-oidc-fic) — Microsoft tutorial for secretless authentication from GitHub Actions.
- [Automate deployment using GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-deploy) — end-to-end deployment tutorial.
- [Tutorial: build an app for GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-build) — build workflow tutorial.
- [GitHub-hosted runners image repository](https://github.com/actions/runner-images) — pinned runner images, installed tools, and image release notes.

### Dataverse solution APIs, data and assets

Solutions aren't the whole release. This group covers the Dataverse APIs, configuration data tooling, and the portal, SharePoint and infrastructure references that sit alongside solutions.

- [Use the Dataverse Web API](https://learn.microsoft.com/power-apps/developer/data-platform/webapi/overview) — OData endpoint, authentication, and request patterns.
- [Web API reference](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/about) — message and action reference for Dataverse web services.
- [ExportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/exportsolution), [ImportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolution), and [StageSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/stagesolution) — synchronous solution export, import, and staging messages.
- [ExportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/exportsolutionasync), [ImportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolutionasync), and [DownloadSolutionExportData](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/downloadsolutionexportdata) — asynchronous solution transfer messages for long-running operations.
- [CloneAsSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/cloneassolution) and [PublishXml](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/publishxml) — cloning solutions and publishing customisations through the Web API.
- [Work with solutions using the Dataverse SDK](https://learn.microsoft.com/power-platform/alm/solution-api) — SDK requests for creating, exporting, importing, and inspecting solutions.
- [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async) — staging and async patterns for solution operations.
- [Use the SDK for .NET](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/overview) — organization service overview for Dataverse development.
- [Work with solutions sample](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/samples/work-solutions) — SDK sample for solution operations.
- [Stage and import solution sample](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/samples/solution-stage-and-import) — SDK sample for staged asynchronous import.
- [Move configuration data with the Configuration Migration tool](https://learn.microsoft.com/power-platform/admin/manage-configuration-data) — schema-based export and import of configuration data.
- [Create a schema to export configuration data](https://learn.microsoft.com/power-platform/admin/create-schema-export-configuration-data) — defining entities, fields, and uniqueness for data export.
- [Import configuration data](https://learn.microsoft.com/power-platform/admin/import-configuration-data) — importing exported configuration data packages.
- [Modify a configuration data schema](https://learn.microsoft.com/power-platform/admin/modify-configuration-data-schema) — evolving a schema as tables change.
- [Power Pages ALM overview](https://learn.microsoft.com/power-platform/alm/power-pages/portals-alm) — how Power Pages sites fit solution-based lifecycle management.
- [Plan ALM for Power Pages](https://learn.microsoft.com/power-platform/alm/power-pages/plan-alm) — planning environments and deployment for Power Pages.
- [Power Pages solutions](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-solutions) — adding sites to solutions.
- [Power Pages source control](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-source-control) and [developer tools overview](https://learn.microsoft.com/power-platform/alm/power-pages/developer-tools-overview) — source control and CLI workflows for Power Pages.
- [Power Pages Build Tools](https://learn.microsoft.com/power-platform/alm/power-pages/build-tools) and [GitHub Actions](https://learn.microsoft.com/power-platform/alm/power-pages/github-actions) — provider automation for Power Pages deployments.
- [Power Pages environment-specific values](https://learn.microsoft.com/power-platform/alm/power-pages/environment-specific-values) — managing settings that differ per environment.
- [Roll back and hotfix Power Pages releases](https://learn.microsoft.com/power-platform/alm/power-pages/rollback-hotfix) — recovery considerations specific to Power Pages.
- [SPA ALM for Power Pages](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-spa-alm) and [CI/CD for single-page applications](https://learn.microsoft.com/power-platform/alm/power-pages/spa-developer-tools) — lifecycle guidance for code-based sites.
- [PnP PowerShell](https://pnp.github.io/powershell/) — SharePoint provisioning and template automation.
- [Azure Bicep overview](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview) — declarative infrastructure as code for Azure resources.

### Identity, admin APIs, governance and recovery

These references cover how pipelines authenticate, how admin automation works, and how environments are governed, monitored and recovered. Treat the governance and recovery entries as design inputs, not afterthoughts.

- [Microsoft Entra client credentials flow](https://learn.microsoft.com/entra/identity-platform/v2-oauth2-client-creds-grant-flow) — app-only token acquisition used by pipeline identities.
- [Workload identity federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation) — federating external workload identities without stored secrets.
- [Connect from Azure to GitHub using OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) — Azure-side OIDC configuration for GitHub workflows.
- [Manage application users](https://learn.microsoft.com/power-platform/admin/manage-application-users) — creating and managing application users for automation.
- [Create a Dataverse application user](https://learn.microsoft.com/power-platform/admin/create-dataverseapplicationuser) — API and admin guidance for application users.
- [System and application users](https://learn.microsoft.com/power-platform/admin/system-application-users) — how application users differ from interactive users.
- [Managed identity overview](https://learn.microsoft.com/power-platform/admin/managed-identity-overview) and [set up managed identity](https://learn.microsoft.com/power-platform/admin/set-up-managed-identity) — using managed identities for plug-ins and Azure calls.
- [Authenticate to Power Platform services](https://learn.microsoft.com/power-platform/admin/security/authenticate-services) — supported authentication approaches for admin and automation scenarios.
- [Power Platform admin programmability overview](https://learn.microsoft.com/power-platform/admin/programmability-extensibility-overview) — admin API, PowerShell, and connector options.
- [Power Platform API authentication](https://learn.microsoft.com/power-platform/admin/programmability-authentication-v2) and [permission reference](https://learn.microsoft.com/power-platform/admin/programmability-permission-reference) — authenticating admin API calls and required permissions.
- [Power Platform REST API](https://learn.microsoft.com/rest/api/power-platform) — REST endpoints for environment and tenant management.
- [List environments](https://learn.microsoft.com/power-platform/admin/list-environments) — sample admin API request for discovering environments.
- [Microsoft.PowerApps.Administration.PowerShell](https://learn.microsoft.com/powershell/module/microsoft.powerapps.administration.powershell) — cmdlet reference for admin automation.
- [Power Platform admin PowerShell getting started](https://learn.microsoft.com/power-platform/admin/powershell-getting-started) — installing and authenticating admin PowerShell.
- [Create a service principal for admin PowerShell](https://learn.microsoft.com/power-platform/admin/powershell-create-service-principal) — preparing an automation identity for admin cmdlets.
- [Power Platform API getting started](https://learn.microsoft.com/power-platform/admin/powerplatform-api-getting-started) — enabling and calling the Power Platform API.
- [Create a service principal for Power Platform API](https://learn.microsoft.com/power-platform/admin/powerplatform-api-create-service-principal) — app registration for API access.
- [Managed environments overview](https://learn.microsoft.com/power-platform/admin/managed-environment-overview), [enable managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-enable), and [licensing](https://learn.microsoft.com/power-platform/admin/managed-environment-licensing) — features, prerequisites, and licensing.
- [Solution checker enforcement in managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-solution-checker) — requiring checker results before import.
- [Environment groups](https://learn.microsoft.com/power-platform/admin/environment-groups) and [environment group rules](https://learn.microsoft.com/power-platform/admin/environment-groups-rules) — applying consistent rules and deployment defaults across environments.
- [Data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention), [prevent data loss](https://learn.microsoft.com/power-platform/admin/prevent-data-loss), and [policy scopes](https://learn.microsoft.com/power-platform/admin/dlp-policy-scope) — connector policies that can block deployments.
- [Security overview](https://learn.microsoft.com/power-platform/admin/security/security-overview), [identity and access management](https://learn.microsoft.com/power-platform/admin/security/identity-access-management), and [security roles and privileges](https://learn.microsoft.com/power-platform/admin/security-roles-privileges) — roles and access model for Dataverse and Power Platform.
- [Assign security roles](https://learn.microsoft.com/power-platform/admin/assign-security-roles) and [control environment access](https://learn.microsoft.com/power-platform/admin/control-user-access) — least-privilege assignment and environment security groups.
- [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments) — backups, retention, restore behaviour, and limitations.
- [Business continuity and disaster recovery](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery) — planning recovery beyond single-environment restore.
- [Reset environment](https://learn.microsoft.com/power-platform/admin/reset-environment), [copy environment](https://learn.microsoft.com/power-platform/admin/copy-environment), and [recover environment](https://learn.microsoft.com/power-platform/admin/recover-environment) — environment lifecycle operations relevant to validation and recovery.
- [Monitoring overview](https://learn.microsoft.com/power-platform/admin/monitoring/monitoring-overview), [alerts](https://learn.microsoft.com/power-platform/admin/monitoring/alerts), and [monitor data export](https://learn.microsoft.com/power-platform/admin/monitoring/monitor-data-export) — operational observability for environments and pipelines.
- [Manage Dataverse auditing](https://learn.microsoft.com/power-platform/admin/manage-dataverse-auditing) and [activity logs overview](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-overview) — audit evidence and activity logging.
- [API request limits and allocations](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations) — service protection limits that affect long or bulk pipeline operations.

### Testing, validation and migration references

Use these when you're adding quality gates, automated UI tests or reporting across pipelines.

- [Solution checker](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker) — static analysis rules and how to run them from PowerShell.
- [Microsoft.PowerApps.Checker.PowerShell](https://learn.microsoft.com/powershell/module/microsoft.powerapps.checker.powershell) — checker PowerShell module reference.
- [Power Apps checker web API](https://learn.microsoft.com/power-platform/alm/checker-api/overview) — API alternative for automated checker runs.
- [Playwright samples for Power Platform](https://learn.microsoft.com/power-platform/developer/playwright-samples/overview) — UI test samples for canvas apps, model-driven apps, and custom pages.
- [Playwright CI/CD integration](https://learn.microsoft.com/power-platform/developer/playwright-samples/cicd) — running UI tests in pipelines.
- [Playwright authentication guide](https://learn.microsoft.com/power-platform/developer/playwright-samples/authentication-guide) — authentication patterns for automated UI tests.
- [Microsoft.Xrm.Tooling.PackageDeployment](https://learn.microsoft.com/powershell/module/microsoft.xrm.tooling.packagedeployment) — Package Deployer PowerShell module reference.
- [Power Platform deployment hub (preview)](https://learn.microsoft.com/power-platform/alm/admin-deployment-hub) — viewing solution deployments across pipelines and environments.
- [Pipelines table reference](https://learn.microsoft.com/power-platform/developer/pipelines/table-reference) — Dataverse tables behind pipelines for custom reporting and automation.

### Azure DevOps, GitHub and standards references

Finally, the provider-side references for how pipelines are configured, secured and run. Which provider you use decides which half of this group matters most.

- [Azure Pipelines service connections](https://learn.microsoft.com/azure/devops/pipelines/library/service-endpoints) and [connect to Azure](https://learn.microsoft.com/azure/devops/pipelines/library/connect-to-azure) — authenticated connections and workload identity federation.
- [Azure Pipelines variable groups](https://learn.microsoft.com/azure/devops/pipelines/library/variable-groups) — shared variables and secret storage for stages.
- [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments) and [approvals and checks](https://learn.microsoft.com/azure/devops/pipelines/process/approvals) — deployment targets, approvals, and exclusive locks.
- [Azure Pipelines secrets](https://learn.microsoft.com/azure/devops/pipelines/security/secrets) and [secure inputs](https://learn.microsoft.com/azure/devops/pipelines/security/inputs) — preventing secret leakage in logs and task inputs.
- [Azure Pipelines hosted agents](https://learn.microsoft.com/azure/devops/pipelines/agents/hosted) and [agents overview](https://learn.microsoft.com/azure/devops/pipelines/agents/agents) — runner choices and trust boundaries.
- [Azure Pipelines templates](https://learn.microsoft.com/azure/devops/pipelines/process/templates), [expressions](https://learn.microsoft.com/azure/devops/pipelines/process/expressions), [conditions](https://learn.microsoft.com/azure/devops/pipelines/process/conditions), and [run numbers](https://learn.microsoft.com/azure/devops/pipelines/process/run-number) — reusable pipeline structure, conditional stages, and build identity.
- [Azure Pipelines artifacts](https://learn.microsoft.com/azure/devops/pipelines/artifacts/pipeline-artifacts) — publishing and consuming pipeline artefacts.
- [Azure Repos branch policies](https://learn.microsoft.com/azure/devops/repos/git/branch-policies) and [branch permissions](https://learn.microsoft.com/azure/devops/repos/git/branch-permissions) — review requirements and branch protection.
- [Azure DevOps security overview](https://learn.microsoft.com/azure/devops/organizations/security/about-security-identity) — identity, scopes, and least-privilege concepts.
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) — hardening guidance for workflows, scripts, and third-party actions.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) — secret scoping and usage.
- [GitHub OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) and [configuring OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — short-lived federated credentials for deployments.
- [GitHub environments and deployments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — protection rules, reviewers, and environment secrets.
- [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) and [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and concurrency.
- [Reusing workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) — shared workflow patterns across repositories.
- [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — review and merge controls.
- [GitHub Actions artifacts REST API](https://docs.github.com/en/rest/actions/artifacts) and [workflow runs REST API](https://docs.github.com/en/rest/actions/workflow-runs) — querying and managing runs and artefacts.
- [Microsoft architecture: scalable ALM with Package Deployer](https://learn.microsoft.com/power-platform/architecture/reference-architectures/implement-alm-approach) — reference architecture combining Package Deployer, Git, Azure DevOps, and PAC CLI.

## Related reading

- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Power Platform custom pipeline lifecycle stages reference](lifecycle-stages-reference.md)
- [Power Platform custom pipeline security and reliability checklist](custom-pipeline-checklist.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/)
