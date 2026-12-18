---
description: "How to manage Power Apps canvas apps in enterprise ALM: solutions, YAML source control, publication, connections, environment settings, testing and limits."
---

# Power Apps canvas apps in ALM

Canvas apps are built visually in Power Apps Studio, which makes them feel different from code-first assets. Underneath, a canvas app is still a solution component with data sources, connections, environment-specific values, formulas, components and a published version. Treat it with the same release discipline as the rest of the application and you avoid the usual failures: an imported app that points at a development list, source code nobody can merge, or a published version that differs from the one tested. The Implementation with ALM4Dataverse section shows how the primary enterprise route handles canvas app source format, packaging and deployment, and the capability comparison explains what custom provider routes would have to extend.

This page covers canvas apps specifically. Power Apps Code Apps have their own [Code Apps in ALM](artifacts/code-apps.md) guide, and shared connection procedures live in [Connections and connection references in ALM](connections-and-connection-references.md).

## What a canvas app release has to cover

A canvas app isn't just the screens. A usable release coordinates:

- **The app and its components.** App properties, screens, formulas, components and any component library dependencies. Changes to formulas or visibility are functional changes, even if the visual layout barely moves.
- **Data sources and connections.** Dataverse tables, SharePoint lists, Office 365 services, custom connectors and flows. In a solution-aware app, connectors should bind to connection references rather than a personal connection.
- **Environment-specific values.** Site URLs, list names, API endpoints, tenant or document locations, and app links. Environment variables carry these values, including data-source environment variables where a canvas app needs a target data source.
- **Solution dependencies.** Canvas apps commonly depend on Dataverse tables, cloud flows, custom connectors, environment variables, connection references and the security roles used by their data sources. Add required objects before export; custom connectors belong in their own solution deployed first.
- **Sharing and permissions.** App sharing with users, groups, security roles, Teams or the organisation's app catalogue isn't reliably carried by a solution. Plan who can use and edit the app in each environment, and verify it after deployment.
- **The published version.** Users see the published app, not an unpublished Studio draft. The version you test must be the version you publish and promote.

## Use solutions, not app packages

Canvas app packages (exported from the Apps list) are for basic import and export when Dataverse isn't available. They aren't an ALM mechanism: packages aren't compatible with solution packages, unsupported for apps with Dataverse dependencies such as flows or connection references, and don't give you managed promotion, settings files or dependency ordering.

Use a Dataverse solution with a custom publisher and prefix. Work in an unmanaged solution in development, export a managed solution for downstream environments, and promote the same package through test and production. Put the canvas app in the same solution as tightly coupled tables, flows and connection references when they release together; use a separate solution only when a component genuinely needs an independent cadence.

## Source control and current format quirks

Microsoft's canvas app source format has changed enough that older tutorials can send you down the wrong path. Current guidance:

- **Power Platform Git integration is the supported path.** This feature, also documented as Dataverse Git integration, writes the solution in YAML source-control format; canvas app source is represented as `.pa.yaml` files (for example `App.pa.yaml`, one file per screen and files for components) under the app's source folder. The files inside the `\Src` folder are the intended source-control input; don't treat other JSON files inside `.msapp` as source because they aren't stable between saves.
- **Publication controls what you can commit.** Canvas app changes aren't available to commit through Git integration until the app is published. Publish in the development environment, then commit the source.
- **The YAML is mainly for review.** The `.pa.yaml` schema is still evolving and the generated source is intended primarily for reviewing changes made in Studio. Make significant edits in Power Apps Studio. Minor edits directly in the repository can be pulled back into the app when using Power Platform Git integration, but only if you accept the risk; external editing, merging and conflict resolution are supported only in Power Platform Git integration.
- **Code components block direct YAML edits.** You can't edit `.pa.yaml` files directly in the repository if the app contains code components; editing them prevents the app from running. If you do corrupt the source, reopen a previous app version in the maker portal. `pac canvas pack` and `pac canvas unpack` are deprecated; use Power Platform Git integration for source control. `pac canvas create` is generally available, and other canvas CLI commands remain for specific operations.
- **YAML solution format matters.** Canvas app `.msapp` components and modern flows are supported only in the YAML solution source-control format; the legacy XML format doesn't support `.msapp`. Microsoft's current FAQ says `pac solution pack` supports YAML, while `unpack`, `clone` and `sync` don't yet support YAML. Verify that your pipeline's pack/unpack path supports the format before moving canvas apps; a pipeline that only unpacks XML isn't ready for them.
- **Large apps hit source-control limits.** Git integration batches and squash-merges solution commits, but an individual file that exceeds provider limits can still fail a commit; Azure DevOps base64-encodes files, reducing the practical limit to roughly 17 MB. Large canvas apps, PCF bundles and binaries are common culprits. Split oversized apps into component libraries or smaller apps where practical.

