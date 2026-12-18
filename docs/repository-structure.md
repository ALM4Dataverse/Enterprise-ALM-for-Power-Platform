---
description: "What belongs in a Power Platform Git repository, how unpacked solution source compares with packed artefacts, and how to structure application repositories."
---

# Structuring a Power Platform source repository

Source control gives Power Platform work durable history—who changed what, when, and which version was released—and gives makers, developers and platform teams a shared place to collaborate. But a repository only helps you if it holds the right things, in a layout your pipeline and your reviewers can actually work with. I've seen repositories fail review not because Git was the wrong tool, but because it held the wrong files in the wrong shape.

Get this wrong and you'll spend your time reviewing unreadable diffs, chasing hand edits that vanish on the next export, or wondering why a file nobody meant to commit is sitting in your secret scanning alerts. This page covers what belongs in Git, how unpacked solution source differs from packed packages, and how repository structures work with ALM4Dataverse, the book's primary enterprise implementation route, and what custom Azure DevOps or GitHub Actions automation would have to add to match. It also explains why many repositories with copied or bespoke pipelines become a maintenance burden and how ALM4Dataverse keeps application repositories thin. Branch protection, approvals, secrets hygiene and choosing a provider live in [branches, reviews, and repository hygiene](branches-and-reviews.md).

## Why source control is not enough

A common misconception is that connecting an environment to Git turns delivery into a controlled release process. Git records intent and history, but delivery still needs a build that turns source into an immutable package, identities and settings for each target, validation and approval gates, and evidence of what reached which environment.

![Source control sequence from maker edit and export through pull request review, numbered artefact build, deployment with target settings and returned evidence](assets/diagrams/source-control-sequence.svg)

*Figure 1. Source control captures and reviews change, while separate pipeline and environment stages turn that change into a deployable, auditable release.*

Figure 1 shows what Git doesn't supply. Export or unpack must be repeatable, review needs configured branch protection, the build must be reproducible and retained, and deployment must use the exact built artefact rather than re-exporting the environment.

Three failure modes show why a commit alone isn't a release:

- **Unreviewed changes.** A maker edits a shared environment after the release build; Git keeps the earlier commit while the environment moves on.
- **Mutable or unattached packages.** A team replaces a zip under the same name and version, or commits to a branch no pipeline watches.
- **Environment values in Git.** Connection IDs, URLs or test credentials are committed temporarily, then persist in history or reach the wrong environment.

Source control anchors a core [ALM principle](core-principles.md): a reviewable, versioned truth for application intent. The rest of this page keeps that truth clean and connects it to build and deployment.

## What belongs in Git, and what does not

A Power Platform repository contains unpacked solution definitions, configuration, deployment metadata, data definitions, hooks and documentation. It shouldn't contain secrets, build output or environment state; the boundary is about reproducibility, review and security.

| Item | Store in Git? | Where it belongs and why |
| --- | --- | --- |
| Unpacked solution source, publisher, and metadata | Yes | Primary source for managed packages; review customisations, publisher, versions, and dependencies. |
| Source code for plug-ins, PCF controls, web resources, code apps | Yes | Commit source and dependency locks; keep compiled output out. |
| `alm-config.psd1` or equivalent pipeline configuration | Yes | Non-secret intent: solutions, branches, assets, hooks, build behaviour. See [ALM configuration](https://alm4dataverse.github.io/stable/config/alm-config/). |
| Configuration data definitions and filtered exports | Yes, deliberately | Small app-owned rows with natural keys and reviewable diffs; never customer data or broad dumps. |
| Hooks, templates, Bicep/Terraform modules, portal and SharePoint assets | Yes | Executable release content. Exclude Terraform state, plans, and site-specific values. |
| Shared automation, docs, CODEOWNERS, policy files | Yes | Reusable templates/actions and ownership rules; reference shared code by a reviewed version. |
| Tool versions and dependency locks | Yes | Pin Power Platform CLI (PAC CLI), modules, runtime, and packages for repeatable builds. |
| Secrets, certificates, tokens, passwords | No | Store in the CI provider's secret store or a managed vault, scoped to environments. |
| Connection IDs, target URLs, environment-specific values | Usually no | Definitions belong in source; target values are supplied at deployment. Review formats that serialise values before committing. |
| Build artefacts, `bin/`, `obj/`, `node_modules/`, logs, reports | No | Keep packages in the artefact store or release system; add `.gitignore` for generated output. |
| Terraform state, backups, deployment history, customer data | No | Use approved remote backends and platform backups. Git tags record identity, not recoverable data. |

Test each file: would a reviewer need the diff to approve the release, and is it safe for every target? If not, keep it in protected CI configuration or an environment. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository) applies this rule in ALM4Dataverse.

