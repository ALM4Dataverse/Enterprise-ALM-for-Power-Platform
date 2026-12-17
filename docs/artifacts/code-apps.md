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

**Know which CLI publishes the app.** Microsoft's current code-app ALM guidance publishes
with the npm-based Power Apps CLI (`pa app push --solution-id <solution-id>`). The Power
Platform CLI `pac code push` command is still in preview and Microsoft says it will be
replaced by the Power Apps CLI in a future release. ALM4Dataverse's
`codeAppPublishMethod = 'pac'` route still runs `pac code push`, so pin and authorise the
tool your chosen release path actually calls.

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

    Baseline: [ALM4Dataverse setup baseline](../implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse lets a solution entry list Code App project directories in `codeApps`. During
    BUILD and IMPORT it installs dependencies from the lockfile with `npm ci` using the
    configured `nodeVersion`, runs `npm run build` and includes only `power.config.json` and
    the configured build output in the artefact. Set `codeAppPublishMethod` to `'solution'`
    (the default) to patch the built files into the app's existing solution component before
    import (the app must already be a root component of that solution), or to `'pac'` to run
    `pac code push` after import and publishing; the `'pac'` method needs a suitable Power
    Platform API RBAC role, which Dataverse application-user roles alone don't grant. Guided
    component mappings can discover the Code App project and configure both values.

    Runtime files matching environment, credential or private-key patterns are rejected during
    packaging, but filename rules aren't arbitrary secret-content detection; treat that check
    as a safety net rather than a guarantee. See
    [Adding Dataverse components: Power Apps Code Apps](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-apps-code-apps),
    [Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
    [Node.js for Code Apps](https://alm4dataverse.github.io/stable/config/alm-config/#nodejs-for-code-apps) and
    [`solutions`](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).

=== "Custom Azure DevOps pipeline"

    Baseline: [custom Azure DevOps pipeline setup baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Run `npm ci` and `npm run build` with the required Node version. Choose one publish model per release: publish the built app with the Power Apps CLI (`pa app push --solution-id <solution-id>`, setting `PA_CLI_SOLUTION_ID` and `--non-interactive` with `PA_CLI_USE_SP_AUTH=true` and the three service-principal credential variables for unattended runs) or the preview `pac code push` command if your chosen model requires it, or package the built output into the solution through a reviewed step.

    Verify the built output is present in the artefact, run unit tests and smoke-test the launched app in the target. Don't copy `node_modules` or `.env` files into the artefact.

=== "Custom GitHub Actions workflow"

    Baseline: [custom GitHub Actions workflow setup baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Run `npm ci` and `npm run build` with `actions/setup-node`, then upload the build output as a workflow artefact or pack it into the solution before upload. Deploy solutions with `import-solution@v1`, or publish the built app with `pa app push` (`PA_CLI_SOLUTION_ID`, `--non-interactive`, `PA_CLI_USE_SP_AUTH=true` and the three service-principal credential variables from repository secrets) or the preview `pac code push` command only where your chosen publishing model requires it.

    Fail the build on a missing lock file or test failure, then run a post-deployment smoke test with a representative user account and verify the app launches from the target environment; code-app publishing and sharing remain separate environment steps.

## References and implementation resources

- [ALM for Power Apps Code Apps](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/how-to/alm) - supported lifecycle and publishing patterns.
- [Power Apps Code Apps overview](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/overview) - project structure and platform concepts.
- [Power Apps CLI command reference](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/reference/cli) - npm-based `pa app` commands, including `pa app push` with solution targeting and service-principal authentication.
- [Power Platform CLI code command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/code) - preview `pac code` commands, including `pac code push`; Microsoft points new work to the Power Apps CLI and says these commands will be deprecated in a future release.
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
