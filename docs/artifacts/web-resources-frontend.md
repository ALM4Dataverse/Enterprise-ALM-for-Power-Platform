---
description: "How to build, review, map and deploy Dataverse web resources and bundled front-end assets reproducibly with pinned dependencies and runtime settings."
---

# Web resources and bundled front-end assets

Web resources are solution components, but the files shipped in a solution are often generated from a larger front-end project. Source files, dependencies and build output can drift apart unless the pipeline produces the bundle deterministically and maps only the reviewed output into the solution. Uploading whatever happens to be on a developer's laptop isn't a release process.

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

## Map the bundle the browser should load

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

Suppose the case form still shows the old category list. Inspect the request for the script in the browser's network tools. Compare the returned file with the mapped bundle in build 184. A fresh session loading the new file points to caching. If both sessions fetch the old file, inspect the form library reference, published layer and packaged path before asking everyone to clear their cache.

![Front-end project and lockfile built with pinned Node, mapped into a solution component, packed and deployed with target runtime endpoints](../assets/diagrams/frontend-build-map.svg)

*Figure 1. Build front-end assets from a lockfile, map only declared output into the solution package and keep environment endpoints in target configuration.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse builds bundled front-end output for you. At BUILD it runs the declared build command and maps the result into the package, with no separate upload.

To configure this, declare each bundle as a component mapping on its solution entry in `alm-config.psd1`; guided setup's mappings editor discovers a front-end project and proposes one.

Give the mapping its type (`FileToFile`, `Folder` or `FileToPath`, matching SolutionPackager), point source at the build output, and supply the `buildCommand` executable and arguments, for example a lockfile-driven `npm ci` then build. Keep `node_modules` out of the artefact. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources).

## Implementing this in your own Azure DevOps or GitHub pipelines

Run `npm ci` and the production build in the front-end project using Azure DevOps script steps or GitHub Actions `working-directory`. Stage the exact bundle at its declared web resource path before packing. Keep development settings and `node_modules` out.

Extract the resource from the ZIP and compare its digest with the build output. A missing mapping should fail here. After publishing, verify the file actually served to the case form, including the cache behaviour described above.

## References and implementation resources

- [Create and edit web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources) - supported web resource types and limits.
- [Web resources in model-driven apps](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/web-resources) - organisation and solution web resources.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) - packaging adjacent compiled assets.
- [Package a code component](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/import-custom-controls) - bundling a custom control project.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack and checker operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).

## Related reading

- [Source control and repository structure](../repository-structure.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
