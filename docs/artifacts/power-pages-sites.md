---
description: "How to release standard, enhanced and code-based Power Pages sites through source control, deployment profiles, solutions, uploads and verification."
---

# Power Pages sites in ALM

Power Pages sites need their own delivery path because their content and configuration live in different places depending on the site model. Standard data model sites exchange files with PAC CLI and environment-specific deployment profiles. Enhanced data model sites store solution-aware tables and move as managed solutions with environment variables and connection references. Single-page-application (SPA) code sites combine a Node.js build with a solution component and a separate upload step.

Standard data model sites can't use solution-based ALM at all. Enhanced data model sites and SPA code sites move as solution components, but still need environment values, activation or upload steps and verification.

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
that differ by target, such as site bindings or settings, in profiles or platform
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
after the solution is deployed.

Define `powerpages.config.json` (`siteName`,
`compiledPath`, `defaultLandingPage` and optional `bundleFilePatterns` to clean stale
hashed bundles), avoid hand-editing deployed output and supply environment endpoints
through runtime values.

**Verify after upload.** Activate a newly uploaded site before testing it, check pages,
permissions, web roles, site settings and sign-in behaviour in the target environment, and
clear the server-side cache if changes don't appear. Record which profile applied to which
environment as release evidence. A successful import or upload doesn't tell you whether
the site actually works.

![Three Power Pages release models - standard data model, enhanced data model and code site - showing their different packaging, upload and verification steps](../assets/diagrams/power-pages-site-models.svg)

*Figure 1. Standard, enhanced and code-based Power Pages sites store and release content differently; every model still needs target settings and post-deployment verification.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports Power Pages both as solution components and as file-based or code sites. For classic sites, EXPORT downloads the site to files and DEPLOY uploads them to the target using the mapped deployment profile; for code sites, BUILD compiles the project and DEPLOY uploads the bundle after publishing, using the pinned PAC CLI version.

To configure this, add each classic site in guided setup's classic Power Pages step (or under top-level `classicPowerPagesSites` in `alm-config.psd1`) with its name, path, development `websiteId`, optional `modelVersion` and per-environment `deploymentProfiles`; sites already managed as solution components need no entry.

List code sites per solution under `codeSites`; guided setup's component-mappings editor discovers them. Code sites have no profile files, so environment values stay runtime-only. For more information see [classic Power Pages setup](https://alm4dataverse.github.io/stable/setup/classic-power-pages/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Classic sites and code sites take different pipeline paths. Mixing the two models is the common failure.

```yaml
# GitHub Actions — classic site: download in the dev workflow, upload per profile in deploy
- run: pac pages download --environment $env:DATAVERSE_URL --webSiteId $env:WEBSITE_ID --path ./sites/ContosoPortal --overwrite
  if: github.event_name == 'workflow_dispatch'
- run: pac pages upload --environment $env:DATAVERSE_URL --path ./sites/ContosoPortal --deploymentProfile prod
  shell: pwsh
```

```yaml
# Azure DevOps — code site: build, pack in the solution, upload after publishing
- script: npm ci && npm run build
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoSite.zip'
    PublishWorkflows: true
- pwsh: pac pages upload-code-site --rootPath ./powerpages/contoso --compiledPath ./dist --siteName ContosoPortal
  displayName: Upload compiled code site, then activate it before any next upload
```

Classic sites use deployment profiles, so keep per-target values and `${OS.VARIABLE}` placeholders in the reviewed profile files rather than editing source per environment. Code sites have no profiles, so environment values must be runtime configuration. Activate a new upload before repeating, or you accumulate inactive duplicate sites. Enhanced-model sites managed as solution components need neither step, only the right import order and environment values.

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
