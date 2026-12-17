---
description: "How to version, capture, apply and verify SharePoint PnP provisioning templates and site artefacts through Dataverse ALM with least privilege."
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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

    SharePoint PnP template sets are configured through the top-level `sharepointpnp` setting.
    Each set names a repository folder and optionally overrides the site URL variable,
    defaulting to `SHAREPOINT_SITE_URL`. EXPORT writes an XML template file in each configured
    set folder unless the set disables export; BUILD packages the configured paths
    automatically and requires every set folder to contain at least one top-level XML file.
    DEPLOY applies configured templates in order using PnP PowerShell with the target site URL
    and authentication context supplied by CI.

    Guided setup includes a **Configure SharePoint PnP templates** editor for template set
    paths and URL variable names. It stores variable names, not site URLs or credentials.
    PnP.PowerShell 3.4.0 or later is required for the supported authentication flow, and the
    Entra application needs the appropriate SharePoint permissions.

    See [SharePoint PnP templates](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/) and
    [SharePoint PnP template sets reference](https://alm4dataverse.github.io/stable/config/alm-config/#sharepoint-pnp-template-sets).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Package PnP provisioning templates and site assets with the solution so they reach the deployment job in the release artefact. Authenticate with a dedicated Entra app using a certificate from Key Vault or a managed identity where supported, connect to the target site URL from environment configuration, and apply each template with `Invoke-PnPSiteTemplate` as an explicit ordered step before or after solution import as the site requires. Capture the command output.

    Make template application idempotent, avoid destructive overwrites unless reviewed, and test against a non-production site before verifying permissions and content after deployment.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Install PnP PowerShell in the deployment job and apply templates packaged in the release artefact with `Invoke-PnPSiteTemplate`, connecting to the environment-scoped site URL. Authenticate with a certificate or Entra application credential stored in the target GitHub environment, preferring a certificate or managed identity over a client secret. Use `shell: pwsh` and fail the job on errors.

    Make repeated application safe, review destructive template changes and record the template checksum and target site in evidence. Hosted runners are ephemeral, so don't rely on cached credentials or interactive sign-in; limit SharePoint access to the target site.

## References and implementation resources

- [PnP PowerShell](https://pnp.github.io/powershell/), [Get-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Get-PnPSiteTemplate.html) and [Invoke-PnPSiteTemplate](https://pnp.github.io/powershell/cmdlets/Invoke-PnPSiteTemplate.html) - capture and apply provisioning templates.
- [Provisioning templates in site scripts](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) - how templates fit site design.
- [SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) and [Customise SharePoint site permissions](https://learn.microsoft.com/en-us/sharepoint/customize-sharepoint-site-permissions) - least-privilege access for deployment identities.
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference) - application permissions used by template handlers.
- [SharePoint Framework overview](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/sharepoint-framework-overview) - authoring custom SharePoint components as code.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider orchestration around SharePoint steps.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Azure infrastructure in ALM](azure-infrastructure.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Security, governance and operations](../security-governance.md)