## Environment configuration, connections and deployment

A canvas app's data sources are the usual source of environment leakage. Follow the connection procedure before deploying:

1. Create the connection in each target environment for every connector the app uses, complete consent and share it with the intended users and process owner. A development connection ID isn't valid in test or production.
2. Use connection references in the solution. Existing canvas apps moved into a solution may still bind directly to a connection; Microsoft notes that some canvas app migrations require removing the data source and adding it again with the associated connection reference.
3. Use environment variables for site URLs, list names, API endpoints and other target values; use Secret variables backed by Key Vault for secrets. Keep values out of Git and supply them in the deployment settings file for the target.
4. Import custom connectors first if the app uses them, followed by the canvas app solution with target connection references and environment variable values mapped in deployment settings.
5. Publish the imported app before sharing it, configure app sharing and permissions, and verify that users in the target can open it and read the right data.

After deployment, check that app links or URLs used by other solutions aren't hard-coded to the development environment. App IDs and environment URLs change between environments; use environment variables and dynamic links where integrations or Teams need the app. Share the app with the right Entra groups or security roles and test as a real user, not only as an app author or system administrator.

## Testing and validation

Canvas apps mix UI, formulas, connectors and permissions, so one check isn't enough:

- **App checker and Solution Checker** catch formula, accessibility, performance and packaging issues; they don't prove behaviour.
- **Test Studio** provides low-code canvas app tests where its component and control support fits the app.
- **Power Platform Playwright samples** are Microsoft's current open-source framework for end-to-end canvas app journeys, with authentication helpers and CI/CD integration. Focus on high-value user journeys rather than every screen.
- **Test with real roles.** Permission gaps, data-source sharing and Office 365 connector consent failures are invisible to System Administrator accounts. Sign in as representative users in the target environment.
- **Smoke test after deploy.** Open the published app in its target channel, trigger a read and a write, confirm flows and connectors behave, and check analytics or monitoring if available.

Keep the evaluation gap in mind: a passing formula check and a successful import don't prove a user can complete a task. Add one or two smoke checks per critical journey to the deployment gate.

## Common canvas app deployment quirks

- Git integration can't capture changes until the app is published.
- `.pa.yaml` source may be incomplete or changing; review changes in pull requests, don't treat it as a fully editable codebase, and never hand-edit apps with code components via YAML.
- Canvas app packages don't support ALM or Dataverse dependencies; solution packages do.
- Existing app data sources may need re-adding to pick up connection references.
- App sharing, security roles and Teams/channel deployment are separate environment configuration steps.
- Source control tools built around legacy XML unpacking may not support YAML canvas source; check pipeline compatibility before adopting them.
- Large apps and component libraries can exceed repository or tool file-size limits; modularise or split them.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for solution export, build and deployment. A canvas app is a solution component, so list its solution in `alm-config.psd1` in dependency order and list any custom connector solution it uses first.

