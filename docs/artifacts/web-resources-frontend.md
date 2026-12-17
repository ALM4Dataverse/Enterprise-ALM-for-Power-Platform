---
description: "How to build, review, map and deploy Dataverse web resources and bundled front-end assets reproducibly with pinned dependencies and runtime settings."
---

# Web resources and bundled front-end assets

Web resources are solution components, sure, but the files shipped in a solution are often
generated from a larger front-end project. Source files, dependencies and build output can
drift apart unless the pipeline produces the bundle deterministically and maps only the
reviewed output into the solution. Uploading whatever happens to be on a developer's laptop
isn't a release process.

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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Baseline: [ALM4Dataverse setup baseline](../implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse supports simple web resources and bundled front-end output through
    component `mappings` on a solution entry. Set `type` to `FileToFile`, `Folder` or
    `FileToPath` (matching SolutionPackager mapping types), point `source` at the build output
    and declare a `buildCommand` with the executable, arguments and optional working directory.
    BUILD runs the command and maps the generated file or folder into the unpacked solution
    destination, so the managed package contains the reviewed output without requiring a maker
    to upload it first.

    Guided setup can discover a front-end project and help create the mapping. Keep
    `node_modules` and unrelated build output out of the artefact; dependencies are installed
    from the lockfile when the configured build command runs. See
    [Adding Dataverse components: Web Resources](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources),
    [Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
    [The `mappings` configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and
    [Build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing).

=== "Custom Azure DevOps pipeline"

    Baseline: [custom Azure DevOps pipeline setup baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Run `npm ci` and the production build before packing the solution, then map only the intended build output and static assets into the solution folder with `PowerPlatformPackSolution@2` or a PAC/solution mapping. Keep source maps, test files, `node_modules` and development API URLs out of the deployed web resources.

    Use build-time configuration only for values that aren't secrets; runtime configuration should come from target data. Verify the web resource loads and authenticates in the target.

=== "Custom GitHub Actions workflow"

    Baseline: [custom GitHub Actions workflow setup baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Run `npm ci` and the production build in a Node job with `actions/setup-node`, then map only the intended output into the solution before `pack-solution@v1`. Keep `node_modules`, source maps, tests and development endpoints out of production web resources, and verify cache-busting and runtime configuration.

    After deployment, load the page with a real user in the target and check the browser console and authenticated API calls.

## References and implementation resources

- [Create and edit web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources) - supported web resource types and limits.
- [Web resources in model-driven apps](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/web-resources) - organisation and solution web resources.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) - packaging adjacent compiled assets.
- [Package a code component](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/import-custom-controls) - bundling a custom control project.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack and checker operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Source control and repository structure](../source-control.md)