> [!WARNING]
> **Exported data is repository content.** Treat configuration data and asset exports as
> code: filter deliberately, review diffs, and never commit customer data, credentials or
> environment-specific values.

## Unpacked solution source versus packed artefacts

A Dataverse solution is distributed as a compressed `.zip` file. It's what Dataverse imports, but it's poor for review because structure is buried in XML or archive entries. **Unpacking** decomposes the package into Git-tracked files; **packing** rebuilds it. Managed and unmanaged packaging determines whether the result is editable in a target.

| Layout | Typical files | Strengths and limits |
| --- | --- | --- |
| Classic XML layout | `Other/Solution.xml`, `Other/Customizations.xml`, component folders | Long established and common in existing repositories, including ALM4Dataverse's documented `solutions/<unique-name>/` layout. Diffs are verbose; canvas apps and modern flows are not represented as YAML. |
| YAML solution source format | `solutions/<UniqueName>/solution.yml` plus manifests, `publishers/<Publisher>/publisher.yml`, shared component folders | Used by native Dataverse Git integration and current CLI packing. Cleaner diffs, multiple solutions per root, canvas app `.msapp` files, and modern flows. Microsoft currently recommends it for new projects. |

Native Git integration always writes YAML and stores canvas app `.pa.yaml` source under the app's `Src` folder. See the [YAML format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format), the [SolutionPackager documentation](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), and the [format comparison](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files). ALM4Dataverse's documented layout uses `Other/Solution.xml`; confirm format compatibility before pairing it with a YAML repository.

Practical rules follow from the pack and unpack boundary:

