---
description: "How to version, build, choose a publish method for, package and reliably promote Power Apps Code Apps alongside your Dataverse solutions in ALM."
---

# Power Apps Code Apps in ALM

A Power Apps Code App combines a front-end code project with Power Platform metadata. You
can package it into a Dataverse solution before import, or publish it separately after the
solution is in place. Either workflow needs pinned dependencies, deterministic build
output and an explicit rule for which publishing method a release uses. Pick that rule
once and stick to it.

ALM4Dataverse is the primary enterprise implementation route this guide uses for Code Apps.
Custom Azure DevOps pipelines and custom GitHub Actions workflows are compared later on
native capability and what you would extend to match.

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

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse lets a solution entry list Code App project directories in `codeApps`. During
BUILD and IMPORT it installs dependencies from the lockfile with `npm ci` using the
configured `nodeVersion`, runs `npm run build` and includes only `power.config.json` and the
configured build output in the artefact. Set `codeAppPublishMethod` to `'solution'` (the
default) to patch the built files into the app's existing solution component before import
(the app must already be a root component of that solution), or to `'pac'` to run
`pac code push` after import and publishing; the `'pac'` method needs a suitable Power
Platform API RBAC role, which Dataverse application-user roles alone don't grant. Guided
component mappings can discover the Code App project and configure both values. Where
several code projects don't share output paths or an npm workspace, BUILD compiles them
concurrently under `build.parallel` / `build.maxParallel` (default 2).

Runtime files matching environment, credential or private-key patterns are rejected during
packaging, but filename rules aren't arbitrary secret-content detection; treat that check as
a safety net rather than a guarantee. See
[Adding Dataverse components: Power Apps Code Apps](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-apps-code-apps),
[Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/),
[Node.js for Code Apps](https://alm4dataverse.github.io/stable/config/alm-config/#nodejs-for-code-apps) and
[`solutions`](https://alm4dataverse.github.io/stable/config/alm-config/#solutions).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides build agents and pipeline steps for Node.js toolchain setup and npm
builds, environments with approvals, variable groups and Key Vault-backed groups, service
connections and pipeline artefacts. Power Platform Build Tools and the Power Platform CLI
import and publish solutions, and the npm-based Power Apps CLI (`pa app push` with solution
targeting and service-principal authentication) publishes Code Apps; the preview
`pac code push` command remains a possible route with planned deprecation. The provider has
no native Code App project discovery, build-and-package contract or publish-method rule. To
match the ALM4Dataverse baseline you would have to build and maintain project discovery and
configuration tooling; pinned `nodeVersion` setup, lockfile-driven dependency installation
and production build; selective packaging that includes only `power.config.json` and the
configured build output while rejecting runtime environment, credential and private-key
files as a safety net; a consistent choice between patching the existing app component
before import and pushing after publish, with retry behaviour that doesn't mix methods;
pinned and authorised CLI versions with the service-principal permissions each needs,
including the move away from preview `pac code push`; and evidence retention, unit tests and
a target smoke test with a representative user. The app must already be a root component of
the solution when patching, and service-principal permissions for the preview route need
attention.

### Custom GitHub Actions workflow

GitHub Actions provides Node setup and build steps, workflow artefacts, environments with
protection rules and reviewers (depending on plan), variables and secrets, OpenID Connect
federation, reusable workflows and composite actions. Microsoft's Power Platform Actions
deploy solutions, and Code Apps can be published with the Power Apps CLI (`pa app push` with
solution targeting and service-principal authentication) or the preview `pac code push`
command. It has no native Code App project discovery, packaging contract or publish-method
rule. To match the ALM4Dataverse baseline you would have to build and maintain project
discovery and configuration tooling; pinned Node.js setup and lockfile-driven builds that
fail on a missing lockfile or test failure; artefact assembly that includes only the Power
Platform configuration and required build output and excludes `node_modules`, `.env` files
and other runtime secrets; one documented publish model per release with consistent retry
behaviour; CLI pinning and service-principal credential handling from repository secrets or
OIDC, including migration away from preview `pac code push`; and a post-deployment smoke test
with a representative user account plus retained evidence. Code App publishing and sharing
remain separate environment steps, and you own action pinning, plan-aware approval gates and
workflow maintenance.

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
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Power Pages sites in ALM](power-pages-sites.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Testing and validation](../testing-validation.md)
- [Building and validating a Power Platform release](../build-process.md)
