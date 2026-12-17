---
description: "How Power Platform teams use Git to manage solution source, configuration and shared automation, and how source-control approaches compare fairly."
---

# Power Platform source control and repository structure

Power Platform applications are built in editable environments. A maker can change a form, add a column, edit a flow or delete a component without a pull request, a review or a version number. Source control gives that work durable history—who changed what, when, and which version was released—and gives makers, developers and platform teams a shared place to collaborate.

In my experience, source control is the first habit that makes everything else in application lifecycle management (ALM) possible. It's necessary but not sufficient, though: a Git commit doesn't validate a package, resolve a production connection, enforce an approval or prove a deployment succeeded. This page gives you the overview: how common approaches handle source control and where each one fits. The practical detail lives in two focused pages:

- [Structuring a Power Platform source repository](repository-structure.md) covers why source control isn't enough on its own, what belongs in Git and what doesn't, unpacked solution source versus packed artefacts, and repository structures from single-app repositories to monorepos.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) covers branch protection, approvals, secrets and repository hygiene, choosing Azure DevOps or GitHub, and a decision checklist for a new repository.
- [Branching strategies and environments](branching-strategies.md) covers how branches map to development environments, from one shared branch to isolated feature branches, and how changes merge with source control or manual hand-offs.

Configuration keys and commands stay in the linked references.

## How common approaches handle source control

Each approach handles source differently. [Approaches compared](approaches.md) covers fit and operating costs in more depth.

| Approach | What it versions | Review and branching | Strength and main limitation |
| --- | --- | --- | --- |
| Manual export and import | Files a person saves, commits or shares | Team discipline and provider settings only | No new tooling; easy to miss changes or bypass review |
| Built-in Dataverse Git integration | Unmanaged solution changes in YAML, including canvas apps | In-product commit and pull; PRs and merges in provider | Maker-friendly and readable; one branch per binding, limited providers, managed-environment prerequisites |
| Power Platform Pipelines | Host-stored deployment artefacts and history, not Git | Sequential stages; optional Git or CI for review | Maker deployment, validation and retention; solution-only with managed targets |
| Custom Azure DevOps or GitHub pipelines | Layout the team designs with PAC CLI, Build Tools or Actions | Native pull requests, branch policies, reviews, checks | Maximum control; team owns packaging, identities, error handling and security |
| ALM4Dataverse | Unpacked solutions, config, data, assets, hooks, generated callers | Provider PRs and policies; EXPORT writes source to branches | Config-driven builds, ordering, settings and hooks on either provider; shared dependency and XML layout |
| Scripts or third-party accelerators | Whatever scripts or products package or sync | Varies by implementation | Can close a narrow gap or provide a product; support and exit paths vary |

### Manual export and import

Manual export and import appears in small apps: a maker exports, sends or stores the zip, and an administrator imports it. It can suffice for prototypes or one-off moves, but source control becomes optional documentation and shared environments are hard to coordinate.

### Dataverse Git integration

Built-in Dataverse Git integration brings source capture into the maker experience: makers open a solution's **Source control** page to review changes, resolve conflicts, commit and pull updates from Azure DevOps or GitHub. Environment binding maps all unmanaged solutions to one repository folder and branch; solution binding separates folders or branches, but one object can't belong to two bound solutions. It tracks unmanaged development source, so managed deployment still needs Power Platform Pipelines or CI.

The current [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) list managed environments as a prerequisite, support only Azure DevOps and GitHub, disallow cross-tenant use, bind one branch at a time, and require committing all pending solution changes.

### Power Platform Pipelines

Power Platform Pipelines orchestrates deployments rather than source control: it exports a solution on request, stores the artefact in a pipelines host, and promotes it through sequential stages. It offers host-side backups and deployment history and can pair with Git integration or CI, but it provides no branch collaboration or repository source files.

### Custom Azure DevOps or GitHub pipelines

Custom Azure DevOps or GitHub pipelines centre delivery on Git. Teams choose an unpacked layout, capture source with PAC CLI or provider tasks and actions, review through Git, and build packages in CI. [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) provide building blocks; the team owns orchestration, settings, validation and security.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse implements a repository-centric flow on Azure DevOps or GitHub. Each application repository holds unpacked source, `alm-config.psd1`, optional data and assets, hooks, and generated callers; shared implementation lives in a shared repository referenced explicitly. EXPORT writes changes to a branch, BUILD creates a numbered package, and DEPLOY installs it with target settings.

ALM4Dataverse treats the application repository as the durable definition of an application and the shared repository as a versioned dependency. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) keeps `solutions/` for EXPORT-managed source, `alm-config.psd1` for setup and delivery intent, `data/` for versioned configuration records, and generated workflows or pipelines as small callers into shared code.

