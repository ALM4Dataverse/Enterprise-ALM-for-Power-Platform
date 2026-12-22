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

## What can the template overwrite?

**Keep templates in source control.** Capture or author PnP templates as files in the application repository, review changes like application code and record which template version reached each environment. If it only exists in the live site, you can't review it or roll it back.

**Supply site URLs and credentials per target.** Use Azure DevOps variable groups, GitHub environment variables or secret stores for site URLs and authentication. Grant only the SharePoint and Microsoft Graph permissions the template handlers require, preferably using a federated identity rather than stored credentials.

**Validate templates and order deployment.** Validate template syntax and required inputs during the build, then apply templates relative to solution deployment: prerequisites before import and dependent site changes after. Make repeated runs safe for the template's scope, and test in a disposable site before applying to production.

**Verify the site after provisioning.** Check pages, lists, permissions, web parts and external connections. Record the applied template version, target site and any manual prerequisites such as site creation or term store setup. A green pipeline only proves the template applied, not that the site works.

Try a second application after a site owner adds a paragraph to the home page. If the release owns only the case library and its columns, exclude the page from the template. Change a managed column in the test site, reapply the template and verify both the repaired column and the untouched paragraph. Prefer `Sites.Selected` with the required site grant where the handlers support it.

![SharePoint template release flow from reviewed PnP template through packaged artefact to application against a target site and verification of site content and permissions](../assets/diagrams/sharepoint-template-release.svg)

*Figure 1. Package the PnP template with the release, apply it to the target site with scoped identity and permissions, then verify the provisioned content.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse brings SharePoint site provisioning into the same release path as solutions. It packages PnP template sets at BUILD and applies them at DEPLOY after checking the module, federation and sets; each set needs at least one top-level XML and is packaged automatically.

To configure this, add each set in guided setup's **Configure SharePoint PnP templates** step (or under `sharepointpnp` in `alm-config.psd1`) with a unique `name`, repository `path` and a site URL from its own or the top-level `siteUrlEnvironmentVariable` (default `SHAREPOINT_SITE_URL`, supplied per target).

Set `export = $false` to opt out of export. Pin a PnP.PowerShell version that supports federated identity in `scriptDependencies`; the Entra app needs `Sites.Selected` plus per-site access, or `Sites.FullControl.All` where necessary. For more information see [SharePoint PnP templates](https://alm4dataverse.github.io/stable/usage/sharepoint-pnp-templates/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Use an authorised Azure DevOps service connection or GitHub Actions federated trust with a pinned PnP.PowerShell version supporting that identity path. Verify the tenant and site before `Invoke-PnPSiteTemplate`. Prepare the per-site grant separately and check whether individual handlers need additional Graph permissions.

Run against a disposable site twice, including a user edit between runs. Compare the intended lists, pages and permissions with the result. If a handler would overwrite user-owned content, remove it from the template or obtain a separate decision before applying it.

## References and implementation resources

- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html) and [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html) - capture and apply provisioning templates.
- [Provisioning templates in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) - how templates fit site design.
- [SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) and [Customise SharePoint site permissions](https://learn.microsoft.com/en-us/sharepoint/customize-sharepoint-site-permissions) - least-privilege access for deployment identities.
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference) - application permissions used by template handlers.
- [SharePoint Framework overview](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) - authoring custom SharePoint components as code.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform orchestration around SharePoint steps.

## Related reading

- [Deployment identities, authentication, and credential lifecycle](../deployment-identities.md)
- [Data, configuration and hooks in a release](../data-assets-hooks.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
