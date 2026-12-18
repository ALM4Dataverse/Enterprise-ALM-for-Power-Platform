---
description: "A catalogue of Microsoft and community tools that can serve as building blocks for enterprise Power Platform ALM, with ownership, boundaries and limits."
---

# Tools and building blocks for Power Platform enterprise ALM

Enterprise ALM is assembled from building blocks. Some are provider features, some are
Microsoft CLIs, extensions or actions, some are platform services, and some are community
or open-source tools that fill a specific gap. This page catalogues the main Microsoft and
community tools that can be building blocks in an enterprise Power Platform delivery
process. It gives each one a job and a boundary, so you can choose a small set, pin it and
avoid two tools trying to own the same state.

This is a catalogue, not a ranking or an endorsement. Support, licensing, maintenance and
security differ between Microsoft products, open-source projects and community tools.
Check each project's current status before adopting it. ALM4Dataverse is the primary
implementation route this book uses and recommends. Custom Azure DevOps pipelines and
custom GitHub Actions workflows remain as alternatives, covered on native provider
capability and what you would extend to match ALM4Dataverse. Every tool here is a building
block that ALM4Dataverse composes or that you would assemble and maintain in a custom
route.

## Delivery orchestration and provider automation

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [ALM4Dataverse](https://alm4dataverse.github.io/stable/) and the [`alm4d` CLI](https://alm4dataverse.github.io/stable/cli/overview/) | Open-source Microsoft-ecosystem framework (MIT) for Azure DevOps and GitHub Actions | Configuration-driven export, numbered builds, dependency-ordered deployment, target settings, data, assets, hooks, setup and a CLI for editing and validating configuration | Your team still owns repositories, identities, provider permissions, tests, hooks, retention, recovery and branch policies |
| [Azure DevOps and Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/) | Microsoft provider | Repositories, branch policies, YAML pipelines, environments, approvals and checks, variable groups, service connections, artefacts and boards | Provider plan limits apply; you design and maintain pipeline logic and security |
| [GitHub Actions](https://docs.github.com/en/actions) and [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) | GitHub provider | Workflows, rulesets, environments, secrets and variables, OIDC, artefacts, Releases and required checks | Private-repository approval features depend on plan; you own workflow maintenance and supply-chain pinning |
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
| [Rnwood.Dataverse.Data.PowerShell](https://github.com/ALM4Dataverse/Rnwood.Dataverse.Data.PowerShell) | Open-source PowerShell module from the ALM4Dataverse project | Dataverse metadata, data and security operations in hooks, deployment scripts and test setup | Pin the module version, keep credentials out of scripts and review scripts like application code |
| [Azure Test Plans](https://learn.microsoft.com/en-us/azure/devops/test/overview) | Microsoft Azure DevOps service | Manual, exploratory and automated test plans for UAT and release evidence | Azure DevOps and licensing scope; a test plan doesn't automatically gate a pipeline |

## Identity, secrets and environment controls

| Tool | Owner or type | What it contributes | Boundaries to plan for |
| --- | --- | --- | --- |
| [Microsoft Entra workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) | Microsoft identity feature | Short-lived federated credentials for pipelines instead of stored cloud secrets | Provider and task support varies; scoped roles and audience checks still matter |
| [Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview) | Microsoft secret store | Central storage for credentials and environment values referenced by pipelines | Access needs a federated or managed identity, and not every pipeline feature loads Key Vault references |
| [Power Platform admin centre](https://learn.microsoft.com/en-us/power-platform/admin/admin-documentation) and [`pac admin`](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/admin) | Microsoft administration tools | Environment creation, settings, backups, restores, copies, resets, capacity and tenant controls | Not an application deployment workflow; keep administrator identities separate from deployment identities |
| [Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) | Microsoft platform feature | Commits maker changes from Dataverse environments to Azure DevOps or GitHub repositories | Source capture and sync, not a complete approval, packaging or deployment process; check batch, merge and file-size limits |
| [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals) and [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) | Provider controls | Branch protection, required checks, environment approvals, exclusive locks and deployment windows | Configuration differs by provider and plan; verify who can bypass it and keep evidence |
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
| [spkl](https://github.com/scottdurow/SparkleXrm/wiki/spkl) | Community .NET task runner | Deploys plug-ins, steps, web resources and other Dataverse components from project configuration | Not a Microsoft-supported product; pin the version and keep it within reviewed pipeline steps |
| [Power Platform Tools for Visual Studio Code](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.powerplatform-vscode) | Microsoft developer tooling | Authoring, packaging and environment operations from the editor | Convenience tooling for developers; not a substitute for controlled pipeline identities and approvals |

## Choosing and pinning building blocks

**Building blocks are not a pipeline by themselves.** Provider tasks and actions and
community tools are reusable pieces, but assembling them into a separate bespoke pipeline
in every application repository creates many large, drifting pipelines to maintain.
ALM4Dataverse's shared implementation and pinned `ref` model is what keeps lifecycle
behaviour consistent across many repositories;
[Scaling across repositories](scaling-across-repositories.md) covers that challenge in
depth.

**Pick one owner for each state.** Decide which tool owns source capture, which owns
packaging, which owns deployment and which owns evidence. Two overlapping tools that both
write solution versions or deployment pointers will disagree eventually. ALM4Dataverse is
the primary route this book implements; [Approaches compared](approach-comparison.md)
explains how custom Azure DevOps and GitHub routes differ on capability and extension.

**Match Microsoft first-party tools to the provider.** Power Platform Build Tools belong
to Azure DevOps and `microsoft/powerplatform-actions` belongs to GitHub. `pac` and the
Power Platform CLI work in both, and community tools such as Pester, Playwright, FakeXrmEasy
or XrmToolBox can complement either route if you pin and review them.

**Pin every executable dependency.** Pin `pac`, PowerShell modules, Python packages, Fabric
CLI, Node, NuGet packages, provider tasks and actions to reviewed versions or full commit
SHAs. Record resolved versions in the build manifest and dependency lock, and treat
upgrades as reviewed dependency changes. [Dependencies and pinning](dependencies-and-pinning.md)
covers the supply-chain detail.

**Test a community tool before it becomes load-bearing.** Check its licence, release
cadence, issue activity, security posture and whether a Microsoft-supported path exists.
Never let a community tool hold the only copy of source, state or evidence, and don't pass
it credentials broader than its job needs.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse composes Microsoft and community building blocks for you. It runs on
Azure DevOps or GitHub Actions, uses `pac` and the provider tasks or actions, pins
`pac`, Node, Azure CLI, Bicep, Terraform, Fabric CLI and PowerShell modules through
`alm-config.psd1` runtime settings, and lets hooks declare extra PowerShell modules in
`scriptDependencies`. Guided setup edits data, assets, modules, Fabric workspaces,
PnP templates, security assignments and identities; use `alm4d` commands for plans,
validation and automation. Don't add another tool to duplicate lifecycle steps
ALM4Dataverse already owns.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route this book uses and
recommends. The tables above catalogue building blocks rather than separate routes. The
custom routes are compared here by the provider primitives they supply natively and the
tool composition, packaging, security, ordering, evidence and test automation you would
build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Pipelines natively supplies YAML pipelines, numbered artefacts, environments with
approvals and checks, variable groups, service connections and a task marketplace. To
match ALM4Dataverse, you would assemble and maintain templates around Power Platform Build
Tools and `pac`, SolutionPackager or `pac solution` packaging, Configuration Migration
Tool or `pac data`, `PowerPlatformChecker@2`, Azure CLI, Bicep and Terraform tasks, PnP
PowerShell, pinned `ms-fabric-cli` or `fabric-cicd`, and test steps using Pester,
Playwright, Power Platform Playwright samples or API scripts. You would also own keeping
target values in variable groups or Key Vault, using federated service connections where
supported, pinning tasks, modules, CLIs and container images, ordering steps and retaining
tool versions and reports in the artefact.

### Custom GitHub Actions workflow

GitHub Actions natively supplies workflows, composite actions, rulesets, protected
environments, environment-scoped variables and secrets, OIDC federation and run artefacts
or Releases. To match ALM4Dataverse, you would assemble and maintain workflows around
`microsoft/powerplatform-actions` or `pac`, solution packaging, data steps, the solution
check action, the Azure login action with OIDC and Azure CLI, Bicep and Terraform, PnP
PowerShell, pinned `ms-fabric-cli` or `fabric-cicd`, and test steps using Pester,
Playwright, Power Platform Playwright samples or API scripts. You would also own pinning
every action to a full commit SHA, using environment-scoped variables and secrets, putting
deployment jobs behind protected environments, ordering steps and uploading reports and
evidence as workflow artefacts.

## References and implementation resources

- [Overview of tools and apps used for ALM in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) - Microsoft's summary of Configuration Migration Tool, PowerShell, DevOps, SolutionPackager, Package Deployer and PAC CLI roles.
- [Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction), [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider automation.
- [SolutionPackager](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), [Package Deployer](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool), [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) and [Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - build, package, data and quality tools.
- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) and [Testing tools for client-side development](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/testing-tools-client) - Microsoft guidance on test tooling and community frameworks such as FakeXrmEasy.
- [Power Platform Playwright samples](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview), [Playwright](https://playwright.dev/), [Pester](https://pester.dev/) and [FakeXrmEasy](https://github.com/DynamicsValue/fake-xrm-easy) - test automation building blocks. Power Apps Test Engine is deprecated in favour of Power Platform Playwright.
- [Fabric CLI](https://microsoft.github.io/fabric-cli/), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/), [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) and [Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) - Fabric and Power BI deployment building blocks.
- [Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform](https://developer.hashicorp.com/terraform), [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/) and [PnP PowerShell](https://pnp.github.io/powershell/) - adjacent technology tooling.
- [XrmToolBox](https://www.xrmtoolbox.com/), [spkl](https://github.com/scottdurow/SparkleXrm/wiki/spkl) and [Rnwood.Dataverse.Data.PowerShell](https://github.com/ALM4Dataverse/Rnwood.Dataverse.Data.PowerShell) - community and open-source developer tools.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview) and [Power Platform admin centre](https://learn.microsoft.com/en-us/power-platform/admin/admin-documentation) - identity, secrets and environment administration.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Approaches compared](approach-comparison.md)
- [ALM4Dataverse implementation setup](implementation-setup.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Builds, packages and release artefacts](build-and-artifacts.md)
- [Testing and validation](testing-validation.md)
- [Security, governance and operations](security-governance.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md)
