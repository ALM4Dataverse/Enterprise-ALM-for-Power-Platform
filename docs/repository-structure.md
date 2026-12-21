---
description: "Source control and repository structure for Power Platform teams: what belongs in Git, solution source formats, layouts and shared implementation structure."
---

# Source control and repository structure

Source control gives Power Platform work durable history: who changed what, when, and which version was released. It also gives makers, developers and platform teams a shared place to collaborate. It is the first habit that makes everything else in application lifecycle management (ALM) possible.

A repository only helps if it holds the right things, in a layout your pipeline and reviewers can work with. Repositories usually fail review because they hold the wrong files in the wrong shape, not because Git was the wrong tool.

Git is necessary but not sufficient. A commit does not validate a package, resolve a production connection, enforce an approval or prove a deployment succeeded. Get the boundary wrong and you spend your time reviewing unreadable diffs, chasing hand edits that vanish on the next export, or wondering why a file nobody meant to commit is in your secret scanning alerts.

That boundary is what belongs in Git: unpacked source versus packed artefacts, repository layouts, and the shared implementation trade-off. Branch protection and secrets hygiene live in [branches, reviews, and repository hygiene](branches-and-reviews.md); platform fit lives in [choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md); the portfolio view is in [scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md).

## Why source control is not enough

A common misconception is that connecting an environment to Git turns delivery into a controlled release process. Git records intent and history. Delivery still needs a build that turns source into an immutable package, identities and settings for each target, validation and approval gates, and evidence of what reached which environment.

![Source control sequence from maker edit and export through pull request review, numbered artefact build, deployment with target settings and returned evidence](assets/diagrams/source-control-sequence.svg)

*Figure 1. Source control captures and reviews change, while separate pipeline and environment stages turn that change into a deployable, auditable release.*

Figure 1 shows what Git does not supply. Export or unpack must be repeatable, review needs configured branch protection, the build must be reproducible and retained, and deployment must use the exact built artefact rather than re-exporting the environment. Three failure modes show why a commit alone is not a release:

- **Unreviewed changes.** A maker edits a shared environment after the release build. Git keeps the earlier commit while the environment moves on.
- **Mutable or unattached packages.** A team replaces a zip under the same name and version, or commits to a branch no pipeline watches.
- **Environment values in Git.** Connection IDs, URLs or test credentials are committed temporarily, then persist in history or reach the wrong environment.

Source control anchors a core [ALM principle](principles.md): a reviewable, versioned truth for application intent. [Designing solutions and branching models](solutions-and-branching.md) covers how solutions are split and how branches map to environments.

## What belongs in Git, and what does not

A Power Platform repository contains unpacked solution definitions, configuration, deployment metadata, data definitions, hooks and documentation. It should not contain secrets, build output or environment state. The boundary is about reproducibility, review and security.

| Item | Store in Git? | Where it belongs and why |
| --- | --- | --- |
| Unpacked solution source, publisher, and metadata | Yes | Primary source for managed packages; review customisations, publisher, versions, and dependencies. |
| Source code for plug-ins, PCF controls, web resources, code apps | Yes | Commit source and dependency locks; keep compiled output out. |
| `alm-config.psd1` or equivalent pipeline configuration | Yes | Non-secret intent: solutions, branches, assets, hooks, build behaviour. See [ALM configuration](https://alm4dataverse.github.io/stable/config/alm-config/). |
| Configuration data definitions and filtered exports | Yes, deliberately | Small app-owned rows with natural keys and reviewable diffs; never customer data or broad dumps. |
| Hooks, templates, Bicep/Terraform modules, portal and SharePoint assets | Yes | Executable release content. Exclude Terraform state, plans, and site-specific values. |
| Shared automation, docs, CODEOWNERS, policy files | Yes | Reusable templates/actions and ownership rules; reference shared code by a reviewed version. |
| Tool versions and dependency locks | Yes | Pin Power Platform CLI (PAC CLI), modules, runtime, and packages for repeatable builds. |
| Secrets, certificates, tokens, passwords | No | Store in the CI platform's secret store or a managed vault, scoped to environments. |
| Connection IDs, target URLs, environment-specific values | Usually no | Definitions belong in source; target values are supplied at deployment. Review formats that serialise values before committing. |
| Build artefacts, `bin/`, `obj/`, `node_modules/`, logs, reports | No | Keep packages in the artefact store or release system; add `.gitignore` for generated output. |
| Terraform state, backups, deployment history, customer data | No | Use approved remote backends and platform backups. Git tags record identity, not recoverable data. |

Test each file with two questions: would a reviewer need the diff to approve the release, and is it safe for every target? If not, keep it in protected CI configuration or an environment. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository) applies this rule in ALM4Dataverse.

> [!WARNING]
> **Exported data is repository content.** Treat configuration data and asset exports as
> code: filter deliberately, review diffs, and never commit customer data, credentials or
> environment-specific values.

