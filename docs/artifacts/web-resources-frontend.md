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

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse supports simple web resources and bundled front-end output through component
`mappings` on a solution entry. Set `type` to `FileToFile`, `Folder` or `FileToPath`
(matching SolutionPackager mapping types), point `source` at the build output and declare a
`buildCommand` with the executable, arguments and optional working directory. BUILD runs the
command and maps the generated file or folder into the unpacked solution destination, so the
managed package contains the reviewed output without a separate upload step.

Guided setup can discover a front-end project and help create the mapping. Keep
`node_modules` and unrelated build output out of the artefact; dependencies are installed
from the lockfile when the configured build command runs. See
[Adding Dataverse components: Web Resources](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources),
[Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
[The `mappings` configuration](https://alm4dataverse.github.io/stable/config/alm-config/#solutions) and
[Build processing](https://alm4dataverse.github.io/stable/config/alm-config/#build-processing).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides pipeline steps for Node toolchain setup, dependency installation and
production builds, plus variable groups, Key Vault-backed groups, environments with
approvals, service connections and pipeline artefacts, while Power Platform Build Tools and
the Power Platform CLI pack the solution using SolutionPackager mapping types. Nothing in the
provider declares which build command produces which web resource or enforces that mapping
happens during BUILD. To match the ALM4Dataverse baseline you would have to build and
maintain declarative component mapping entries for each solution, with mapping type, source
path, build command and working directory; validation that dependencies install from the
lockfile with a pinned Node.js version and that generated output maps deterministically into
the unpacked solution destination; repository or artefact hygiene checks that keep
`node_modules`, source maps, test files and development API URLs out of the package; guided
project discovery and mapping generation in your setup tooling; and retained build evidence
plus a target load, cache-busting and authentication smoke check.

### Custom GitHub Actions workflow

GitHub Actions provides Node setup and dependency/build steps, artefacts, environments with
protection rules and reviewers (depending on plan), variables and secrets, OpenID Connect
federation, reusable workflows and composite actions, while Microsoft's Power Platform
Actions pack solutions. It has no native declaration mapping front-end build output into a
solution component during BUILD. To match the ALM4Dataverse baseline you would have to build
and maintain the same mapping configuration and build-command handling, pinned Node.js and
lockfile validation, deterministic output mapping, artefact hygiene checks excluding
`node_modules`, source maps, tests and development endpoints, setup discovery that creates
mappings, retained build logs and checksums, and post-deployment verification with a real
user in the target that checks browser console output, authenticated API calls, cache-busting
and runtime configuration. You also own action pinning, plan-aware approval gates and
maintenance of your reusable workflows and scripts.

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
