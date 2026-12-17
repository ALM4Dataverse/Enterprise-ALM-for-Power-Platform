---
description: "How to version, build, choose a publish method for, package and reliably promote Power Apps Code Apps alongside your Dataverse solutions in ALM."
---

# Power Apps Code Apps in ALM

A Power Apps Code App combines a front-end code project with Power Platform metadata. You
can package it into a Dataverse solution before import, or publish it separately after the
solution is in place. Either workflow needs pinned dependencies, deterministic build
output and an explicit rule for which publishing method a release uses. Pick that rule
once and stick to it.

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

**Build in the pipeline and map only required files.** Build with pinned Node.js and
dependencies in CI, validate that the project includes its Power Platform configuration,
and include only the required build output in the artefact. Keep runtime files such as
`.env` files, credentials and private keys out of the package.

**Supply environment endpoints at runtime.** Keep environment-specific API URLs and
settings in deployment configuration. Include a post-deployment smoke test that opens the
app and exercises its connection to the target environment. If the app can't reach its
environment, you want to know before users do.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse lets a solution entry list Code App project directories in `codeApps`. During
    BUILD and IMPORT it installs dependencies from the lockfile with `npm ci`, runs the project
    build and includes the required output in the artefact. The solution entry also chooses
    whether the app is patched into the solution package before import or published with
    `pac code push` after import and publishing. Guided component mappings can discover the
    Code App project and configure both values, so the publish method is recorded next to the
    project rather than living in someone's head.

    Runtime files matching environment, credential or private-key patterns are rejected during
    packaging, but filename rules aren't arbitrary secret-content detection. Treat that check
    as a safety net, not a guarantee. Keep secrets out of the repository and supply environment
    values through deployment configuration. See
    [Adding Dataverse components: Power Apps Code Apps](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-apps-code-apps),
    [Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
    [Node.js for Code Apps](https://alm4dataverse.github.io/stable/config/alm-config/#nodejs-for-code-apps) and
    [`solutions`](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).

=== "Custom Azure DevOps pipeline"

    Build the code app in a clean job with the pinned Node version, run `npm ci` and `npm run build`, and publish the built app or package it into the solution with PAC CLI or a solution mapping. Deploy it with `PowerPlatformImportSolution@2` using target connection references and environment variables, or use the documented code-app publish method if your source of truth is a solution.

    Keep target URLs and credentials in variable groups and Key Vault, not in the bundled JavaScript. Verify the built output is present in the artefact, run unit tests and smoke-test the launched app in the target. Don't copy `node_modules` or `.env` files into the artefact and don't use a developer's personal environment as the build target.

=== "Custom GitHub Actions workflow"

    Build the code app with `actions/setup-node` pinned to your Node version, `npm ci` and `npm run build`, then upload the build output as a workflow artefact or pack it into the solution before upload. Deploy with `import-solution@v1` using environment-scoped settings, or `pac code push` only where your chosen publishing model requires it.

    Use OIDC or environment secrets, keep target values out of the bundle and fail the build on a missing lock file or test failure. Run a post-deployment smoke test with a representative user account and verify the app launches from the target environment; code-app publishing and sharing remain separate environment steps.

## References and implementation resources

- [ALM for Power Apps Code Apps](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/how-to/alm) - supported lifecycle and publishing patterns.
- [Power Apps Code Apps overview](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/overview) - project structure and platform concepts.
- [Power Platform CLI code command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/code) - `pac code push` and related commands.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack, import and version operations.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).
- [Node.js downloads](https://nodejs.org/en/download) - runtime versions for local and hosted build environments.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Testing and validation](../testing-validation.md)
- [Builds, packages, and release artefacts](../build-and-artifacts.md)