## Unpacked solution source versus packed artefacts

A Dataverse solution is distributed as a compressed `.zip` file. Dataverse imports the zip, but it is poor for review because structure is buried in XML or archive entries. **Unpacking** decomposes the package into Git-tracked files; **packing** rebuilds it. Managed and unmanaged packaging determines whether the result is editable in a target.

| Layout | Typical files | Strengths and limits |
| --- | --- | --- |
| Classic XML layout | `Other/Solution.xml`, `Other/Customizations.xml`, component folders | Long established and common in existing repositories, including ALM4Dataverse's documented `solutions/<unique-name>/` layout. Diffs are verbose; canvas apps and modern flows are not represented as YAML. |
| YAML solution source format | `solutions/<UniqueName>/solution.yml` plus manifests, `publishers/<Publisher>/publisher.yml`, shared component folders | Used by native Dataverse Git integration and current CLI packing. Cleaner diffs, multiple solutions per root, canvas app `.msapp` files, and modern flows. Microsoft currently recommends it for new projects. |

Native Git integration always writes YAML and stores canvas app `.pa.yaml` source under the app's `Src` folder. See the [YAML format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format), the [SolutionPackager documentation](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), and the [format comparison](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files). ALM4Dataverse's documented layout uses `Other/Solution.xml`; confirm format compatibility before pairing it with a YAML repository.

Practical rules follow from the pack and unpack boundary:

- **Treat `solutions/` as generated output.** In ALM4Dataverse, EXPORT recreates `solutions/` from development, so hand edits are lost on the next export. Review pull-request diffs, but customise in Dataverse or through build mappings.
- **Do not commit both managed and unmanaged packages.** Build managed packages from one source. Committing both invites drift and obscures what deployed. [Building and validating a release](build-process.md) covers packaging.
- **Increment solution versions deliberately.** Changed content needs a new version. EXPORT increments versions and BUILD guards content collisions; see [version increments](https://alm4dataverse.github.io/stable/usage/exporting-changes/#version-increments) and [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).
- **Handle binaries and canvas apps consciously.** Build assemblies and bundles from source where possible. Azure DevOps has an effective single-file Git limit around 17 MB, so large canvas apps or assemblies can fail; split components. With Git integration, publish canvas apps before committing and avoid hand-editing `.pa.yaml` when code components exist.

## One authoritative source per component

More authoring tools do not have to mean more confusion, provided the team names the authoritative source for each component. A maker portal can remain the productive way to edit a flow or agent, a code project can be the source of an app or plug-in, and YAML or XML can hold solution definitions, but only one of those is the source the build reads. Treat exports, generated bundles and local copies as derived views with a controlled route back into the authoritative source.

This matters more when AI agents and makers edit in parallel. Two plausible changes to the same component are not a merge; they are competing candidate truths, and whichever export or import runs last wins. Agree the authority, review the real diff in Git, mark generated files as machine-managed, and keep one release route to production. [Who is the source of truth?](pro-code/source-of-truth.md) is the plain-language briefing for teams; [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md) covers the cloud-versus-local decision for agents.

## Repository structures: single-app, monorepo and shared automation

Repository structure determines who reviews a change, how independently an application releases, and how much automation is duplicated. Three patterns cover most Power Platform organisations.

**One repository per application.** Each app has its own repository for solution source, configuration, data, hooks and a few pipeline files; reusable logic lives in templates, actions or a shared repository. Reviews and permissions stay scoped and each app pins its automation version, but setup multiplies and cross-app changes need coordination.

**A monorepo containing several applications.** One repository holds multiple apps or solutions, often with path-filtered pipelines and shared policies. Discovery and atomic related changes improve, but branch state, pipelines and access control are coupled; a hotfix inherits every other app's branch state. Use path filters, path-scoped checks and clear ownership. A monorepo suits one team owning related solutions, not independent teams.

**A shared automation repository alongside app repositories.** The application repository holds app intent; the shared repository holds reusable templates, scripts, actions and pinned tooling, as in GitHub reusable workflows, Azure DevOps templates and ALM4Dataverse. Applications pin a branch, tag or commit, and shared changes need compatibility testing. Forks and imported copies are separate long-lived repositories; decide how to track upstream, review local changes and archive retired repositories.

The topology below shows the separation these structures should preserve.

![Repository topology showing versioned application and shared automation repositories connected to a CI platform, protected values, an artefact store, and Dataverse environments](assets/diagrams/repository-topology.svg)

*Figure 2. Repository topology separates application intent and shared automation from CI platform secrets, build artefacts, and runtime environment bindings.*

Only versioned source belongs in Git. The CI platform holds protected values and environment rules; the artefact store holds immutable builds and retention; Dataverse holds app users, settings and connections bound at run time. Exports return to Git only through a deliberate commit (Figure 3).

![Git repository, CI/CD pipeline, artefact store and Dataverse environment flow showing commit, publish, deploy, settings applied at deployment and export back to source](assets/diagrams/repository-release-flow.svg)

*Figure 3. Ownership of source, pipeline behaviour, artefacts, and runtime settings should be explicit; each layer has a different change cadence and access boundary.*

## Scaling across many repositories and projects

Starting from one template and copying it into each application repository feels cheap, but it creates a portfolio of large, divergent pipeline codebases. Each copy carries its own platform glue, packaging logic, deployment settings handling, approvals and security configuration. A platform task or action upgrade, a dependency patch or a security fix then has to be repeated and verified in every repository, often differently.

Controls and evidence drift between teams, and scarce platform expertise goes on maintaining duplicates instead of improving one delivery path.

ALM4Dataverse keeps each application repository thin. `alm-config.psd1` holds the delivery intent, `solutions/` holds exported solution source, `assets/`, `data/` and `hooks/` hold the application's content, and the generated workflow and pipeline files are short definitions that reference the shared implementation by `repository` and `ref`.

One shared implementation is upgraded deliberately and tested once. Ownership is explicit: platform maintainers own the shared templates, scripts, actions and their upgrades and security fixes, while application teams own their configuration, solutions, data, assets, hooks and platform controls. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) covers repository topology, shared-version rollout and ownership at portfolio scale.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives every application the same clean repository layout through guided setup, which discovers or creates it — export-owned solution source, configuration, data, assets and hooks you own, and small generated workflow and pipeline files — all declared in `alm-config.psd1`. Keep target values, secrets and generated output out of source, and treat generated folders as machine-managed.

