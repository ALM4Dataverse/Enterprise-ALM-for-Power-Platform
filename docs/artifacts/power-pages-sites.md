---
description: "How to release standard, enhanced and code-based Power Pages sites through source control, deployment profiles, solutions, uploads and verification."
---

# Power Pages sites in ALM

Power Pages sites need their own delivery path because their content and configuration
live in different places depending on the site model. Standard data model sites exchange
files with PAC CLI and environment-specific deployment profiles; enhanced data model sites
store solution-aware tables and move as managed solutions with environment variables and
connection references; single-page-application (SPA) code sites combine a Node.js build
with a solution component and a separate upload step. Standard data model sites can't use
solution-based ALM at all; enhanced data model sites and SPA code sites move as solution
components, but still need environment values, activation or upload steps and verification.

ALM4Dataverse is the primary enterprise implementation route this guide uses for Power Pages
sites. Custom Azure DevOps pipelines and custom GitHub Actions workflows are compared later on
native capability and what you would extend to match.

## Site models and release paths

| Site model | Where content lives | Typical ALM flow | Main risks |
| --- | --- | --- | --- |
| Standard data model site | Downloaded site files and configuration outside the solution | `pac pages download` and `pac pages upload` with a per-environment deployment profile | Deletion manifests, environment values, secrets and site drift |
| Enhanced data model site | Solution-aware Power Pages tables and site components in a Dataverse solution | Package the site and its components in a managed solution; supply environment variable and connection reference values at deployment | Missing site components or related tables, reactivation, unmanaged layers and stale cache |
| Power Pages code site (SPA) | Front-end project; compiled assets (and optionally source files) uploaded with CLI and promoted as site components in a solution | Build the project, upload with `pac pages upload-code-site` and promote the solution or uploaded site | Dependency drift, upload order, site activation, stale bundles and runtime environment values |

All three models include site URLs, customer-visible content, authentication settings and
secrets. Assuming solution import carries everything isn't safe for any of them. You need a
deliberate path for the site itself, not just for the solution around it.

## Techniques that work across tools

**Keep downloaded site source or code project in Git.** Review site changes like
application code. For standard data model sites, treat the exported site folder as
versioned source, not as a one-off local copy. For enhanced data model sites, use
Dataverse Git integration through the solution's source control and review changes as pull
requests. If the only up-to-date version lives on someone's desktop, you don't have a
release process.

**Package every site component and related table.** For an enhanced data model site, add
the site and its components to the solution, and add any site components created later and
their related Dataverse tables before each release; they don't travel automatically. Link
site settings that differ by environment to environment variables and connection
references, then provide target values in deployment settings rather than editing
configuration directly in test or production.

**Use per-environment deployment profiles for standard data model sites.** Keep values
that differ by target, such as site bindings or settings, in profiles or provider
configuration instead of editing files for each environment; profiles can read runner
environment variables with `${OS.VARIABLE_NAME}`. Never put secrets or credentials in site
source or committed profiles; supply them at deployment time.

**Review deletion manifests before destructive changes.** A site upload with `pac pages
upload` can remove components absent from the downloaded source. Review `.portalconfig`
manifests and enable removal only after confirming the change is intentional and tested.
Deleting something in a live site is not the moment to find out what was in the manifest.

**Build code sites with pinned tooling.** For a code site, keep the project and lockfile
in Git, build with a pinned Node.js version, and choose whether the built site is promoted
as site components in a Dataverse solution or uploaded with `pac pages upload-code-site`
after the solution is deployed. Define `powerpages.config.json` (`siteName`,
`compiledPath`, `defaultLandingPage` and optional `bundleFilePatterns` to clean stale
hashed bundles), avoid hand-editing deployed output and supply environment endpoints
through runtime values.

**Verify after upload.** Activate a newly uploaded site before testing it, check pages,
permissions, web roles, site settings and sign-in behaviour in the target environment, and
clear the server-side cache if changes don't appear. Record which profile applied to which
environment as release evidence. A successful import or upload doesn't tell you whether
the site actually works.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse treats file-based Power Pages sites as top-level `classicPowerPagesSites`
entries. Each entry sets `name`, repository-relative `path`, development `websiteId`,
optional `modelVersion` (`1` standard or `2` enhanced) and optional `deploymentProfiles`
mapping environment names to PAC profile names. EXPORT downloads each configured site, while
DEPLOY checks the target profile before uploading. Guided setup can list sites from
development or accept a typed website ID, and preserves unknown configuration keys. Sites
already managed as solution components in the enhanced data model need no entry.

