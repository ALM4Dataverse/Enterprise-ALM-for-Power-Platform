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

## Bind definitions to the right workspace

**Keep Fabric Git-format source in the application repository.** Save Power BI projects as PBIP folders, or connect the development workspace to Git and commit its `<ItemName>.<ItemType>` folders. Review semantic model and report changes like application code. Edit in a development workspace, not production. Fabric Git integration or a deliberate export step brings source into the repository; ALM4Dataverse doesn't export Fabric items automatically.

**Keep definitions apart from environment values.** Store only workspace labels, repository paths, item scopes and variable names in shared configuration.

Supply target workspace GUIDs and parameter values from each target's Azure DevOps or GitHub variables or secrets. With fabric-cicd conventions, `parameter.yml` uses `$ENV:NAME` tokens and the target environment name selects the right mappings. Every environment that deploys the workspace, including a BUILD validation environment when it deploys Fabric content, needs those values.

**Pin the tools and build once.** Pin the Fabric CLI (`ms-fabric-cli`), the `fabric-cicd` package where you call it directly, and the Python runtime. Validate workspace folders, item scopes and parameter files during BUILD, package the folders into the release artefact and deploy that exact artefact. Never export or regenerate workspace content in a deployment stage.

**Order workspace deployment deliberately.** Deploy prerequisite Azure or Dataverse artefacts, solutions, configuration data and apps first, then publish the workspace definitions, then run verification. Data loads, scheduled refresh and semantic model refresh stay separate operational steps. In ALM4Dataverse, Fabric workspaces deploy after solutions, data, Power Pages and CMR apps and before post-deployment hooks.

**Validate scope and destructive settings before changing the target.** Check parameter tokens and workspace GUIDs before invoking the CLI. Keep `unpublish` off unless the workspace is dedicated to this repository and `itemTypes` is explicit. Review item-type scope when adding notebooks, data pipelines or lakehouses so a deployment doesn't publish or remove more than intended.

**Verify the result separately from the deployment.** After deployment, check that the expected items exist, that parameters and connections resolve to the target, that permissions and row-level security are correct, and that data refresh and key reports work for a representative user. Record the source commit, build identity, workspace target, tool version, item scope and variable names in evidence; never record secret values.

## Can a supervisor trust the report?

For build 184, close a test case in one team. Check the target workspace, semantic model connection and last successful refresh. Sign in as that team's supervisor: the category total should increase by one. Sign in as a supervisor with no access to that team: the case must be absent. A workspace administrator seeing the right total proves neither restriction.

Keep the refresh time, filters, expected and observed totals with the build record. For deployment and comparison tool choices see the [catalogue](../tools-and-building-blocks.md#adjacent-technology-building-blocks).

![Fabric and Power BI workspace release flow from Git-format source through pinned build, artefact, target workspace parameters and verified deployment](../assets/diagrams/fabric-workspace-release.svg)

*Figure 1. Fabric and Power BI items deploy from Git-format definitions to a selected target workspace, with target-specific parameters and post-deployment verification.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse deploys Microsoft Fabric and Power BI workspaces as part of the same numbered build as your solutions. It packages workspace folders at BUILD and publishes definitions at DEPLOY, after solutions and data and before `postDeploy` hooks, passing the environment name to `$ENV:` parameters.

To configure this, add each workspace in guided setup's **Configure Power BI and Fabric workspaces** step (or under `fabric.workspaces` in `alm-config.psd1`) with a `name`, repository `path`, the `workspaceIdEnvironmentVariable` holding the target GUID, optional `itemTypes` and `parameterFile`, and `unpublish` (default `$false`; keep it off unless removal is scoped).

Pin the tool with `fabricCliVersion`. Only public cloud is verified, and comparison lists folders rather than live workspaces. For more information see [deploying Power BI and Fabric workspaces](https://alm4dataverse.github.io/stable/usage/powerbi-fabric/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Use an Azure DevOps `AzureCLI@2` task with a scoped service connection or a GitHub Actions job with `azure/login` and a configured federated identity. Pin the Fabric CLI, authenticate it using the supported Azure CLI session and run `fab deploy` against the verified workspace definition. Resolve the workspace ID and parameter mappings from protected target settings.

Check the destination before publishing. Keep removal of unlisted items off in a shared workspace. Verify the data source, refresh and restricted view after publishing. A successful definition upload doesn't tell you which data a user can see.

## References and implementation resources

- [Power BI and Fabric workspaces in ALM4Dataverse](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/usage/powerbi-fabric.md), [guided setup](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/setup/fabric.md), [configuration reference](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/config/alm-config.md#power-bi-and-fabric-workspaces) and [Fabric CLI commands](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/docs/cli/fabric.md) - ALM4Dataverse support for workspace-scoped Power BI and Fabric deployment.
- [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration), [Fabric deployment pipelines](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines) and [deployment pipelines best practices](https://learn.microsoft.com/en-us/power-bi/create-reports/deployment-pipelines-best-practices) - platform source control and promotion options.
- [Power BI projects (PBIP) overview](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [deploy Power BI projects with fabric-cicd](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-deploy-fabric-cicd) - project format and automated deployment.
- [Microsoft Fabric CLI](https://microsoft.github.io/fabric-cli/), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/) and [local fabric-cicd deployment tutorial](https://learn.microsoft.com/en-us/fabric/cicd/tutorial-fabric-cicd-local) - pinned deployment tooling and parameters.
- [Workspace roles in Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces) and [Developer tenant settings](https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer) - Contributor access and service-principal permissions.
- [ALM Toolkit](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) and [Tabular Editor](https://tabulareditor.com/) - community semantic model comparison and authoring tools.
- [Tools and building blocks for Power Platform enterprise ALM](../tools-and-building-blocks.md) - the guide's wider tool catalogue.

## Related reading

- [Environment-specific settings, values and secrets](../settings-and-secrets.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
- [Power Platform ALM governance and operations](../governance-and-operations.md)
