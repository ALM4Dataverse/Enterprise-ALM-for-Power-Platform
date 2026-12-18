---
description: "How Power Platform teams use Git for solution source, configuration and shared automation with ALM4Dataverse and Azure DevOps or GitHub providers."
---

# Power Platform source control and repository structure

Power Platform applications are built in editable environments. A maker can change a form, add a column, edit a flow or delete a component without a pull request, a review or a version number. Source control gives that work durable history—who changed what, when, and which version was released—and gives makers, developers and platform teams a shared place to collaborate.

In my experience, source control is the first habit that makes everything else in application lifecycle management (ALM) possible. It's necessary but not sufficient, though: a Git commit doesn't validate a package, resolve a production connection, enforce an approval or prove a deployment succeeded. This page gives you the overview and implementation guidance for source control with ALM4Dataverse, the book's primary enterprise implementation route, and compares how custom Azure DevOps and GitHub Actions automation extends native provider controls to match it. It also explains why scaling to many repositories makes a shared, deliberately upgraded implementation preferable to copied pipelines. The practical detail lives in the focused pages below:

- [Structuring a Power Platform source repository](repository-structure.md) covers why source control isn't enough on its own, what belongs in Git and what doesn't, unpacked solution source versus packed artefacts, and repository structures from single-app repositories to monorepos.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) covers branch protection, approvals, secrets and repository hygiene, and a decision checklist for a new repository.
- [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) covers provider fit, free versus paid runner, approval, storage and self-hosted limits, and how they affect ALM4Dataverse.
- [Branching strategies and environments](branching-strategies.md) covers how branches map to development environments, from one shared branch to isolated feature branches, and how changes merge.
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) covers portfolio-wide repository ownership, shared implementation upgrades and control consistency as the number of applications and projects grows.

Configuration keys and commands stay in the linked references.

## Strengths, limitations, and fit boundaries

The table places ALM4Dataverse as the primary enterprise implementation route and frames the other options by their native capabilities and the extension work or trade-offs they bring.

| Option | Role | Where it fits | Boundary or extension burden |
| --- | --- | --- | --- |
| ALM4Dataverse | Primary implementation route | Teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks and provider approvals without managed targets | In-product only deployment, immediate cross-tenant support, or automation that never needs configuration or shared-code upgrades |
| Custom Azure DevOps pipeline | Alternative built on provider primitives | Native fit: teams already using Azure Repos with CI/CD skills, code-first components, custom validation, or unusual data and infrastructure needs | To match ALM4Dataverse you would build and maintain the repository layout and source hygiene, caller YAML and shared stage templates, branch-to-environment mapping, packaging and settings steps, deployment checks and approvals, separated identities and pinned tooling |
| Custom GitHub Actions workflow | Alternative built on provider primitives | Native fit: teams already using GitHub with CI/CD skills needing the same control through environments, reusable workflows and OIDC federation | To match ALM4Dataverse you would build and maintain thin caller workflows, reusable workflows or composite actions pinned to a commit, source hygiene checks, branch and environment restrictions, packaging and settings steps, secret handling, runners and retries |
| Built-in Dataverse Git integration | Comparison context | Maker-heavy fusion teams on Azure DevOps or GitHub that can meet managed-environment requirements | XML layouts, cross-tenant repositories, automated branch switching, or no managed environments; deployment still needs pipeline automation or CI |
| Scripts or third-party accelerators | Narrow extension or evaluated product | A narrow, well-understood gap or an evaluated product with a clear support and exit path | New projects considering the retired ALM Accelerator, or scripts without an owner, tests, pinning or credential isolation |

The trade-off is **control versus operating cost**. More control over source layout, packaging, validation and approvals means more pipeline code, identities and review work; ALM4Dataverse moves the shared mechanics into one implementation you upgrade deliberately rather than copying it into every repository. A multi-solution product with code components and configuration data usually belongs on ALM4Dataverse unless you have a specific gap that justifies maintaining a custom pipeline or workflow. Keeping source in standard Git and artefacts accessible hedges against lock-in.

## Scaling across many repositories and projects

Copying a pipeline or workflow into each application repository works for the first project but becomes a portfolio problem as the count grows. Every copied pipeline or bespoke project pipeline is a separate codebase with its own branch mapping, packaging steps, deployment settings handling, approvals and security configuration. Platform and plugin upgrades, task or action version bumps and security fixes then have to be applied and verified repository by repository, while controls and evidence drift between teams and scarce platform expertise is spent maintaining duplicates instead of improving the shared path.