To configure this, run guided setup once in each application repository to establish that layout and `alm-config.psd1`. Where the installed ALM4Dataverse release supports YAML solution source or a SolutionPackager map file, set `sourceFormat` and `mapFile` through guided setup or in `alm-config.psd1`; confirm preview status before switching from the documented classic XML layout. For more information see [application repository](https://alm4dataverse.github.io/stable/concepts/application-repository/) and [solutions and branching](solutions-and-branching.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

In your own pipelines the repository layout does the work: checkout, pack from unpacked source, publish the artefact. Nothing target-specific ever enters the build inputs.

```yaml
# GitHub Actions — build from source, publish once
on: [push]
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - uses: microsoft/powerplatform-actions/actions-install@<full-commit-sha>
        with: { pac-version-override: '<pinned-pac-version>' }
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - uses: actions/upload-artifact@<full-commit-sha>
        with: { name: ContosoCore, path: ./out/ContosoCore.zip }
```

Azure DevOps expresses the same shape with `PowerPlatformToolInstaller@2`, a `pac solution pack` script step and a `publish` step.

The discipline that makes this safe is layout, not syntax. Generated output, secrets and target values stay out of the packed folders, and anything the build reads must be committed or downloaded pinned.

## References and implementation resources

### Solution source formats and packing

- [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - team development workflow and XML versus YAML format comparison.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) - folder structure and manifest files for Git integration and current packing tools.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - command-line arguments, mapping files, and the relationship to PAC CLI.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - managed and unmanaged solutions, publishers, dependencies, update and upgrade behaviour.

### Dataverse Git integration

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - concepts, unmanaged source, and code-first considerations.
- [Connect Git integration to a Git platform](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) - environment versus solution binding and connecting multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - commit, pull, update, and conflict resolution behaviour.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) - `.pa.yaml` source and known limitations.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) - prerequisites, managed environments, platform support, single-branch behaviour, and file size limits.

### Power Platform CLI and platform building blocks

- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - install, authenticate, and use `pac` on Azure DevOps, GitHub and in scripts.
- [`pac solution` command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - export, unpack, pack, import, create-settings, and Solution Checker commands.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) - extension capabilities, service connection authentication, and task categories.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - individual task inputs for export, pack, import, and checker steps.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - available actions and authentication options.
- [GitHub Actions marketplace: Power Platform actions](https://github.com/marketplace/actions/powerplatform-actions) - action listings and source links.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and control problems, and how thin application repositories with one shared implementation scale.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) - branch protection, approvals, secrets, platform choice, and a repository checklist.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - platform fit, free versus paid limits and their impact on ALM4Dataverse.
- [Power Platform ALM principles and assessment](principles.md) - source of truth, review, ownership, and release control principles.
- [Power Platform environment roles and topology](environment-topology.md) - environment topology, tenant boundaries, and managed environment licensing.
- [Designing Power Platform solutions and branching models](solutions-and-branching.md) - solution segmentation, dependencies, and branch models.
- [Why ALM4Dataverse, and how alternatives compare](approach-comparison.md) - the primary route, custom pipeline alternatives, and enterprise fit boundaries.
- [Building and validating a Power Platform release](build-process.md) - how source becomes an immutable package.
- [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) and [importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) - how ALM4Dataverse synchronises development environments and source.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/) - pinning shared source, regenerating workflow and pipeline files, and upgrading safely.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - platform-specific credential and target configuration references.
