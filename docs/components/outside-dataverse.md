---
description: "Release Fabric and Power BI workspaces, Azure infrastructure and SharePoint templates alongside Power Platform solutions, in order and properly checked."
---

# Fabric, Azure and SharePoint

Plenty of applications depend on things that aren't in Dataverse at all. Put them in the same reviewed source and the same numbered build. They still have their own state, their own permissions and their own ways to fail, and none of them rolls back when a solution import does.

## Microsoft Fabric and Power BI

This covers workspace items stored in Fabric Git format. Power BI components inside a Dataverse solution travel with [the solution](../solutions.md).

- **Target values leak into item definitions.** Workspace IDs, lakehouse and warehouse IDs, connection IDs and endpoint settings point at development unless they're replaced per environment at deployment time.
- **Deployment publishes definitions, not data.** Lakehouse, warehouse and SQL data, shortcuts, connections, schedules, refresh, row-level security members and some permissions aren't deployed with the item definitions. A green deployment doesn't prove the report shows current or correct data.
- **Clean-up is destructive.** Removing items that no longer exist in source can delete work from a shared workspace. Orphan removal needs an explicit item-type scope and a workspace dedicated to the repository.
- **Git integration isn't a delivery pipeline by itself.** Connecting a workspace to Git captures source changes, but it doesn't give you build-once artefacts, approvals or evidence. Built-in Fabric deployment pipelines add stages and deployment history, but may not fit your custom gates or the way you release Dataverse solutions and other assets together.
- **Identity and tenant settings are separate from Dataverse.** The deployment identity needs Contributor access to each target workspace, and a Fabric administrator must allow service principals to call Fabric public APIs. Creating workspaces or connections automatically needs additional tenant settings.

Supply target workspace GUIDs and parameter values from each target's Azure DevOps or GitHub variables or secrets. With fabric-cicd conventions, `parameter.yml` uses `$ENV:NAME` tokens and the target environment name selects the right mappings. Every environment that deploys the workspace, including a BUILD validation environment when it deploys Fabric content, needs those values.

**Validate scope and destructive settings before changing the target.** Check parameter tokens and workspace GUIDs before invoking the CLI. Keep `unpublish` off unless the workspace is dedicated to this repository and `itemTypes` is explicit. Review item-type scope when adding notebooks, data pipelines or lakehouses so a deployment doesn't publish or remove more than intended.

![Fabric and Power BI workspace release flow from Git-format source through pinned build, artefact, target workspace parameters and verified deployment](../assets/diagrams/fabric-workspace-release.svg)

*Figure 1. Fabric and Power BI items deploy from Git-format definitions to a selected target workspace, with target-specific parameters and post-deployment verification.*

### Can a manager trust the report?

Suppose a release changes a regional sales report. Add one test order in the North region. Check the target workspace, semantic model connection and last successful refresh. Sign in as the North manager: the total should include the order. Sign in as the South manager: it must be absent. A workspace administrator seeing the right total proves neither restriction.

## Azure infrastructure

- Terraform state or plan files end up in source control or a build artefact, exposing sensitive values or causing concurrent runs to corrupt state.
- Environment-specific subscription IDs, location, parameters or secrets are written into shared files.
- A pipeline uses a broad credential instead of a least-privilege identity.
- A module changes before a dependent solution is ready, or runs after import when the solution expected it first.

**Keep modules in version control and state remote.** Store Bicep files or Terraform root modules in Git, pin Terraform plugin and CLI versions, and use a protected remote state backend with locking and separate state for each target. Never package Terraform state, plans, variable files or credentials as deployment assets. State files aren't release artefacts, and they've got no business in a package.

**Validate before deploying.** Run Bicep lint or validation and Terraform format, init and validate against pinned tool versions during the build. Review plans for production before applying. Use a disposable non-production target for integration checks. A plan you haven't read isn't validation.

**Use least-privilege federated or managed identities.** Grant the pipeline identity only the roles and scope needed for the configured modules. Keep state storage and recovery ownership explicit, and record which module version and parameter set reached each environment.

**Order infrastructure relative to solutions.** Deploy prerequisites before solution import; run dependent Azure or DNS changes after as appropriate. Test reruns and partial failures, because Azure changes may already have applied when a later step fails. A failed pipeline doesn't mean Azure quietly undid everything for you.

![Release order showing infrastructure deployed and verified before the Dataverse solution import, with separate non-transactional failure and recovery paths](../assets/diagrams/infrastructure-and-solution-order.svg)

*Figure 2. Deploy and verify Azure infrastructure before solution import; the two layers have separate state, tooling and recovery paths.*

## SharePoint templates

- Site URLs, tenant identifiers or credentials are hard-coded into templates or shared configuration.
- A template overwrites content that users or another process changed after the last release.
- The pipeline identity lacks SharePoint permissions or uses a broad tenant-wide grant.
- Templates are edited in a live site without a matching repository source change.

**Supply site URLs and credentials per target.** Use Azure DevOps variable groups, GitHub environment variables or secret stores for site URLs and authentication. Grant only the SharePoint and Microsoft Graph permissions the template handlers require, preferably using a federated identity rather than stored credentials.

**Verify the site after provisioning.** Check pages, lists, permissions, web parts and external connections. Record the applied template version, target site and any manual prerequisites such as site creation or term store setup. A green pipeline only proves the template applied, not that the site works.

![SharePoint template release flow from reviewed PnP template through packaged artefact to application against a target site and verification of site content and permissions](../assets/diagrams/sharepoint-template-release.svg)

*Figure 3. Package the PnP template with the release, apply it to the target site with scoped identity and permissions, then verify the provisioned content.*

### What can the template overwrite?

Try a second application after a site owner adds a paragraph to the home page. If the release owns only the case library and its columns, exclude the page from the template. Change a managed column in the test site, reapply the template and verify both the repaired column and the untouched paragraph. Prefer `Sites.Selected` with the required site grant where the handlers support it.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add a Power BI or Fabric workspace](https://alm4dataverse.github.io/stable/usage/powerbi-fabric/). DEPLOY publishes workspaces after solutions and data. Leave `unpublish` off until you know exactly what it would remove. Only public cloud has been verified, and Environment Analysis compares files, not the live workspace.

[Add a Bicep or Terraform module](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/). By default DEPLOY applies modules before it imports solutions, so Azure changes can outlive a failed import. Terraform runs with `apply -auto-approve`: a release approval doesn't bind it to a plan somebody reviewed. If you need that, use a separate gated step.

[Add a SharePoint PnP template](https://alm4dataverse.github.io/stable/usage/sharepoint-pnp-templates/). Prefer `Sites.Selected` with access to each site. `Sites.FullControl.All` gives the deployment identity every site in the tenant.

## References and implementation resources

- [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) - platform source control and promotion options.
- [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview) - Terraform workflow and remote state.
- [PnP PowerShell](https://pnp.github.io/powershell/) - capture and apply provisioning templates.

## Related reading

- [Configuration data, assets and hooks](../data-assets-hooks.md): order everything around the import.
- [Identities and access](../deployment-identities.md): separate permissions for each service.
- [Recovery](../recovery.md): plan for a half-finished release.