ALM4Dataverse avoids that multiplication by keeping each application repository thin: `alm-config.psd1` records the application's delivery intent, `solutions/` holds exported solution source, `data/`, `assets/` and `hooks/` hold its versioned records and assets, and the generated workflows or pipelines are small callers that reference the shared implementation by `repository` and `ref`. The shared implementation lives in one place and is upgraded deliberately, with a clear ownership split: platform and shared maintainers own the shared templates, scripts, actions and their release and security updates, while application teams own their configuration, solutions, data, assets, hooks and provider controls. For repository topology, ownership and upgrade planning at portfolio scale, see [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline). The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) keeps `solutions/` for EXPORT-managed source, `alm-config.psd1` for setup and delivery intent, `data/` for versioned configuration records, and generated workflows or pipelines as small callers into shared code.

- **EXPORT owns solution folders.** EXPORT writes unpacked source and increments changed solution versions, so hand edits under `solutions/` don't survive the next export. Use source mappings for built components; see [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/).
- **Generated callers stay generated.** APPLY-CONFIG creates workflow or pipeline files from `alm-config.psd1`; edit configuration, commit and regenerate. See [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [updating](https://alm4dataverse.github.io/stable/usage/updating/).
- **Target values stay out of source.** See [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) for where credentials, connection IDs, environment-variable values and process owners live.
- **Format is a deliberate choice.** The documented layout uses XML under `solutions/<unique-name>/`. If the organisation standardises on YAML, verify that the chosen pipeline, mappings and hooks support it before migrating.

ALM4Dataverse doesn't replace branch policies, testing or backups; configure reviewers and status checks in Azure DevOps branch policies or GitHub rulesets. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/).

## Capability and extension comparison

ALM4Dataverse is the book's primary enterprise implementation route. The custom routes below are compared on the source-control and repository capabilities their providers supply natively for this topic and the specific work a team would have to build and maintain to match ALM4Dataverse.

### Custom Azure DevOps pipeline

Azure Repos or a connected GitHub repository provides Git history, pull requests, branch policies, Build validation, linked work items, repository permissions and tag controls. To match ALM4Dataverse, a custom pipeline would have to define and maintain its own repository layout conventions, source hygiene, caller YAML and reviewed shared stage templates, explicit commit checkout for build and deployment, path-scoped protection for pipeline and hook paths, and a dedicated export identity that can push without bypassing review. `alm-config.psd1` appears only if the team also uses ALM4Dataverse.

### Custom GitHub Actions workflow

GitHub provides rulesets, CODEOWNERS, required status checks, protected environments, tag rulesets, environment secrets and reusable workflows or composite actions. To match ALM4Dataverse, a custom workflow would have to define and maintain its repository layout conventions, thin caller workflows, reusable workflows or composite actions pinned to a commit SHA, explicit commit checkout for build and deployment, least-privilege token permissions, source hygiene and secret checks in pull-request validation, and separation of zipped solutions, rendered settings and secrets from Git. Because the caller is bespoke rather than generated from shared configuration, the team also owns keeping those pieces consistent as the portfolio grows.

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

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - provider fit, free versus paid limits and their impact on ALM4Dataverse.
- [Scaling ALM4Dataverse across repositories and projects](scaling-across-repositories.md) - why many copied pipelines create maintenance and control problems, and how thin application repositories with one shared implementation scale.
- [Structuring a Power Platform source repository](repository-structure.md) - what belongs in Git, solution source formats, and repository structures.
- [Branches, reviews, and repository hygiene](branches-and-reviews.md) - branch protection, approvals, secrets, provider choice, and a repository checklist.
- [Branching strategies and environments](branching-strategies.md) - branch-to-environment mapping, parallel work and merging changes.
- [Power Platform ALM principles and assessment](principles.md) - source of truth, review, ownership, and release control principles.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) - environment topology, solution segmentation, and branch models.
- [Power Platform ALM approaches](approaches.md) - fit, trade-offs, hybrid patterns, and exit paths for ALM4Dataverse and custom alternatives.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) - how source becomes an immutable package.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) - the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) - supported branch and environment patterns in ALM4Dataverse.
- [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) and [importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) - how ALM4Dataverse synchronises development environments and source.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/) - pinning shared source, regenerating callers, and upgrading safely.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) - provider-specific credential and target configuration references.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - quick answers on providers, branch policies, repositories, and licensing.
