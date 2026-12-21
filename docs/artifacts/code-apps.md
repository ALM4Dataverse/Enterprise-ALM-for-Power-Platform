---
description: "How to version, build, choose a publish method for, package and reliably promote Power Apps Code Apps alongside your Dataverse solutions in ALM."
---

# Power Apps Code Apps in ALM

A Power Apps Code App combines a front-end code project with Power Platform metadata. You can package it into a Dataverse solution before import, or publish it separately after the solution is in place. Either workflow needs pinned dependencies, deterministic build output and an explicit rule for which publishing method a release uses. Pick that rule once and stick to it.

## Why Code Apps need an explicit release contract

Code Apps connect a code-first development workflow to Power Platform deployment. Most of
the trouble comes from treating the app project or its deployed state as the source of
truth:

- `node_modules`, local environment files or build output are committed or copied into a
  solution package.
- A developer publishes from a local machine while the repository points to a different
  commit.
- A team mixes patching the app into the solution with a separate publish step, so a
  retry applies different content than the original release.
- Environment API URLs or endpoints are embedded in the built bundle instead of supplied
  through runtime configuration.

## Techniques that work across tools

**Keep the project and lockfile in source control.** Treat the Code App as an application
project with a pinned toolchain and lockfile. Don't hand-edit deployed build output or
treat a developer's local publish as a reproducible release.

**Choose one publish method per solution.** Decide whether the pipeline patches the built
app into the solution package before import or pushes the built app after solution import
and publishing. Document the choice, test retries and keep one method per release. Mixing
the two is how you end up with a release nobody can reproduce.

**Know which CLI publishes the app.** Microsoft's current code-app ALM guidance publishes with the npm-based Power Apps CLI: `pa app push --solution-id <solution-id>`. The Power Platform CLI `pac code push` command is still in preview and Microsoft says it will be replaced by the Power Apps CLI in a future release.

ALM4Dataverse's alternative publish route still runs `pac code push`, so pin and authorise the tool your chosen release path actually calls.

**Build in the pipeline and map only required files.** Build with pinned Node.js and
dependencies in CI, validate that the project includes its Power Platform configuration,
and include only the required build output in the artefact. Keep runtime files such as
`.env` files, credentials and private keys out of the package.

**Supply environment endpoints at runtime.** Keep environment-specific API URLs and
settings in deployment configuration. Include a post-deployment smoke test that opens the
app and exercises its connection to the target environment. If the app can't reach its
environment, you want to know before users do.

**Pair generated code with an explicit release contract.** An AI agent can draft a Code App quickly, and a team new to pro-code can get a working screen fast. That makes the project boundary, lockfile, build command and chosen publish method more important, not less: generated `node_modules` or local build output must not enter source, and a local publish cannot stand in for a reviewed build. [Review and quality at agent speed](../pro-code/review-and-quality.md) applies to the resulting pull request.

![Two Code App publish routes from a reviewed project and lockfile: mapping built output into the solution before import, or importing metadata then pushing with the Power Apps CLI after import](../assets/diagrams/code-app-publish-routes.svg)

*Figure 1. Choose one publish route per solution: patch the built app into the solution before import, or push it after the solution establishes its metadata.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports Power Apps Code Apps inside the solution that carries them. At BUILD it installs dependencies from the lockfile with the configured `nodeVersion`, runs the project build and maps the output into the package — either into the existing solution component before import (`codeAppPublishMethod = 'solution'`, the default) or by pushing after import (`'pac'`), which needs a Power Platform API role Dataverse roles don't grant.

To configure this, list each Code App project under `codeApps` on its solution entry in `alm-config.psd1`; guided setup's component mappings discover the project and write the entry. Parallel builds run under `build.parallel` and `build.maxParallel` where paths allow, and runtime secret-looking files are rejected as a safety net. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-apps-code-apps).

## Implementing this in your own Azure DevOps or GitHub pipelines

Code Apps in custom pipelines follow whichever publish method you choose. Pick one per solution, because mixing them is how releases become unreproducible.

```yaml
# GitHub Actions — patch built files into the solution component, then pack
- run: |
    npm ci
    npm run build
    Copy-Item ./dist/* ./solutions/ContosoApp/WebResources/ -Recurse -Force
  shell: pwsh
- run: pac solution pack --folder ./solutions/ContosoApp --zipfile ./out/ContosoApp.zip --packagetype Managed
```

```yaml
# Azure DevOps — push after import with the Power Apps CLI route
- script: npm ci && npm run build
- script: pa app push
  env:
    PA_CLI_SOLUTION_ID: $(SolutionId)
  displayName: Push built app (needs Power Platform API RBAC role, not just Dataverse roles)
```

Pin Node and dependencies, include only declared build output, and smoke-test the deployed app against the target environment. The preview `pac code push` route also exists; pin whichever tool you call.

## References and implementation resources

- [ALM for Power Apps Code Apps](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/how-to/alm) - supported lifecycle and publishing patterns.
- [Power Apps Code Apps overview](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/overview) - project structure and platform concepts.
- [Power Apps CLI command reference](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/reference/cli) - npm-based `pa app` commands, including `pa app push` with solution targeting and service-principal authentication.
- [Power Platform CLI code command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/code) - preview `pac code` commands, including `pac code push`; Microsoft points new work to the Power Apps CLI and says these commands will be deprecated in a future release.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, import and version operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).
- [Node.js downloads](https://nodejs.org/en/download) - runtime versions for local and hosted build environments.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [The pro-code shift](../pro-code-shift.md)
- [Review and quality at agent speed](../pro-code/review-and-quality.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Testing and validation](../testing-validation.md)
- [Building and validating a Power Platform release](../build-process.md)
