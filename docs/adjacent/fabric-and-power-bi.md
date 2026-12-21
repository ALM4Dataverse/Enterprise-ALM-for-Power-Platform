---
description: "How to version, build and deploy workspace-scoped Microsoft Fabric and Power BI items alongside Dataverse solutions as part of enterprise ALM."
---

# Microsoft Fabric and Power BI in ALM

Real-world Power Platform systems rarely stop at Dataverse. They show insight through Power BI reports and semantic models, and increasingly use Microsoft Fabric notebooks, lakehouses, warehouses and data pipelines to prepare the data behind them. Those items are workspace-scoped and have their own source format, Git integration, deployment tools and permissions.

They aren't Dataverse solution components, so a solution import won't publish them. Managing them as release artefacts alongside solutions gives you one reviewed source, one build identity and one approval trail.

Workspace-scoped Fabric and Power BI items stored in Fabric Git format, such as `.pbip` projects or workspace items committed as `<ItemName>.<ItemType>` folders, need their own release path. Power BI components stored inside Dataverse solutions remain solution components and follow [Solutions and packages](../artifacts/solutions-and-packages.md).

## Why Fabric and Power BI need a release path

Workspace deployment has its own failure modes. Most of them appear when a team treats the live workspace as the source of truth and asks a person to republish it.

- **Target values leak into item definitions.** Workspace IDs, lakehouse and warehouse IDs, connection IDs and endpoint settings point at development unless they're replaced per environment at deployment time.
- **Deployment publishes definitions, not data.** Lakehouse, warehouse and SQL data, shortcuts, connections, schedules, refresh, row-level security members and some permissions aren't deployed with the item definitions. A green deployment doesn't prove the report shows current or correct data.
- **Clean-up is destructive.** Removing items that no longer exist in source can delete work from a shared workspace. Orphan removal needs an explicit item-type scope and a workspace dedicated to the repository.
- **Git integration isn't a delivery pipeline by itself.** Connecting a workspace to Git captures source changes, but it doesn't give you build-once artefacts, approvals or evidence. Built-in Fabric deployment pipelines add stages and deployment history, but may not fit your custom gates or the way you release Dataverse solutions and other assets together.
- **Identity and tenant settings are separate from Dataverse.** The deployment identity needs Contributor access to each target workspace, and a Fabric administrator must allow service principals to call Fabric public APIs. Creating workspaces or connections automatically needs additional tenant settings.

## Techniques that work across tools

**Keep Fabric Git-format source in the application repository.** Save Power BI projects as PBIP folders, or connect the development workspace to Git and commit its `<ItemName>.<ItemType>` folders. Review semantic model and report changes like application code. Edit in a development workspace, not production. Fabric Git integration or a deliberate export step brings source into the repository; ALM4Dataverse doesn't export Fabric items automatically.

**Keep definitions apart from environment values.** Store only workspace labels, repository paths, item scopes and variable names in shared configuration.

Supply target workspace GUIDs and parameter values from each target's Azure DevOps or GitHub variables or secrets. With fabric-cicd conventions, `parameter.yml` uses `$ENV:NAME` tokens and the target environment name selects the right mappings. Every environment that deploys the workspace, including a BUILD validation environment when it deploys Fabric content, needs those values.

**Pin the tools and build once.** Pin the Fabric CLI (`ms-fabric-cli`), the `fabric-cicd` package where you call it directly, and the Python runtime. Validate workspace folders, item scopes and parameter files during BUILD, package the folders into the release artefact and deploy that exact artefact. Never export or regenerate workspace content in a deployment stage.

**Order workspace deployment deliberately.** Deploy prerequisite Azure or Dataverse artefacts, solutions, configuration data and apps first, then publish the workspace definitions, then run verification. Data loads, scheduled refresh and semantic model refresh stay separate operational steps. In ALM4Dataverse, Fabric workspaces deploy after solutions, data, Power Pages and CMR apps and before post-deployment hooks.

**Validate scope and destructive settings before changing the target.** Check parameter tokens and workspace GUIDs before invoking the CLI. Keep `unpublish` off unless the workspace is dedicated to this repository and `itemTypes` is explicit. Review item-type scope when adding notebooks, data pipelines or lakehouses so a deployment doesn't publish or remove more than intended.

**Verify the result separately from the deployment.** After deployment, check that the expected items exist, that parameters and connections resolve to the target, that permissions and row-level security are correct, and that data refresh and key reports work for a representative user. Record the source commit, build identity, workspace target, tool version, item scope and variable names in evidence; never record secret values.

## Tools and building blocks

