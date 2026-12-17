---
description: "How to release classic and code-based Power Pages sites through source control, deployment profiles, uploads, security checks and verification."
---

# Power Pages sites in ALM

Power Pages sites need their own delivery path because their content and configuration
largely live outside Dataverse solution metadata. Classic sites exchange files with PAC
CLI and environment-specific profiles, while single-page-application code sites combine a
Node.js build with a solution component and a separate upload step. Neither fits neatly
into "import the solution and you're done".

## Two site models, two release paths

| Site model | Where content lives | Typical ALM flow | Main risks |
| --- | --- | --- | --- |
| Classic Power Pages site | Downloaded site files and configuration outside the solution | `pac pages download` and `pac pages upload` with a per-environment deployment profile | Deletion manifests, environment values, secrets and site drift |
| Power Pages code site (SPA) | Front-end project plus solution packaging | Build the project, package or upload with `pac pages upload-code-site` | Dependency drift, upload order and runtime environment values |

Both models can include site URLs, customer-visible content, authentication settings and
secrets. Assuming solution import carries everything isn't safe for either one. You need a
deliberate path for the site itself, not just for the solution around it.

## Techniques that work across tools

**Keep downloaded site source or code project in Git.** Review site changes like
application code. For classic sites, treat the exported site folder as versioned source,
not as a one-off local copy. If the only up-to-date version lives on someone's desktop,
you don't have a release process.

**Use per-environment deployment profiles.** Keep values that differ by target, such as
site bindings or settings, in profiles or provider configuration instead of editing files
for each environment. Never put secrets or credentials in site source or committed
profiles; supply them at deployment time.

**Review deletion manifests before destructive changes.** A classic site upload can remove
components absent from the downloaded source. Review deletion manifests and enable removal
only after confirming the change is intentional and tested. Deleting something in a live
site is not the moment to find out what was in the manifest.

**Build code sites with pinned tooling.** For a code site, keep the project and lockfile
in Git, build with a pinned Node.js version, and choose whether the built site is packaged
in a Dataverse solution or uploaded with `pac pages upload-code-site`. Avoid hand-editing
deployed output and supply environment endpoints through runtime values.

**Verify after upload.** Check pages, permissions, web roles, site settings and sign-in
behaviour in the target environment. Record which profile applied to which environment as
release evidence. A successful upload doesn't tell you whether the site actually works.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse treats classic Power Pages sites as top-level `classicPowerPagesSites`
    entries. Each entry names the site, repository path, website ID, data model and optional
    per-environment deployment profiles. EXPORT downloads each configured site, while DEPLOY
    checks the target profile before uploading. Guided setup can list sites from the
    development environment or accept a typed website ID, and preserves unknown configuration
    keys. So you don't have to hand-maintain the site download or guess which profile belongs
    where.

    Single-page-application code sites are listed in a solution's `codeSites`. BUILD installs
    dependencies and builds the project with the configured Node.js version, then includes
    only the required configuration and compiled output in the artefact. DEPLOY uploads the
    compiled site with `pac pages upload-code-site` after solutions are published. Code sites
    have no deployment profiles, so keep environment-specific values out of the compiled
    bundle and read them at runtime. Activate a newly uploaded site before the next upload;
    repeated uploads to an inactive site can create additional inactive sites. That one
    catches people out.

    See [Configure classic Power Pages sites](https://alm4dataverse.github.io/stable/setup/classic-power-pages/),
    [Adding Dataverse components: Power Pages sites](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-pages-sites),
    [Classic Power Pages sites reference](https://alm4dataverse.github.io/stable/config/alm-config/#classic-power-pages-sites) and
    [Power Pages code sites reference](https://alm4dataverse.github.io/stable/config/alm-config/#power-pages-code-sites).

=== "Custom Azure DevOps pipeline"

    Use `PowerPlatformDownloadPaportal@2` and `PowerPlatformUploadPaportal@2` (or `pac pages download` and `pac pages upload`) with deployment profiles and environment variables for site values. Commit the standard delete-tracking manifest and deployment profiles, build a site artefact, and upload after the solution is deployed. For code sites, build the single-page application with a pinned Node version and upload it with `pac pages upload-code-site`.

    Select the target profile before upload, verify content and active site state, and don't use `--forceUploadAll` as a routine shortcut. Keep environment-specific values in profile placeholders or environment variables, and record the profile, site ID and result in pipeline evidence.

=== "Custom GitHub Actions workflow"

    Use `download-paportal@v1` and `upload-paportal@v1` or `pac pages download`/`upload` with deployment profiles, environment variables and the tracked delete manifest. Build code sites with pinned Node and `npm ci`, then upload with `pac pages upload-code-site`. Store target values in environment secrets/variables and select the correct profile for the environment.

    Verify that the site is active after upload, that the deletion manifest behaved as expected and that the target content matches the profile. Login and site sharing are separate environment steps. Don't log credentials or deployment profile secrets, and keep the generated site artefact with the release evidence.

## References and implementation resources

- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm) and [Manage environment-specific values in Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/environment-specific-values) - standard, enhanced and SPA code site models.
- [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages) - `pac pages download`, `pac pages upload` and `pac pages upload-code-site`.
- [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) - SPA build and upload workflow.
- [Power Pages security](https://learn.microsoft.com/en-us/power-pages/security/power-pages-security) - permissions to verify after deployment.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - adjacent solution packaging operations.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [SharePoint templates and site artefacts in ALM](sharepoint-templates.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
