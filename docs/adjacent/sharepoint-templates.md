---
description: "How to version, capture, apply and verify SharePoint PnP provisioning templates and site artefacts through enterprise Dataverse ALM with least privilege."
---

# SharePoint templates and site artefacts in ALM

SharePoint site content and provisioning templates aren't Dataverse solution components.
A PnP provisioning template can define lists, pages, web parts, terms and other site
artefacts, but applying it depends on the target site URL, tenant permissions and existing
site state. Treat template sets as versioned deployment artefacts with explicit ownership
and verification. They're part of your application, even if they live outside the solution.

## Why SharePoint templates need a deliberate release path

SharePoint provisioning is idempotent only when the template and target are designed for
it. Common problems include:

- Site URLs, tenant identifiers or credentials are hard-coded into templates or shared
  configuration.
- A template overwrites content that users or another process changed after the last
  release.
- The pipeline identity lacks SharePoint permissions or uses a broad tenant-wide grant.
- Templates are edited in a live site without a matching repository source change.

If you've ever applied a template twice and watched it undo someone's work, you know the
pain. The fix isn't a cleverer script; it's treating templates as proper release artefacts.

## Techniques that work across tools

**Keep templates in source control.** Capture or author PnP templates as files in the
application repository, review changes like application code and record which template
version reached each environment. If it only exists in the live site, you can't review it
or roll it back.

**Supply site URLs and credentials per target.** Use provider environment variables,
variable groups or secret stores for site URLs and authentication. Grant only the
SharePoint and Microsoft Graph permissions the template handlers require, preferably using
a federated identity rather than stored credentials.

**Validate templates and order deployment.** Validate template syntax and required inputs
during the build, then apply templates relative to solution deployment: prerequisites
before import and dependent site changes after. Make repeated runs safe for the template's
scope, and test in a disposable site before applying to production.

**Verify the site after provisioning.** Check pages, lists, permissions, web parts and
external connections. Record the applied template version, target site and any manual
prerequisites such as site creation or term store setup. A green pipeline only proves the
template applied, not that the site works.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Declare template sets in `alm-config.psd1` under `sharepointpnp` (guided
setup's **Configure SharePoint PnP templates** step): each set needs a unique
`name` and repository `path`, resolves its site URL from its own or the top-level
`siteUrlEnvironmentVariable` (default `SHAREPOINT_SITE_URL`, supplied per target
in provider configuration), and `export = $false` opts a set out of export.
BUILD packages the folders automatically — no `assets` repetition needed — and
requires at least one top-level XML per set; DEPLOY checks module, federation
and sets before applying anything. PnP.PowerShell 3.4.0+ pinned in
`scriptDependencies`, and the Entra app needs `Sites.FullControl.All` (or
`Sites.Selected` plus per-site access). See
[SharePoint PnP templates](https://alm4dataverse.github.io/stable/usage/sharepoint-pnp-templates/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Templates apply through a script step; the pipeline's real work is identity — federation and SharePoint permissions prepared beforehand.

```yaml
# GitHub Actions — federation-first PnP session, variables from the environment
permissions: { id-token: write, contents: read }
jobs:
  deploy:
    environment: PROD
    runs-on: windows-latest
    steps:
      - run: ./scripts/apply-sharepoint-templates.ps1 -SiteUrl $env:SHAREPOINT_SITE_URL
        shell: pwsh   # your script: Connect-PnPOnline with federated/cert auth, then Invoke-PnPSiteTemplate
```

```yaml
# Azure DevOps — service connection context, then the same script
- pwsh: ./scripts/apply-sharepoint-templates.ps1 -SiteUrl $env:SHAREPOINT_SITE_URL
  displayName: Apply PnP templates (module version pinned in the build lock)
  env: { AZURE_CLIENT_ID: $(AZURE_CLIENT_ID), AZURE_TENANT_ID: $(AZURE_TENANT_ID) }
```

Key points: pin PnP.PowerShell (3.4.0 or later for renewable federation) in your lock; the Entra app needs `Sites.FullControl.All` — or `Sites.Selected` plus per-site access — consent granted before first deploy, Graph permissions only where handlers need them. Admit where it's fiddly: token-file refresh during long provisioning and per-site grants are preparatory runbook work; the YAML step is the easy part. Verify in the target site, because preview comparison lists template files without comparing the live site.

## References and implementation resources

- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html) and [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html) - capture and apply provisioning templates.
- [Provisioning templates in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) - how templates fit site design.
- [SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) and [Customise SharePoint site permissions](https://learn.microsoft.com/en-us/sharepoint/customize-sharepoint-site-permissions) - least-privilege access for deployment identities.
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference) - application permissions used by template handlers.
- [SharePoint Framework overview](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) - authoring custom SharePoint components as code.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider orchestration around SharePoint steps.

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
