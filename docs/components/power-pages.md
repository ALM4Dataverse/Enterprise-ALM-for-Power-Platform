---
description: "What Power Pages changes about a Power Platform release: three site models with different release paths, deletion manifests, settings and activation."
---

# Power Pages

First find out which kind of site you have. The release path depends on it.

| Site model | Where content lives | Typical ALM flow | Main risks |
| --- | --- | --- | --- |
| Standard data model site | Downloaded site files and configuration outside the solution | `pac pages download` and `pac pages upload` with a per-environment deployment profile | Deletion manifests, environment values, secrets and site drift |
| Enhanced data model site | Solution-aware Power Pages tables and site components in a Dataverse solution | Package the site and its components in a managed solution; supply environment variable and connection reference values at deployment | Missing site components or related tables, reactivation, unmanaged layers and stale cache |
| Power Pages code site (SPA) | Front-end project; compiled assets (and optionally source files) uploaded with CLI and promoted as site components in a solution | Build the project, upload with `pac pages upload-code-site` and promote the solution or uploaded site | Dependency drift, upload order, site activation, stale bundles and runtime environment values |

All three models include site URLs, customer-visible content, authentication settings and secrets. Assuming solution import carries everything isn't safe for any of them. You need a deliberate path for the site itself, not just for the solution around it.

![Three Power Pages release models - standard data model, enhanced data model and code site - showing their different packaging, upload and verification steps](../assets/diagrams/power-pages-site-models.svg)

*Figure 1. Standard, enhanced and code-based Power Pages sites store and release content differently; every model still needs target settings and post-deployment verification.*

## Standard data model sites

**Use per-environment deployment profiles for standard data model sites.** Keep values that differ by target, such as site bindings or settings, in profiles or platform configuration instead of editing files for each environment; profiles can read runner environment variables with `${OS.VARIABLE_NAME}`. Never put secrets or credentials in site source or committed profiles; supply them at deployment time.

**Review deletion manifests before destructive changes.** A site upload with `pac pages upload` can remove components absent from the downloaded source. Review `.portalconfig` manifests and enable removal only after confirming the change is intentional and tested. Deleting something in a live site is not the moment to find out what was in the manifest.

Don't let a production job download a fresh copy from a live site. Capture source from development, review it and deploy that.

## Enhanced data model sites

**Package every site component and related table.** For an enhanced data model site, add the site and its components to the solution, and add any site components created later and their related Dataverse tables before each release; they don't travel automatically. Link site settings that differ by environment to environment variables and connection references, then provide target values in deployment settings rather than editing configuration directly in test or production.

## Code sites

**Build code sites with pinned tooling.** For a code site, keep the project and lockfile in Git, build with a pinned Node.js version, and choose whether the built site is promoted as site components in a Dataverse solution or uploaded with `pac pages upload-code-site` after the solution is deployed.

Define `powerpages.config.json` (`siteName`, `compiledPath`, `defaultLandingPage` and optional `bundleFilePatterns` to clean stale hashed bundles), avoid hand-editing deployed output and supply environment endpoints through runtime values.

## Check the site, not the upload

**Verify after upload.** Activate a newly uploaded site before testing it, check pages, permissions, web roles, site settings and sign-in behaviour in the target environment, and clear the server-side cache if changes don't appear. Record which profile applied to which environment as release evidence. A successful import or upload doesn't tell you whether the site actually works.

Then try two requests: one anonymous, and one to a restricted page with the web role that should be allowed in.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add a classic site](https://alm4dataverse.github.io/stable/setup/classic-power-pages/) or [a code site](https://alm4dataverse.github.io/stable/config/alm-config/#power-pages-code-sites). A site already carried as solution components needs neither. Code sites have no deployment profiles, so they must read environment values at runtime.

## References and implementation resources

- [Overview of Power Pages ALM](https://learn.microsoft.com/en-us/power-platform/alm/power-pages/portals-alm) - standard, enhanced and SPA code site models.
- [Power Platform CLI pages command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pages) - `pac pages download`, `pac pages upload` and `pac pages upload-code-site`.
- [Create and deploy a single-page application in Power Pages](https://learn.microsoft.com/en-us/power-pages/configure/create-code-sites) - SPA build and upload workflow.

## Related reading

- [Settings, connections and secrets](../settings-and-secrets.md): the values that change per site.
- [Code components](code-components.md): build a front-end project.
- [Testing](../testing-validation.md): test as a real visitor.