Single-page-application code sites are listed in a solution's `codeSites`. BUILD installs
dependencies and builds the project with the configured `nodeVersion`, then includes only
`powerpages.config.json` and the compiled output in the artefact. DEPLOY uploads the compiled
site with `pac pages upload-code-site` after solutions are published; code sites need PAC CLI
1.44 or later. Code sites have no deployment profiles, so keep environment-specific values
out of the compiled bundle and read them at runtime. BUILD can compile several code-site
projects concurrently where their paths allow, but uploads stay sequential because they
share one target site. Activate a newly uploaded site before the
next upload; repeated uploads to an inactive site can create additional inactive sites.

See [Configure classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/),
[Adding Dataverse components: Power Pages sites](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-pages-sites),
[Classic Power Pages sites reference](https://alm4dataverse.github.io/stable/config/alm-config/#classic-power-pages-sites) and
[Power Pages code sites reference](https://alm4dataverse.github.io/stable/config/alm-config/#power-pages-code-sites).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps supplies pipelines, environments with approvals and checks, variable groups,
service connections and pipeline artefacts, while Power Platform Build Tools provides portal
download and upload tasks (`PowerPlatformDownloadPaportal@2` and
`PowerPlatformUploadPaportal@2`) and solution packaging and import tasks. The Power Platform
CLI covers `pac pages download`, `pac pages upload` and `pac pages upload-code-site`, and
portal upload tasks support deployment profiles. Those are task-level primitives; the
provider has no first-class configuration contract tying a site's repository path,
development website ID, model version and per-environment deployment profiles into a
validated release. To match the ALM4Dataverse baseline you would have to build and maintain
configured classic-site entries with path, website ID, model version and environment-to-profile
mapping; pre-upload checks that the target profile exists and applies; committed
`.portalconfig` manifests and deployment profiles that read runner variables, with review of
destructive removal manifests rather than relying on force-upload as a routine shortcut;
reactivation and cache-clearing verification for solution-managed enhanced data model sites;
pinned Node.js builds of single-page-application code sites that include only
`powerpages.config.json` and compiled output; a PAC CLI 1.44-or-later gate for
`pac pages upload-code-site`, activation before repeated uploads to avoid extra inactive
sites and runtime-only environment values because code sites have no deployment profiles; and
recorded evidence of profile, site ID and result plus post-deployment verification of pages,
permissions, web roles, site settings, sign-in behaviour and cache.

### Custom GitHub Actions workflow

GitHub Actions supplies workflows, reusable workflows, environments with protection rules and
reviewers (depending on plan), variables and secrets, OpenID Connect federation, artefacts
and run history. Microsoft's Power Platform Actions provide portal download and upload
actions (`download-paportal@v1` and `upload-paportal@v1`) and solution import, and the Power
Platform CLI covers the same pages commands. It also has no first-class site configuration
contract for repository path, website ID, model version and per-environment profiles. To
match the ALM4Dataverse baseline you would have to build and maintain the same classic-site
configuration and profile checks through reusable workflows and composite actions;
`.portalconfig` manifests and deployment profiles tracked in the repository and selected per
environment; review gates for deletion manifests; enhanced data model reactivation and
cache-clearing verification; pinned Node.js builds and controlled upload sequencing for code
sites that include only the Power Pages configuration and compiled output, activate the site
before a repeated upload, honour the PAC CLI version requirement and read environment values
at runtime; and retained evidence of the profile, site ID and result with post-upload checks
that the deletion manifest behaved as expected, the site is active and the target content
matches the profile. Login and site sharing remain separate environment steps, and you own
action pinning, plan-aware approvals and workflow maintenance.

## References and implementation resources

- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm) and [Manage environment-specific values in Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/environment-specific-values) - standard, enhanced and SPA code site models.
- [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages) - `pac pages download`, `pac pages upload` and `pac pages upload-code-site`.
- [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) - SPA build and upload workflow.
- [Power Pages security](https://learn.microsoft.com/en-us/power-pages/security/power-pages-security) - permissions to verify after deployment.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - adjacent solution packaging operations.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [SharePoint templates and site artefacts in ALM](../adjacent/sharepoint-templates.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
