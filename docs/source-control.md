---
description: "How Power Platform teams use Git to manage solution source, configuration and shared automation, and how source-control approaches compare fairly."
---

# Power Platform source control and repository structure

Power Platform applications are built in editable environments. A maker can change a form, add a column, edit a flow or delete a component without a pull request, a review or a version number. Source control gives that work durable history—who changed what, when, and which version was released—and gives makers, developers and platform teams a shared place to collaborate.

In my experience, source control is the first habit that makes everything else in application lifecycle management (ALM) possible. It's necessary but not sufficient, though: a Git commit doesn't validate a package, resolve a production connection, enforce an approval or prove a deployment succeeded. This page gives you the overview and implementation tabs for source control across the three enterprise routes. The practical detail lives in two focused pages:

- [Structuring a Power Platform source repository](repository-structure.md) covers why source control isn't enough on its own, what belongs in Git and what doesn't, unpacked solution source versus packed artefacts, and repository structures from single-app repositories to monorepos.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) covers branch protection, approvals, secrets and repository hygiene, choosing Azure DevOps or GitHub, and a decision checklist for a new repository.
- [Branching strategies and environments](branching-strategies.md) covers how branches map to development environments, from one shared branch to isolated feature branches, and how changes merge with source control or manual hand-offs.

Configuration keys and commands stay in the linked references.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse implements a repository-centric flow on Azure DevOps or GitHub. Each application repository holds unpacked source, `alm-config.psd1`, optional data and assets, hooks, and generated callers; shared implementation lives in a shared repository referenced explicitly. EXPORT writes changes to a branch, BUILD creates a numbered package, and DEPLOY installs it with target settings.

    ALM4Dataverse treats the application repository as the durable definition of an application and the shared repository as a versioned dependency. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) keeps `solutions/` for EXPORT-managed source, `alm-config.psd1` for setup and delivery intent, `data/` for versioned configuration records, and generated workflows or pipelines as small callers into shared code.

    - **EXPORT owns solution folders.** EXPORT writes unpacked source and increments changed solution versions, so hand edits under `solutions/` don't survive the next export. Use source mappings for built components; see [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/).
    - **Generated callers stay generated.** Setup and APPLY-CONFIG create workflow or pipeline files from `alm-config.psd1`; edit configuration, commit and regenerate. See [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [updating](https://alm4dataverse.github.io/stable/usage/updating/).
    - **Shared automation is pinned explicitly.** `repository` and `ref` identify the shared source and its branch, tag or commit. GitHub can use the public shared repository directly or a fork; Azure DevOps setup imports a copy. Pin a release tag or commit when changes need review before adoption.
    - **Target values stay out of source.** Credentials, connection IDs, environment-variable values and process owners live in GitHub environments and secrets or Azure DevOps service connections, variable groups and environments; see [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/).
    - **Format is a deliberate choice.** The documented layout uses XML under `solutions/<unique-name>/`. If the organisation standardises on YAML, verify that the chosen pipeline, mappings and hooks support it before migrating.

    ALM4Dataverse doesn't replace branch policies, testing or backups. Configure reviewers and status checks in Azure DevOps branch policies or GitHub rulesets. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page lists boundaries, and [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) maps branches to environments.

=== "Custom Azure DevOps pipeline"

    Use Azure Repos (or a GitHub repo connected to Azure Pipelines) as the source of truth, with unpacked solutions, `alm-config.psd1` if used, data schemas, assets, hooks and pipeline YAML committed. Protect `main` with branch policies: reviewers, Build validation and linked work items where required. Give the export pipeline a dedicated identity that can push to the branch, and don't let it bypass the review path for normal changes.

    Keep generated caller YAML small and reviewable, and put reusable stage templates in a separate reviewed repository or folder. Pipelines should check out an explicit commit, never a moving branch, for build and deployment. Avoid storing zipped solutions or populated deployment settings as the source of truth; treat them as release artefacts.

=== "Custom GitHub Actions workflow"

    Use GitHub as the source of truth for unpacked solution source, configuration, data schemas, assets, hooks and workflows. Protect `main` and release tags with rulesets or branch protection, require pull requests and status checks, and use CODEOWNERS for `.github/workflows`, hooks and templates. Use `actions/checkout@<commit-sha>` with `persist-credentials: false` unless the job genuinely needs to push, and grant `contents: write` only to an export job.

    Keep generated caller workflows thin and call reusable workflows or composite actions pinned to a commit SHA. Check out a specific commit for build and deployment, never a moving branch. Store zips, rendered settings and secrets in the artefact store or environment secrets, not in Git; add source hygiene checks to pull-request validation.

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

## References and implementation resources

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
