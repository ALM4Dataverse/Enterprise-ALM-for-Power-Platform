---
description: "How to build, review, map and deploy Dataverse web resources and bundled front-end assets reproducibly with pinned dependencies and runtime settings."
---

# Web resources and bundled front-end assets

Web resources are solution components, sure, but the files shipped in a solution are often
generated from a larger front-end project. Source files, dependencies and build output can
drift apart unless the pipeline produces the bundle deterministically and maps only the
reviewed output into the solution. Uploading whatever happens to be on a developer's laptop
isn't a release process.

ALM4Dataverse is the primary enterprise implementation route this guide uses for building and
mapping web resources. Custom Azure DevOps pipelines and custom GitHub Actions workflows are
compared later on native capability and what you would extend to match.

## Why web resources need a repeatable build

A web resource project can include many JavaScript, CSS, image and HTML files. Modern
front-end tooling adds package managers, bundlers, source maps and environment-dependent
output on top. Without a deliberate build contract, you'll run into problems like these:

- A developer uploads generated files from a local machine without a matching source
  commit or lockfile.
- A bundle depends on unpinned Node packages or local path assumptions.
- `node_modules`, source maps, test fixtures or secrets find a way into the solution
  package.
- Hard-coded URLs or keys bake development assumptions into production behaviour.

## Techniques that work across tools

**Keep source and lockfiles in Git.** Commit the front-end project, package manifest and
lockfile, not installed dependency folders. Pin the Node.js version and install from the
lockfile in the build environment so a rebuild doesn't silently pick new packages. "It
worked on my machine" isn't much help when the pipeline grabs a different version.

**Build during the pipeline, then map deterministic output.** Run the build against the
approved source commit and map the resulting folder or files into the unpacked solution
structure. Review source diffs in pull requests and inspect generated output only for the
intended bundle changes. You don't want to read a minified bundle in review — you want to
know it came from the code you reviewed.

**Keep runtime configuration outside the bundle.** Supply environment-specific API
endpoints, portal URLs and other values at runtime through configuration or deployment
settings rather than baking them into packaged JavaScript. Use reserved or synthetic
values in examples and tests.

**Separate web resources from standalone assets.** A bundled web resource belongs to a
solution component. A static migration script, template or helper file that deployment
runs outside solution import belongs in deployment assets and must be packaged explicitly.
See [Deployment hooks and scripts](deployment-hooks-scripts.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Declare bundled front-end output as component `mappings` on the solution entry
in `alm-config.psd1`; guided setup's mappings editor discovers a front-end
project and proposes one. Set the mapping type (`FileToFile`, `Folder` or
`FileToPath`, matching SolutionPackager), point source at the build output, and
give the `buildCommand` executable and arguments (for example a lockfile-driven
`npm ci` then build). BUILD runs it and maps the result into the package — no
separate upload. Keep `node_modules` out of the artefact. See
[adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources).

## Implementing this in your own Azure DevOps or GitHub pipelines

Front-end builds are ordinary CI steps whose output must land inside the solution package — the mapping step is the part custom pipelines forget.

```yaml
# GitHub Actions
- run: |
    npm ci
    npm run build
    Copy-Item ./dist/* ./solutions/ContosoCore/WebResources/ -Recurse -Force
  shell: pwsh
- run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
```

```yaml
# Azure DevOps
- task: Npm@1
  inputs: { command: ci }
- script: npm run build
- task: CopyFiles@2
  inputs:
    SourceFolder: '$(Build.SourcesDirectory)/dist'
    TargetFolder: '$(Build.SourcesDirectory)/solutions/ContosoCore/WebResources'
    Contents: '**/*'
  displayName: Map built web resources into solution source before packing
```

Key points: install from the lockfile (`npm ci`), commit source not output, exclude `node_modules` and stray generated files from the artefact, and keep runtime endpoints in configuration — a bundle with a development URL baked in deploys beautifully and fails quietly.

## References and implementation resources

- [Create and edit web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources) - supported web resource types and limits.
- [Web resources in model-driven apps](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/web-resources) - organisation and solution web resources.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) - packaging adjacent compiled assets.
- [Package a code component](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/import-custom-controls) - bundling a custom control project.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack and checker operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Structuring a Power Platform source repository](../repository-structure.md)