- **EXPORT owns solution folders.** EXPORT writes unpacked source and increments changed solution versions, so hand edits under `solutions/` don't survive the next export. Use source mappings for built components; see [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/).
- **Generated callers stay generated.** Setup and APPLY-CONFIG create workflow or pipeline files from `alm-config.psd1`; edit configuration, commit and regenerate. See [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [updating](https://alm4dataverse.github.io/stable/usage/updating/).
- **Shared automation is pinned explicitly.** `repository` and `ref` identify the shared source and its branch, tag or commit. GitHub can use the public shared repository directly or a fork; Azure DevOps setup imports a copy. Pin a release tag or commit when changes need review before adoption.
- **Target values stay out of source.** Credentials, connection IDs, environment-variable values and process owners live in GitHub environments and secrets or Azure DevOps service connections, variable groups and environments; see [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/).
- **Format is a deliberate choice.** The documented layout uses XML under `solutions/<unique-name>/`. If the organisation standardises on YAML, verify that the chosen pipeline, mappings and hooks support it before migrating.

ALM4Dataverse doesn't replace branch policies, testing or backups. Configure reviewers and status checks in Azure DevOps branch policies or GitHub rulesets. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page lists boundaries, and [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) maps branches to environments.

</aside>

## Strengths, limitations, and fit boundaries

| Approach | Strong fit | Poor fit or boundary |
| --- | --- | --- |
| Manual export and import | A prototype, one-off tenant move, or temporary recovery without automation | Frequent releases, several makers, change control, or proving which package deployed |
| Built-in Dataverse Git integration | Maker-heavy fusion teams on Azure DevOps or GitHub that can meet managed-environment requirements | XML layouts, cross-tenant repositories, automated branch switching, or no managed environments; deployment needs Pipelines or CI |
| Power Platform Pipelines | In-product deployment of single solutions into managed environments where host-side retention matters | Data, assets, hooks, or multiple solutions in one release; non-managed targets; cross-tenant delivery; deep branch review |
| Custom Azure DevOps or GitHub pipelines | Teams with CI/CD skills, code-first components, custom validation, or unusual data and infrastructure needs | No platform-engineering capacity or a mandate to minimise pipeline maintenance |
| ALM4Dataverse | Teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks and provider approvals without managed targets | Maker-only in-product deployment, immediate cross-tenant support, or automation that never needs configuration or shared-code upgrades |
| Scripts or third-party accelerators | A narrow, well-understood gap or an evaluated product with a clear support and exit path | New projects considering the retired ALM Accelerator, or scripts without an owner, tests, pinning or credential isolation |

The trade-off is **control versus operating cost**. More control over source layout, packaging, validation and approvals means more pipeline code, identities and review work. A small team with one solution and simple managed targets may get adequate value from in-product capabilities; a multi-solution product with code components and configuration data usually needs a repository-centred process. Keeping source in standard Git and artefacts accessible hedges against lock-in.

## References and custom-pipeline building blocks

### Microsoft Learn: ALM and solution source

- [Application lifecycle management basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control, and automation concepts.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - managed and unmanaged solutions, publishers, dependencies, update and upgrade behaviour.
- [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - team development workflow and XML versus YAML format comparison.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) - folder structure and manifest files for Git integration and current packing tools.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) - command-line arguments, mapping files, and the relationship to PAC CLI.

### Dataverse Git integration

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - concepts, unmanaged source, and code-first considerations.
- [Connect Git integration to a Git provider](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) - environment versus solution binding and connecting multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) - commit, pull, update, and conflict resolution behaviour.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) - prerequisites, managed environments, provider support, single-branch behaviour, and file size limits.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) - `.pa.yaml` source and known limitations.
- [Connect and disconnect Dataverse from Git by using code](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/git-api) - API entry points for bind, commit, and pull operations.

### Power Platform CLI and provider building blocks

- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - install, authenticate, and use `pac` across providers and scripts.
- [`pac solution` command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - export, unpack, pack, import, create-settings, and Solution Checker commands.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) - extension capabilities, service connection authentication, and task categories.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - individual task inputs for export, pack, import, and checker steps.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - available actions and authentication options.
- [GitHub Actions marketplace: Power Platform actions](https://github.com/marketplace/actions/powerplatform-actions) - action listings and source links.
- [Power Platform Pipelines overview](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) - how host-stored solution deployment differs from Git-based delivery.

## Related reading

- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git, solution source formats, and repository structures.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) - branch protection, approvals, secrets, provider choice, and a repository checklist.
- [Branching strategies and environments](branching-strategies.md) - branch-to-environment mapping, parallel work and merging changes.
- [Power Platform ALM principles and best practices](principles.md) - source of truth, review, ownership, and release control principles.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) - environment topology, solution segmentation, and branch models.
- [Power Platform ALM approaches compared](approaches.md) - fit, trade-offs, hybrid patterns, and exit paths across manual, built-in, custom, and framework approaches.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) - how source becomes an immutable package.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) - supported branch and environment patterns in ALM4Dataverse.
- [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) and [importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) - how ALM4Dataverse synchronises development environments and source.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/) - pinning shared source, regenerating callers, and upgrading safely.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - provider-specific credential and target configuration references.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on providers, branch policies, repositories, and licensing.