- **Treat `solutions/` as generated output.** In ALM4Dataverse, EXPORT recreates `solutions/` from development, so hand edits are lost on the next export. Review pull-request diffs, but customise in Dataverse or through build mappings.
- **Don't commit both managed and unmanaged packages.** Build managed packages from one source; committing both invites drift and obscures what deployed.
- **Increment solution versions deliberately.** Changed content needs a new version. EXPORT increments versions and BUILD guards content collisions; see [version increments](https://alm4dataverse.github.io/stable/usage/exporting-changes/#version-increments) and [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).
- **Handle binaries and canvas apps consciously.** Build assemblies and bundles from source where possible. Azure DevOps has an effective single-file Git limit around 17 MB, so large canvas apps or assemblies can fail; split components. With Git integration, publish canvas apps before committing and avoid hand-editing `.pa.yaml` when code components exist.

## Repository structures: application repositories, shared automation, and monorepos

Repository structure determines who reviews a change, how independently an application releases, and how much automation is duplicated. Three patterns cover most Power Platform organisations.

**One repository per application.** Each app has its own repository for solution source, configuration, data, hooks and a few pipeline files; reusable logic lives in templates, actions or a shared repository. Reviews and permissions stay scoped and each app pins its automation version, but setup multiplies and cross-app changes need coordination.

**A monorepo containing several applications.** One repository holds multiple apps or solutions, often with path-filtered pipelines and shared policies. Discovery and atomic related changes improve, but branch state, pipelines and access control are coupled; a hotfix inherits every other app's branch state. Use path filters, path-scoped checks and clear ownership. A monorepo suits one team owning related solutions, not independent teams.

**A shared automation repository alongside app repositories.** The application repository holds app intent; the shared repository holds reusable templates, scripts, actions and pinned tooling, as in GitHub reusable workflows, Azure DevOps templates and ALM4Dataverse. Applications pin a branch, tag or commit, and shared changes need compatibility testing. Forks and imported copies are separate long-lived repositories; decide how to track upstream, review local changes and archive retired repositories.

The topology below shows the separation these structures should preserve.

![Repository topology showing versioned application and shared automation repositories connected to a CI provider, protected values, an artefact store, and Dataverse environments](assets/diagrams/repository-topology.svg)

*Figure 2. Repository topology separates application intent and shared automation from CI provider secrets, build artefacts, and runtime environment bindings.*

Only versioned source belongs in Git. The CI provider holds protected values and environment rules; the artefact store holds immutable builds and retention; Dataverse holds app users, settings and connections bound at run time. Exports return to Git only through a deliberate commit (Figure 3).

![Git repository, CI/CD pipeline, artefact store and Dataverse environment flow showing commit, publish, deploy, settings applied at deployment and export back to source](assets/diagrams/repository-release-flow.svg)

*Figure 3. Ownership of source, pipeline behaviour, artefacts, and runtime settings should be explicit; each layer has a different change cadence and access boundary.*

## Scaling across many repositories and projects

Starting from one template and copying it into each application repository feels cheap, but it creates a portfolio of large, divergent pipeline codebases. Each copy carries its own copy of provider glue, packaging logic, deployment settings handling, approvals and security configuration. A provider task or action upgrade, a dependency patch or a security fix then has to be repeated and verified in every repository, often differently. Controls and evidence drift between teams, and scarce platform expertise is spent maintaining duplicates and chasing inconsistencies rather than improving one delivery path.

ALM4Dataverse keeps each application repository thin: `alm-config.psd1` holds the delivery intent, `solutions/` holds exported solution source, `assets/`, `data/` and `hooks/` hold the application's assets, versioned configuration records and hooks, and the generated callers are small workflows or pipelines that reference the shared implementation by `repository` and `ref`. One shared implementation is upgraded deliberately and tested once, and ownership is explicit: platform and shared maintainers own the shared templates, scripts, actions and their upgrades and security fixes, while application teams own their configuration, solutions, data, assets, hooks and provider controls. [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) covers repository topology, shared-version rollout and ownership at portfolio scale.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) documents the files and ownership rules. `solutions/` is generated by EXPORT, so hand edits are lost on the next export; use source mappings for built components ([exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/)). `alm-config.psd1` drives generated callers; edit configuration, commit and regenerate rather than editing generated workflows or pipelines ([re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup), [updating](https://alm4dataverse.github.io/stable/usage/updating/)).

`repository` and `ref` pin the shared source and its branch, tag or commit; GitHub can use the public shared repository directly or a fork, while Azure DevOps setup imports a copy. The documented layout uses XML under `solutions/<unique-name>/`; if the organisation standardises on YAML, verify the chosen pipeline, mappings and hooks support it before migrating. [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) lists the boundaries ALM4Dataverse leaves to your team.

## Capability and extension comparison

ALM4Dataverse is the book's primary enterprise implementation route. The custom routes below are compared on the repository and source-layout capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Repos provides folders, branch policies, path-scoped reviewers and repository permissions, and Azure Pipelines provides YAML templates that can be split into a separate repository or folder with explicit version references. To match ALM4Dataverse, a custom pipeline would have to define and maintain its own layout for `solutions/`, `data/`, `assets/` or `hooks/`, `infra/` and `pipelines/`, keep deployment settings templates and generated manifests without populated target values or secrets, version shared pipeline templates, protect pipeline paths with path-scoped reviewers, and provide a README and local validation guidance. `alm-config.psd1` appears only if the team also uses ALM4Dataverse.

### Custom GitHub Actions workflow

GitHub provides `.github/workflows/`, composite actions or reusable workflows in a shared repository, CODEOWNERS, branch rulesets and dependency lock files. To match ALM4Dataverse, a custom workflow would have to define and maintain its repository layout, lock files for Node or tool dependencies, reusable workflows referenced by commit SHA or a protected tag, path-scoped reviewers for workflow and hook script paths, and pull-request checks that keep credentials, populated deployment settings, `.env` files, private transcripts and target identifiers out of the repository.

## References and implementation resources

### Solution source formats and packing

- [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - team development workflow and XML versus YAML format comparison.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) - folder structure and manifest files for Git integration and current packing tools.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - command-line arguments, mapping files, and the relationship to PAC CLI.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - managed and unmanaged solutions, publishers, dependencies, update and upgrade behaviour.

### Dataverse Git integration

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - concepts, unmanaged source, and code-first considerations.
- [Connect Git integration to a Git provider](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) - environment versus solution binding and connecting multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - commit, pull, update, and conflict resolution behaviour.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) - `.pa.yaml` source and known limitations.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) - prerequisites, managed environments, provider support, single-branch behaviour, and file size limits.

### Power Platform CLI and provider building blocks

- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - install, authenticate, and use `pac` across providers and scripts.
- [`pac solution` command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - export, unpack, pack, import, create-settings, and Solution Checker commands.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) - extension capabilities, service connection authentication, and task categories.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - individual task inputs for export, pack, import, and checker steps.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - available actions and authentication options.
- [GitHub Actions marketplace: Power Platform actions](https://github.com/marketplace/actions/powerplatform-actions) - action listings and source links.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and control problems, and how thin application repositories with one shared implementation scale.
- [Power Platform source control and repository structure](source-control.md) - source-control approaches, fit and operating cost.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) - branch protection, approvals, secrets, provider choice, and a repository checklist.
- [Power Platform ALM principles and assessment](principles.md) - source of truth, review, ownership, and release control principles.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) - environment topology, solution segmentation, and branch models.
- [Power Platform ALM approaches](approaches.md) - fit, trade-offs, hybrid patterns, and exit paths for ALM4Dataverse and custom alternatives.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) - how source becomes an immutable package.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) and [importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) - how ALM4Dataverse synchronises development environments and source.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/) - pinning shared source, regenerating callers, and upgrading safely.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - provider-specific credential and target configuration references.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on providers, branch policies, repositories, and licensing.
