---
description: "How to version, capture, apply and verify SharePoint PnP provisioning templates and site artefacts through enterprise Dataverse ALM with least privilege."
---

# SharePoint templates and site artefacts in ALM

SharePoint site content and provisioning templates aren't Dataverse solution components. A PnP provisioning template can define lists, pages, web parts, terms and other site artefacts, but applying it depends on the target site URL, tenant permissions and existing site state. Treat template sets as versioned deployment artefacts with explicit ownership and verification. They're part of your application, even if they live outside the solution.

## Why SharePoint templates need a deliberate release path

SharePoint provisioning is idempotent only when the template and target are designed for it. Common problems include:

- Site URLs, tenant identifiers or credentials are hard-coded into templates or shared configuration.
- A template overwrites content that users or another process changed after the last release.
- The pipeline identity lacks SharePoint permissions or uses a broad tenant-wide grant.
- Templates are edited in a live site without a matching repository source change.

Applying a template twice should repair drift, not undo someone's work. The fix isn't a cleverer script; it's treating templates as release artefacts.

## Techniques that work across tools

**Keep templates in source control.** Capture or author PnP templates as files in the application repository, review changes like application code and record which template version reached each environment. If it only exists in the live site, you can't review it or roll it back.

**Supply site URLs and credentials per target.** Use Azure DevOps variable groups, GitHub environment variables or secret stores for site URLs and authentication. Grant only the SharePoint and Microsoft Graph permissions the template handlers require, preferably using a federated identity rather than stored credentials.

**Validate templates and order deployment.** Validate template syntax and required inputs during the build, then apply templates relative to solution deployment: prerequisites before import and dependent site changes after. Make repeated runs safe for the template's scope, and test in a disposable site before applying to production.

**Verify the site after provisioning.** Check pages, lists, permissions, web parts and external connections. Record the applied template version, target site and any manual prerequisites such as site creation or term store setup. A green pipeline only proves the template applied, not that the site works.

![SharePoint template release flow from reviewed PnP template through packaged artefact to application against a target site and verification of site content and permissions](../assets/diagrams/sharepoint-template-release.svg)

*Figure 1. Package the PnP template with the release, apply it to the target site with scoped identity and permissions, then verify the provisioned content.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse brings SharePoint site provisioning into the same release path as solutions. It packages PnP template sets at BUILD and applies them at DEPLOY after checking the module, federation and sets; each set needs at least one top-level XML and is packaged automatically.

To configure this, add each set in guided setup's **Configure SharePoint PnP templates** step (or under `sharepointpnp` in `alm-config.psd1`) with a unique `name`, repository `path` and a site URL from its own or the top-level `siteUrlEnvironmentVariable` (default `SHAREPOINT_SITE_URL`, supplied per target).

Set `export = $false` to opt out of export. Pin a PnP.PowerShell version that supports federated identity in `scriptDependencies`; the Entra app needs `Sites.FullControl.All`, or `Sites.Selected` plus per-site access. For more information see [SharePoint PnP templates](https://alm4dataverse.github.io/stable/usage/sharepoint-pnp-templates/).

## Implementing this in your own Azure DevOps or GitHub pipelines

PnP PowerShell connects with a federated token on either platform. The site URL and identity come from platform configuration, not the repository.

```yaml
# GitHub Actions — PnP exchanges the GitHub id token directly; no Azure login task
permissions: { id-token: write, contents: read }
steps:
  - run: |
      Install-Module PnP.PowerShell -RequiredVersion 3.4.0 -Scope CurrentUser -Force
      Connect-PnPOnline -Url $env:SHAREPOINT_SITE_URL -ClientId $env:AZURE_CLIENT_ID -Tenant $env:AZURE_TENANT_ID -FederatedIdentity
      Invoke-PnPSiteTemplate -Path ./sharepoint/contoso-site.xml
    shell: pwsh
    env:
      SHAREPOINT_SITE_URL: ${{ vars.SHAREPOINT_SITE_URL }}
      AZURE_CLIENT_ID: ${{ vars.AZURE_CLIENT_ID }}
      AZURE_TENANT_ID: ${{ vars.AZURE_TENANT_ID }}
```

```yaml
# Azure DevOps — the service connection supplies the federated token
- task: AzurePowerShell@5
  inputs:
    azureSubscription: 'SharePoint-Deploy'
    azurePowerShellVersion: latestVersion
    ScriptType: InlineScript
    Inline: |
      Install-Module PnP.PowerShell -RequiredVersion 3.4.0 -Scope CurrentUser -Force
      Connect-PnPOnline -Url $env:SHAREPOINT_SITE_URL -FederatedIdentity
      Invoke-PnPSiteTemplate -Path ./sharepoint/contoso-site.xml
  env:
    SHAREPOINT_SITE_URL: $(SHAREPOINT_SITE_URL)
```

The Entra app's federated credential must trust the repository's issuer and subject. Grant `Sites.FullControl.All`, or `Sites.Selected` plus a per-site grant for `Invoke-PnPSiteTemplate`, and add Graph permissions only where handlers need them. Token refresh during long provisioning and per-site grants are preparatory runbook work. Verify the result in the target site, because preview comparison lists template files without comparing live content.

## References and implementation resources

- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html) and [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html) - capture and apply provisioning templates.
- [Provisioning templates in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) - how templates fit site design.
- [SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) and [Customise SharePoint site permissions](https://learn.microsoft.com/en-us/sharepoint/customize-sharepoint-site-permissions) - least-privilege access for deployment identities.
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference) - application permissions used by template handlers.
- [SharePoint Framework overview](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) - authoring custom SharePoint components as code.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform orchestration around SharePoint steps.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Components and platforms](../components-and-platforms.md)
- [Delivery pipeline](../delivery-pipeline.md)
- [Data, assets and hooks](../data-assets-hooks.md)
- [Solutions and packages in ALM](../artifacts/solutions-and-packages.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [Power Pages sites in ALM](../artifacts/power-pages-sites.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Deployment hooks and scripts](../artifacts/deployment-hooks-scripts.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
- [Securing the release supply chain](../release-supply-chain.md)
- [Operations and security](../operations.md)
