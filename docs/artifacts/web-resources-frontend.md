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

## How common approaches handle web resources

| Approach | Build and mapping | Main limits |
| --- | --- | --- |
| Manual export and import | Maker uploads or edits resources directly in the environment | Manual steps, hard-to-review generated files and no enforced source-to-package link |
| Git integration and Power Platform Pipelines | Solution web resources can be synced as solution source | Does not replace a custom asset build or pin front-end dependencies |
| Custom pipelines | Pipeline runs the front-end build and maps output into the solution package | Team owns toolchain pinning, mapping, validation and secret handling |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse supports both simple web resources and bundled front-end output through
component `mappings` on a solution entry. A mapping can declare a build command and map the
generated file or folder into the unpacked solution destination during BUILD, so the
managed package contains the reviewed output without requiring a maker to upload it first.
The mapping can use `FileToFile`, `Folder` or `FileToPath`, matching SolutionPackager
mapping types. In practice, nobody has to remember to upload the bundle before a release.

Guided setup can discover a front-end project and help create the mapping. Keep
`node_modules` and unrelated build output out of the artefact; dependencies are installed
from the lockfile when the configured build command runs. See
[Adding Dataverse components: Web Resources](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources),
[Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
[The `mappings` configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and
[Build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing).

</aside>

## References and custom-pipeline building blocks

- [Create and edit web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources) - supported web resource types and limits.
- [Web resources in model-driven apps](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/web-resources) - organisation and solution web resources.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) - packaging adjacent compiled assets.
- [Package a code component](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/import-custom-controls) - bundling a custom control project.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, unpack and checker operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Plug-ins, custom controls and managed identities](plugins-controls-identities.md)
- [Power Apps Code Apps in ALM](code-apps.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Source control and repository structure](../source-control.md)