Source format is the page-specific trap. Current Microsoft guidance supports canvas app `.msapp` components in the YAML solution source-control format, while ALM4Dataverse's documented default layout uses XML under `solutions/<unique-name>/`. Confirm that your ALM4Dataverse release, mappings and hooks support YAML canvas source before placing a canvas app on that path; otherwise keep canvas apps on a YAML-capable Git integration/pipeline route and promote them alongside the solution release. See [repository structure](repository-structure.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match the ALM4Dataverse baseline for canvas apps, including
the source-format limit noted above. Microsoft's supported source-control path for canvas
apps is Power Platform Git integration writing `.pa.yaml` files, so custom routes depend on
provider Git support and on unpack/pack tooling that understands the solution source format.
See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks,
actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides Azure Repos, branch policies, YAML pipelines and templates,
environments with approvals and checks, variable groups and Key Vault-backed groups, service
connections, pipeline artefacts, retention, deployment history and Azure Artifacts feeds,
and Power Platform Git integration connects development solutions to Azure DevOps
repositories.
Power Platform Build Tools tasks and the Power Platform CLI add solution unpack, pack,
import, export and settings operations, and a pipeline can run `pac` commands for finer
control. Those primitives can build and import a canvas app solution, but matching
ALM4Dataverse would mean building and maintaining its configured dependency ordering,
build-once numbered artefacts, manifests, target connection-reference and data-source or
environment-variable mapping, hooks, configuration data, evidence and drift comparison
first. Canvas-specific extensions would include verifying that the pipeline's unpack and
pack tasks or PAC version support the solution source format you use, keeping `.pa.yaml`
source under Power Platform Git integration and publishing in Studio before committing,
handling the code-component restriction on direct `.pa.yaml` edits, watching provider
file-size limits for large apps and component libraries, and treating post-import
publication, sharing with users or security groups, data-source re-binding to connection
references and real-user smoke testing as owned environment steps. Because ALM4Dataverse's
documented default layout uses legacy XML solution source, a custom YAML-capable pipeline
may be needed until your ALM4Dataverse release, mappings and hooks support YAML canvas
source; that remains an explicit extension and maintenance burden rather than a free
comparison advantage.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and
CODEOWNERS, environments with protection rules and reviewers depending on plan, secrets and
variables, OpenID Connect federation, workflow artifacts, Releases and run history, and Power
Platform Git integration connects development solutions to GitHub repositories. Microsoft's
Power Platform Actions and the Power Platform CLI provide solution pack, import, export and
deployment settings operations, and script steps can call `pac` commands. They can deliver
the managed solution, but matching ALM4Dataverse would mean building and maintaining the same
configured ordering, immutable numbered artefacts and manifests, target connection and
environment value mapping, hooks, configuration data, drift comparison and evidence
reporting, plus plan-aware approval gates. Canvas-specific gaps would include checking YAML
solution source-format support in your chosen pack and import path, reviewing `.pa.yaml`
changes under Power Platform Git integration after publishing in Studio, respecting
code-component restrictions and repository file-size limits, and owning post-import
publication, sharing, data-source binding and real-user smoke tests. As with Azure DevOps,
the YAML canvas source limit in ALM4Dataverse's documented default layout means confirming
release support or maintaining a YAML-capable companion route.

## References and implementation resources

- [Source code files for canvas apps (`.pa.yaml`)](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml) - active source format, `.msapp` extraction, retired formats and limitations.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) - publishing before commit, `.pa.yaml` structure, editing guidance and code-component limitation.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) - YAML folder layout, pack/unpack support and file-size behaviour.
- [Overview of exporting and importing canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/export-import-app) and [Export and import canvas app packages](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/export-import-app-package) - why app packages differ from solutions.
- [Power Platform CLI canvas command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/canvas) - `pac canvas` commands, deprecated pack/unpack and `create`.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) and [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - XML versus YAML solution formats and canvas app support.
- [Use data source environment variables in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables-data-source-canvas-apps) - target data-source configuration.
- [Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) and [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - solution build and deployment options.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Power Apps Code Apps in ALM](artifacts/code-apps.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Power Platform source control and repository structure](source-control.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Environment roles and topology](environment-topology.md)
- [Glossary](glossary.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
