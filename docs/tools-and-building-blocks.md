---
description: "A catalogue of Microsoft and community tools that serve as building blocks for enterprise Power Platform ALM, with ownership, boundaries and licence limits."
---

# Tools and building blocks for Power Platform enterprise ALM

Enterprise ALM is assembled from building blocks: Azure DevOps or GitHub features, Microsoft CLIs, extensions or actions, platform services, and community or open-source tools that fill a specific gap. This catalogue gives each one a job and a boundary, so you can choose a small set, pin it and avoid two tools owning the same state.

It is not a ranking or endorsement. Support, licensing, maintenance and security differ between products, projects and community tools, so check current status before adopting any of them.

ALM4Dataverse is the primary enterprise implementation route this guide recommends: a shared implementation that composes many of these building blocks on Azure DevOps or GitHub Actions. Custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives when you need a control ALM4Dataverse doesn't provide; you assemble and maintain the building blocks yourself.

## Delivery orchestration and platform automation

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [ALM4Dataverse](https://alm4dataverse.github.io/stable/) and the [`alm4d` CLI](https://alm4dataverse.github.io/stable/cli/overview/) | Open-source Microsoft-ecosystem framework (MIT) for Azure DevOps and GitHub Actions | Configuration-driven export, numbered builds, dependency-ordered deployment, target settings, data, assets, hooks, setup and a CLI for editing and validating configuration | Your team still owns repositories, identities, platform permissions, tests, hooks, retention, recovery and branch policies |
| [Azure DevOps and Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/) | Microsoft platform | Repositories, branch policies, YAML pipelines, environments, approvals and checks, variable groups, service connections, artefacts and boards | Azure DevOps plan limits apply; you design and maintain pipeline logic and security |
| [GitHub Actions](https://docs.github.com/en/actions) and [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) | GitHub platform | Workflows, rulesets, environments, secrets and variables, OIDC, artefacts, Releases and required checks | Private-repository approval features depend on plan; you own workflow maintenance and supply-chain pinning |
| [Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) (`pac`) | Microsoft CLI | Auth, solution export/pack/unpack/import/upgrade/check, data, admin, Power Pages, package and test commands for scripted pipelines | Commands and preview status change; pin the version and check the current command reference |
| [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) | Microsoft Azure DevOps extension | Tasks for export, pack, check, import, deployment settings, publish, data and backup | Azure DevOps only; pin tasks and the extension version; service-connection auth mode differs between WIF and Build Tools task mode |
| [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) | Microsoft GitHub Actions (`microsoft/powerplatform-actions`) | Actions for solution, data, portal, backup, check and deployment-settings operations | GitHub only; current actions authenticate with `app-id` and `client-secret`; pin every action to a full commit SHA |
| [ALM Accelerator for Power Platform](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) | Microsoft, deprecated | Existing implementations only | Microsoft has deprecated it; plan a transition rather than selecting it for a new project |

## Build, package, data and quality

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [SolutionPackager](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [`pac solution`](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) | Microsoft tool and CLI commands | Packs and unpacks solution zips with mapping files, so source can be reviewed and rebuilt | Mapping changes need review; packaging doesn't test the application or deploy it |
| [Package Deployer](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool) | Microsoft package tool | Deploys packages containing solutions, custom code, HTML and other assets to Dataverse | A package is not a governance model; check ordering, retries and evidence for each package type |
| [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [`pac data`](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/data) | Microsoft tool and CLI commands | Schema-based configuration and test data export and import | Not a bulk migration engine or backup; natural keys, filters and idempotency need testing |
| [Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) and `pac solution check` | Microsoft static analysis | Finds performance, reliability and security issues in solution packages | Static findings aren't functional tests; decide which thresholds block a build |
| [Power Platform Playwright samples](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview) | Microsoft open-source Playwright toolkit | End-to-end test samples and helpers for canvas apps, model-driven apps and custom pages | Pin versions, maintain test scripts and environments, and don't treat it as a replacement for user acceptance testing |
| [Playwright](https://playwright.dev/) | Microsoft open-source framework | Browser automation behind the Power Platform samples and custom UI smoke tests | Selectors and test data need maintenance; hosted browser dependencies must be pinned |
| [Pester](https://pester.dev/) | Community open-source PowerShell test framework | Unit and integration tests for PowerShell helpers, hooks and scripts | Community-maintained; pair it with tests against real environments |
| [FakeXrmEasy](https://github.com/DynamicsValue/fake-xrm-easy) | Community .NET testing framework | Mocks Dataverse server-side APIs for fast unit tests | Microsoft doesn't support it; mocked tests don't prove real Dataverse integration |
| [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) | ALM4Dataverse project .NET library (early public release, December 2026) | In-memory `IOrganizationService` fake with metadata fixtures, pipeline hooks and an operation log for plug-in and client unit tests | Early release — check handler coverage and edge-case behaviour against your code; pair with integration tests against real Dataverse |
| [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) | ALM4Dataverse project Roslyn analysers and ESLint preset (preview) | Compile-time rules for plug-ins, custom workflow activities and clients: secrets in connection strings, plug-in statelessness, retrieval and registration patterns; ESLint rules for JavaScript, TypeScript, React and Power Apps | Preview packages; pin the version, tune severities in `.editorconfig` or ESLint configuration, and justify any suppressions |
| [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) | ALM4Dataverse project migration tool (early) | Declarative `.m4d` data migrations run by the `m4d` CLI, with named connections, checkpoints and captured row errors | Early proof-of-concept maturity and single-machine limits; run as a separate rehearsed step with its own reconciliation, never as a deployment hook |
| [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/) | Open-source PowerShell module from the ALM4Dataverse project | Dataverse metadata, data and security operations in hooks, deployment scripts and test setup | Pin the module version, keep credentials out of scripts and review scripts like application code |
| [Azure Test Plans](https://learn.microsoft.com/en-us/azure/devops/test/overview) | Microsoft Azure DevOps service | Manual, exploratory and automated test plans for UAT and release evidence | Azure DevOps and licensing scope; a test plan doesn't automatically gate a pipeline |

## Identity, secrets and environment controls

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [Microsoft Entra workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) | Microsoft identity feature | Short-lived federated credentials for pipelines instead of stored cloud secrets | Platform and task support varies; scoped roles and audience checks still matter |
| [ALM4Dataverse Azure DevOps extension](https://alm4dataverse.github.io/azdo-extensions/) (`ALM4DataverseSetConnectionVariables@1`) | ALM4Dataverse project Azure DevOps task | Publishes the service connection's environment URL, application ID and tenant ID, plus `AZURE_*` variables, so Azure CLI, Azure PowerShell and .NET tools authenticate in later steps | Azure DevOps only, and the default in ALM4Dataverse pipelines; Microsoft's Build Tools task supports client-secret authentication only, so federation needs this task or your own equivalent |
| [Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview) | Microsoft secret store | Central storage for credentials and environment values referenced by pipelines | Access needs a federated or managed identity, and not every pipeline feature loads Key Vault references |
| [Power Platform admin centre](https://learn.microsoft.com/en-us/power-platform/admin/admin-documentation) and [`pac admin`](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) | Microsoft administration tools | Environment creation, settings, backups, restores, copies, resets, capacity and tenant controls | Not an application deployment workflow; keep administrator identities separate from deployment identities |
| [Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) | Microsoft platform feature | Commits maker changes from Dataverse environments to Azure DevOps or GitHub repositories | Source capture and sync, not a complete approval, packaging or deployment process; check batch, merge and file-size limits |
| [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) and [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) | Platform controls | Branch protection, required checks, environment approvals, exclusive locks and deployment windows | Configuration differs by platform and plan; verify who can bypass it and keep evidence |
| [Dataverse auditing and activity logging](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-overview) | Microsoft platform | Audit and activity records for investigation and operational evidence | Not a deployment audit trail by itself; retain pipeline logs and release evidence alongside it |

## Adjacent technology building blocks

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [Fabric CLI](https://microsoft.github.io/fabric-cli/) (`ms-fabric-cli`, `fab`) | Microsoft CLI | Deploys Fabric and Power BI workspace items with `fab deploy`, backed by fabric-cicd | Workspace definitions only, not data; pin the version and configure service-principal tenant access |
| [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/) | Microsoft open-source Python library | Automated Fabric and Power BI item deployment with environment parameter replacement | You own orchestration, approvals, evidence and package pinning |
| [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) and [Fabric deployment pipelines](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines) | Microsoft platform features | Source capture and built-in stage promotion for Fabric workspaces | Evaluate whether built-in controls fit your releases; they don't package Dataverse and adjacent assets together |
| [Power BI projects (PBIP)](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) | Microsoft authoring format | Reviewable semantic model and report source in Fabric Git format | Environment values still need parameterisation; data refresh stays separate |
| [ALM Toolkit](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) and [Tabular Editor](https://tabulareditor.com/) | Open-source community and community/commercial semantic model tools | Semantic model comparison, deployment assistance, authoring and productivity | ALM Toolkit is community-maintained and not a Microsoft-supported product; Tabular Editor licensing varies by edition; neither is pipeline orchestration |
| [Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) and [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/) | Microsoft infrastructure tools | Declarative Azure resource modules, validation and deployment | Azure changes aren't transactional with solution import; state and secrets need separate handling |
| [Terraform](https://developer.hashicorp.com/terraform) | HashiCorp open-source infrastructure tool | Declarative cross-cloud infrastructure with planning and state | Use a protected remote backend with locking; never package state, plans or credentials as release assets |
| [PnP PowerShell](https://pnp.github.io/powershell/), [PnP provisioning templates](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) and [SharePoint Framework](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) | Community PowerShell project and Microsoft SharePoint frameworks | Captures, applies and builds SharePoint site artefacts and components | Site URLs, permissions and template idempotency are deployment responsibilities; customisations can overwrite later site changes |

## Developer, inspection and community tools

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [XrmToolBox](https://www.xrmtoolbox.com/) | Community open-source desktop toolbox | Interactive plugins for Dataverse metadata, solutions, deployment, data and diagnostics | Plugins vary in support, licence and maintenance; interactive use isn't a repeatable CI step |
| [ALM4Dataverse Setup and Dashboard](https://alm4dataverse.github.io/alm4dataverse-toolbox/) | Power Platform ToolBox and XrmToolBox plugin, pinned to one ALM4Dataverse release | Guided ALM4Dataverse setup and a project dashboard from the desktop, with preview-before-apply and checksum-verified downloads | Onboarding tooling, not deployment: no automatic rollback, and it lags your intended shared ref until a pin-bump release ships; install from the ToolBox marketplace or XrmToolBox Tool Library and check its versioned docs for current requirements |
| [Rnwood Dataverse PowerShell Scripting Workspace](https://alm4dataverse.github.io/powershell-toolbox/) | Power Platform ToolBox and XrmToolBox plugin bundling `Rnwood.Dataverse.Data.PowerShell` | Interactive PowerShell console and editor for Dataverse queries, seeding and operational investigation in the host-selected environment | Support tooling, not a repeatable pipeline step: direct writes bypass pipeline controls, confirmation levels vary by command, and gallery scripts are unreviewed community code |
| [spkl](https://github.com/scottdurow/SparkleXRM/wiki/spkl) | Community .NET task runner | Deploys plug-ins, steps, web resources and other Dataverse components from project configuration | Not a Microsoft-supported product; pin the version and keep it within reviewed pipeline steps |
| [Power Platform Tools for Visual Studio Code](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.powerplatform-vscode) | Microsoft developer tooling | Authoring, packaging and environment operations from the editor | Convenience tooling for developers; not a substitute for controlled pipeline identities and approvals |

## How ALM4Dataverse composes these building blocks

ALM4Dataverse composes Microsoft and community building blocks into one shared implementation rather than asking every application repository to assemble them again. It runs on Azure DevOps or GitHub Actions, uses `pac` and Azure DevOps tasks or GitHub actions, and pins `pac`, Node, Azure CLI, Bicep, Terraform, Fabric CLI and PowerShell modules through `alm-config.psd1` runtime settings.

Hooks declare extra PowerShell modules in `scriptDependencies`, resolved into the build's dependency lock. Guided setup edits data, assets, modules, Fabric workspaces, PnP templates, security assignments and identities; `alm4d` commands handle plans, validation and automation. Don't duplicate lifecycle steps ALM4Dataverse already owns.

Fabric and Power BI workspaces deploy through pinned Fabric CLI or fabric-cicd, Azure infrastructure through Bicep or Terraform, and SharePoint through PnP PowerShell, all inside the same numbered build and ordered deployment sequence as solutions.

Each application repository stays thin: configuration, unpacked solutions, optional assets, data and hooks, and small generated workflow and pipeline files pinned to a shared repository and `ref`. [Scaling ALM across repositories and projects](scaling-across-repositories.md) explains why that split matters once several applications share delivery rules.

In a custom Azure DevOps pipeline or custom GitHub Actions workflow you assemble the same tools yourself around Power Platform Build Tools or `microsoft/powerplatform-actions` and `pac`. That covers packaging, data, Solution Checker, Azure login with OIDC or a federated service connection, Bicep or Terraform, PnP PowerShell, Fabric CLI or fabric-cicd, and tests using Pester, Playwright or Playwright samples.

You also own target values in variable groups, Key Vault or environment variables and secrets, pinning, step ordering, report retention and drift comparison.

[Approaches compared](approach-comparison.md) sets out that split, and [choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) covers platform plan, runner, approval and storage differences.

## Choosing and pinning building blocks

**Building blocks are not a pipeline by themselves.** Assembling them into a separate bespoke pipeline in every application repository creates many large, drifting pipelines to maintain. ALM4Dataverse's shared implementation and pinned `ref` keep lifecycle behaviour consistent across many repositories. [Scaling across repositories](scaling-across-repositories.md) explains why.

**Pick one owner for each state.** Decide which tool owns source capture, which owns packaging, which owns deployment and which owns evidence. Two overlapping tools that both write solution versions or deployment pointers will disagree eventually. ALM4Dataverse is the primary route this guide implements; [Approaches compared](approach-comparison.md) explains the alternatives.

**Match Microsoft first-party tools to the platform.** Power Platform Build Tools belong to Azure DevOps and `microsoft/powerplatform-actions` belongs to GitHub. `pac` works in both, and community tools such as Pester, Playwright, FakeXrmEasy or XrmToolBox can complement either route if you pin and review them.

**Pin every executable dependency.** Pin `pac`, PowerShell modules, Python packages, Fabric CLI, Node, NuGet packages, platform tasks and actions to reviewed versions or full commit SHAs. Record resolved versions in the build manifest and dependency lock, and treat upgrades as reviewed dependency changes. [Dependencies and pinning](dependencies-and-pinning.md) covers the supply-chain detail.

**Test a community tool before it becomes load-bearing.** Check its licence, release cadence, issue activity, security posture and whether a Microsoft-supported path exists. Never let a community tool hold the only copy of source, state or evidence, and don't pass it credentials broader than its job needs. An existing implementation of a deprecated tool is a transition to plan, not a foundation for a new project.

## References and implementation resources

- [Overview of tools and apps used for ALM in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) - Microsoft's summary of Configuration Migration Tool, PowerShell, DevOps, SolutionPackager, Package Deployer and PAC CLI roles.
- [Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - Azure DevOps and GitHub automation.
- [SolutionPackager](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), [Package Deployer](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool), [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - build, package, data and quality tools.
- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) and [Testing tools for client-side development](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/testing-tools-client) - Microsoft guidance on test tooling and community frameworks such as FakeXrmEasy.
- [Power Platform Playwright samples](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview), [Playwright](https://playwright.dev/), [Pester](https://pester.dev/), [FakeXrmEasy](https://github.com/DynamicsValue/fake-xrm-easy), [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) and [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) - test automation and static-analysis building blocks. Power Apps Test Engine is deprecated in favour of Power Platform Playwright.
- [Fabric CLI](https://microsoft.github.io/fabric-cli/), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/), [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) and [Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) - Fabric and Power BI deployment building blocks.
- [Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform](https://developer.hashicorp.com/terraform), [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/) and [PnP PowerShell](https://pnp.github.io/powershell/) - adjacent technology tooling.
- [XrmToolBox](https://www.xrmtoolbox.com/), [spkl](https://github.com/scottdurow/SparkleXRM/wiki/spkl), [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/), the [ALM4Dataverse Setup and Dashboard](https://alm4dataverse.github.io/alm4dataverse-toolbox/) and the [PowerShell Scripting Workspace](https://alm4dataverse.github.io/powershell-toolbox/) - community and open-source developer tools.
- [Migration4Dataverse](https://alm4dataverse.github.io/migration4dataverse/v1.0.2/) and the [ALM4Dataverse Azure DevOps extension](https://alm4dataverse.github.io/azdo-extensions/) - declarative data migration and the default Azure DevOps connection-variables task.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview) and [Power Platform admin centre](https://learn.microsoft.com/en-us/power-platform/admin/admin-documentation) - identity, secrets and environment administration.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Composing delivery actions: YAML, PAC CLI and PowerShell](composing-delivery-actions.md)
- [Approaches compared](approach-comparison.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Building releases reproducibly](build-process.md)
- [Managing release artefacts](artifact-management.md)
- [Testing and validation](testing-validation.md)
- [Release supply chain security](release-supply-chain.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md)
- [Anti-patterns](anti-patterns.md)
- [Glossary](glossary.md)