| Tool | Type | What it contributes | Watch for |
| --- | --- | --- | --- |
| [Fabric CLI](https://microsoft.github.io/fabric-cli/) (`ms-fabric-cli`, `fab`) | Microsoft CLI | Runs workspace deployments with `fab deploy`, backed by `fabric-cicd` | Pin the version; authenticate with the pipeline identity; definitions only |
| [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/) | Microsoft open-source Python library | Automates workspace item deployment and `$ENV:` parameter replacement | Pin the package; you own the orchestration and evidence |
| [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) | Microsoft platform feature | Connects a workspace to an Azure DevOps or GitHub repository and commits item source | Source capture, not approval, packaging or deployment evidence |
| [Fabric deployment pipelines](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines) | Microsoft platform feature | Promotes workspace content through built-in stages | Check stage controls, approval evidence and fit with multi-asset releases |
| [Power BI projects (PBIP)](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) | Microsoft authoring format | Stores semantic model and report definitions as reviewable source files | Environment values still need parameterisation; publishing definitions doesn't refresh data |
| [ALM Toolkit](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) | Open-source community tool from the Microsoft Analysis Services repository | Compares and deploys semantic model changes across workspaces | Community-maintained and not a Microsoft-supported product; not a release pipeline |
| [Tabular Editor](https://tabulareditor.com/) | Community and commercial semantic model tool | Authors and manages tabular models with productivity features | Not pipeline orchestration; check licence and edition for team use |
| [Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) or [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) | Microsoft automation building blocks | Orchestrate the solution side of the same release | ALM4Dataverse deploys configured workspaces in its ordered release; custom routes add a separate Fabric step |

[Tools and building blocks](../tools-and-building-blocks.md) catalogues the wider set of
Microsoft and community tools used across the guide.

![Fabric and Power BI workspace release flow from Git-format source through pinned build, artefact, target workspace parameters and verified deployment](../assets/diagrams/fabric-workspace-release.svg)

*Figure 1. Fabric and Power BI items deploy from Git-format definitions to a selected target workspace, with target-specific parameters and post-deployment verification.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse deploys Microsoft Fabric and Power BI workspaces as part of the same numbered build as your solutions. It packages workspace folders at BUILD and publishes definitions at DEPLOY, after solutions and data and before `postDeploy` hooks, passing the environment name to `$ENV:` parameters.

To configure this, add each workspace in guided setup's **Configure Power BI and Fabric workspaces** step (or under `fabric.workspaces` in `alm-config.psd1`) with a `name`, repository `path`, the `workspaceIdEnvironmentVariable` holding the target GUID, optional `itemTypes` and `parameterFile`, and `unpublish` (default `$false`; keep it off unless removal is scoped).

Pin the tool with `fabricCliVersion`. Only public cloud is verified, and comparison lists folders rather than live workspaces. For more information see [deploying Power BI and Fabric workspaces](https://alm4dataverse.github.io/stable/usage/powerbi-fabric/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Publishing a Fabric workspace is a pinned CLI and a deployment configuration file. Platform variables supply the target workspace and the environment name that selects parameter mappings.

```yaml
# GitHub Actions — Azure CLI sign-in, then fab deploy the reviewed workspace folders
permissions: { id-token: write, contents: read }
steps:
  - uses: azure/login@<full-commit-sha>
    with:
      client-id: ${{ vars.AZURE_CLIENT_ID }}
      tenant-id: ${{ vars.AZURE_TENANT_ID }}
      subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
  - run: |
      pip install ms-fabric-cli==1.9.0
      fab auth login --azure-cli
      fab deploy --config ./fabric/config.yml --target_env $env:ALM_ENVIRONMENT_NAME --force
    shell: pwsh
```

```yaml
# Azure DevOps — AzureCLI@2 authenticates, fab deploy publishes the same artefact
- task: AzureCLI@2
  inputs:
    azureSubscription: 'Fabric-Deploy'
    scriptType: ps
    scriptLocation: inlineScript
    inlineScript: |
      pip install ms-fabric-cli==1.9.0
      fab auth login --azure-cli
      fab deploy --config ./fabric/config.yml --target_env $env:ALM_ENVIRONMENT_NAME --force
```

Workspace GUIDs and `$ENV:` parameter values come from platform variables, never repository files. Keep `unpublish` and orphan removal off unless the workspace is dedicated to the repository and `itemTypes` is explicit. The deployment identity needs Contributor on each workspace plus the tenant setting that lets service principals call Fabric APIs. Deployment publishes definitions only: data loads, refresh schedules and row-level security are separate steps with their own evidence.

## References and implementation resources

- [Power BI and Fabric workspaces in ALM4Dataverse](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/usage/powerbi-fabric.md), [guided setup](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/setup/fabric.md), [configuration reference](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/config/alm-config.md#power-bi-and-fabric-workspaces) and [Fabric CLI commands](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/cli/fabric.md) - ALM4Dataverse support for workspace-scoped Power BI and Fabric deployment.
- [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration), [Fabric deployment pipelines](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines) and [deployment pipelines best practices](https://learn.microsoft.com/en-us/power-bi/create-reports/deployment-pipelines-best-practices) - platform source control and promotion options.
- [Power BI projects (PBIP) overview](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [deploy Power BI projects with fabric-cicd](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-deploy-fabric-cicd) - project format and automated deployment.
- [Microsoft Fabric CLI](https://microsoft.github.io/fabric-cli/), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/) and [local fabric-cicd deployment tutorial](https://learn.microsoft.com/en-us/fabric/cicd/tutorial-fabric-cicd-local) - pinned deployment tooling and parameters.
- [Workspace roles in Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces) and [Developer tenant settings](https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer) - Contributor access and service-principal permissions.
- [ALM Toolkit](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) and [Tabular Editor](https://tabulareditor.com/) - community semantic model comparison and authoring tools.
- [Tools and building blocks for Power Platform enterprise ALM](../tools-and-building-blocks.md) - the guide's wider tool catalogue.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Adjacent technologies in enterprise ALM](../adjacent-technologies.md)
- [Components and platforms](../components-and-platforms.md)
- [Delivery pipeline](../delivery-pipeline.md)
- [Operations and security](../operations.md)
- [Tools and building blocks for Power Platform enterprise ALM](../tools-and-building-blocks.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [SharePoint templates and site artefacts in ALM](sharepoint-templates.md)
- [Data, assets and hooks](../data-assets-hooks.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Testing and validation](../testing-validation.md)
- [Approvals and promotion](../approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
