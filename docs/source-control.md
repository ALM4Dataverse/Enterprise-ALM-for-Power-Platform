---
description: "How Power Platform teams version Dataverse solutions, configuration, and shared automation in Git, and how source-control approaches compare."
---

# Power Platform source control and repository structure

Power Platform applications are built in editable environments. A maker can change a form, add a column, edit a flow, or delete a component without a pull request, review, or version number. Source control gives that work durable history—who changed what, when, and which version was released—and gives makers, developers, and platform teams a shared place to collaborate.

Source control is necessary but not sufficient for application lifecycle management (ALM). A Git commit does not validate a package, resolve a production connection, enforce an approval, or prove a deployment succeeded. This page explains what a Power Platform repository should contain, how repository structures differ, how common approaches handle source control, and where each fits. Configuration keys and commands stay in the linked references.

## Why source control is not enough

A common misconception is that connecting an environment to Git turns delivery into a controlled release process. Git records intent and history, but delivery still needs a build that turns source into an immutable package, identities and settings for each target, validation and approval gates, and evidence of what reached which environment.

```mermaid
sequenceDiagram
    autonumber
    participant Maker as Maker or developer
    participant Dev as Development environment
    participant Repo as Git repository
    participant CI as CI pipeline
    participant Target as Target environment

    Maker->>Dev: Edit unmanaged solution
    Dev->>Repo: Export and unpack changes
    Repo->>Repo: Review pull request and run checks
    Repo->>CI: Merge to protected branch
    CI->>CI: Build numbered artifact
    CI->>Target: Deploy same artifact with target settings
    Target-->>Maker: Status and deployment evidence
```

*Figure 1. Source control captures and reviews change, while separate pipeline and environment stages turn that change into a deployable, auditable release.*

Figure 1 shows what Git does not supply. Export or unpack must be repeatable, review needs configured branch protection, the build must be reproducible and retained, and deployment must use the exact built artifact rather than re-exporting the environment.

Three failure modes show why a commit alone is not a release:

- **Unreviewed changes.** A maker edits a shared environment after the release build; Git keeps the earlier commit while the environment moves on.
- **Mutable or unattached packages.** A team replaces a zip under the same name and version, or commits to a branch no pipeline watches.
- **Environment values in Git.** Connection IDs, URLs, or test credentials are committed temporarily, then persist in history or reach the wrong environment.

Source control anchors a core [ALM principles](principles.md) principle: a reviewable, versioned truth for application intent. The rest of this page keeps that truth clean and connects it to build and deployment.

## What belongs in Git, and what does not

A Power Platform repository contains unpacked solution definitions, configuration, deployment metadata, data definitions, hooks, and documentation. It should not contain secrets, build output, or environment state; the boundary is about reproducibility, review, and security.

| Item | Store in Git? | Where it belongs and why |
| --- | --- | --- |
| Unpacked solution source, publisher, and metadata | Yes | Primary source for managed packages; review customizations, publisher, versions, and dependencies. |
| Source code for plug-ins, PCF controls, web resources, code apps | Yes | Commit source and dependency locks; keep compiled output out. |
| `alm-config.psd1` or equivalent pipeline configuration | Yes | Non-secret intent: solutions, branches, assets, hooks, build behavior. See [ALM configuration](https://alm4dataverse.github.io/stable/config/alm-config/). |
| Configuration data definitions and filtered exports | Yes, deliberately | Small app-owned rows with natural keys and reviewable diffs; never customer data or broad dumps. |
| Hooks, templates, Bicep/Terraform modules, portal and SharePoint assets | Yes | Executable release content. Exclude Terraform state, plans, and site-specific values. |
| Shared automation, docs, CODEOWNERS, policy files | Yes | Reusable templates/actions and ownership rules; reference shared code by a reviewed version. |
| Tool versions and dependency locks | Yes | Pin Power Platform CLI (PAC CLI), modules, runtime, and packages for repeatable builds. |
| Secrets, certificates, tokens, passwords | No | Store in the CI provider's secret store or a managed vault, scoped to environments. |
| Connection IDs, target URLs, environment-specific values | Usually no | Definitions belong in source; target values are supplied at deployment. Review formats that serialize values before committing. |
| Build artifacts, `bin/`, `obj/`, `node_modules/`, logs, reports | No | Keep packages in the artifact store or release system; add `.gitignore` for generated output. |
| Terraform state, backups, deployment history, customer data | No | Use approved remote backends and platform backups. Git tags record identity, not recoverable data. |

Test each file: would a reviewer need the diff to approve the release, and is it safe for every target? If not, keep it in protected CI configuration or an environment. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository) applies this rule in ALM4Dataverse.

## Unpacked solution source versus packed artifacts

A Dataverse solution is distributed as a compressed `.zip` file. It is what Dataverse imports, but it is poor for review because structure is buried in XML or archive entries. **Unpacking** decomposes the package into Git-tracked files; **packing** rebuilds it. Managed and unmanaged packaging determines whether the result is editable in a target.

| Layout | Typical files | Strengths and limits |
| --- | --- | --- |
| Classic XML layout | `Other/Solution.xml`, `Other/Customizations.xml`, component folders | Long established and common in existing repositories, including ALM4Dataverse's documented `solutions/<unique-name>/` layout. Diffs are verbose; canvas apps and modern flows are not represented as in YAML. |
| YAML solution source format | `solutions/<UniqueName>/solution.yml` plus manifests, `publishers/<Publisher>/publisher.yml`, shared component folders | Used by native Dataverse Git integration and current CLI packing. Cleaner diffs, multiple solutions per root, canvas app `.msapp` files, and modern flows. Microsoft currently recommends it for new projects. |

Native Git integration always writes YAML and stores canvas app `.pa.yaml` source under the app's `Src` folder. See the [YAML format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format), the [SolutionPackager documentation](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), and the [format comparison](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files). ALM4Dataverse's documented layout uses `Other/Solution.xml`; confirm format compatibility before pairing it with a YAML repository.

Practical rules follow from the pack and unpack boundary:

- **Treat `solutions/` as generated output.** In ALM4Dataverse, EXPORT recreates `solutions/` from development, so hand edits are lost on the next export. Review pull-request diffs, but customize in Dataverse or through build mappings.
- **Do not commit both managed and unmanaged packages.** Build managed packages from one source; committing both invites drift and obscures what deployed.
- **Increment solution versions deliberately.** Changed content needs a new version. EXPORT increments versions and BUILD guards content collisions; see [version increments](https://alm4dataverse.github.io/stable/usage/exporting-changes/#version-increments) and [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).
- **Handle binaries and canvas apps consciously.** Build assemblies and bundles from source where possible. Azure DevOps has an effective single-file Git limit around 17 MB, so large canvas apps or assemblies can fail; split components. With Git integration, publish canvas apps before committing and avoid hand-editing `.pa.yaml` when code components exist.

## Repository structures: application repositories, shared automation, and monorepos

Repository structure determines who reviews a change, how independently an application releases, and how much automation is duplicated. Three patterns cover most Power Platform organizations.

**One repository per application.** Each app has its own repository for solution source, configuration, data, hooks, and a few pipeline files; reusable logic lives in templates, actions, or a shared repository. Reviews and permissions stay scoped and each app pins its automation version, but setup multiplies and cross-app changes need coordination.

**A monorepo containing several applications.** One repository holds multiple apps or solutions, often with path-filtered pipelines and shared policies. Discovery and atomic related changes improve, but branch state, pipelines, and access control are coupled; a hotfix inherits every other app's branch state. Use path filters, path-scoped checks, and clear ownership. A monorepo suits one team owning related solutions, not independent teams.

**A shared automation repository alongside app repositories.** The application repository holds app intent; the shared repository holds reusable templates, scripts, actions, and pinned tooling, as in GitHub reusable workflows, Azure DevOps templates, and ALM4Dataverse. Applications pin a branch, tag, or commit, and shared changes need compatibility testing. Forks and imported copies are separate long-lived repositories; decide how to track upstream, review local changes, and archive retired repositories.

The topology below shows the separation these structures should preserve.

![Repository topology showing versioned application and shared automation repositories connected to a CI provider, protected values, an artifact store, and Dataverse environments](assets/diagrams/repository-topology.svg)

*Figure 2. Repository topology separates application intent and shared automation from CI provider secrets, build artifacts, and runtime environment bindings.*

Only versioned source belongs in Git. The CI provider holds protected values and environment rules; the artifact store holds immutable builds and retention; Dataverse holds app users, settings, and connections bound at run time. Exports return to Git only through a deliberate commit (Figure 3).

```mermaid
flowchart LR
    subgraph Repo["Git repository"]
        R1["Solution source"]
        R2["Config and data"]
        R3["Pipelines and hooks"]
        R4["Pinned shared reference"]
    end
    subgraph CI["CI/CD pipeline"]
        P1["Build and package"]
        P2["Checks and approvals"]
        P3["Secrets and target settings"]
    end
    subgraph Store["Artifact store"]
        A1["Immutable artifact"]
        A2["Logs and release tags"]
    end
    Repo -->|"commit"| CI
    CI -->|"publish"| Store
    Store -->|"deploy"| Env["Dataverse environment"]
    P3 -.->|"applied at deploy"| Env
    Env -.->|"export"| Repo

    classDef repo fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef pipe fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef art fill:#f4f7f6,stroke:#78918a,color:#102a23
    classDef env fill:#f4f7f6,stroke:#78918a,color:#102a23
    class R1,R2,R3,R4 repo
    class P1,P2,P3 pipe
    class A1,A2 art
    class Env env
```

*Figure 3. Ownership of source, pipeline behavior, artifacts, and runtime settings should be explicit; each layer has a different change cadence and access boundary.*

## How common approaches handle source control

Each approach handles source differently; [approaches.md](approaches.md) covers fit and operating costs.

| Approach | What it versions | Review and branching | Strength and main limitation |
| --- | --- | --- | --- |
| Manual export and import | Files a person saves, commits, or shares | Team discipline and provider settings only | No new tooling; easy to miss changes or bypass review |
| Built-in Dataverse Git integration | Unmanaged solution changes in YAML, including canvas apps | In-product commit and pull; PRs and merges in provider | Maker-friendly and readable; one branch per binding, limited providers, managed-environment prerequisites |
| Power Platform Pipelines | Host-stored deployment artifacts and history, not Git | Sequential stages; optional Git or CI for review | Maker deployment, validation, and retention; solution-only with managed targets |
| Custom Azure DevOps or GitHub pipelines | Layout the team designs with PAC CLI, Build Tools, or Actions | Native pull requests, branch policies, reviews, checks | Maximum control; team owns packaging, identities, error handling, and security |
| ALM4Dataverse | Unpacked solutions, config, data, assets, hooks, generated callers | Provider PRs and policies; EXPORT writes source to branches | Config-driven builds, ordering, settings, and hooks on either provider; shared dependency and XML layout |
| Scripts or third-party accelerators | Whatever scripts or products package or sync | Varies by implementation | Can close a narrow gap or provide a product; support and exit paths vary |

**Manual export and import** appears in small apps: a maker exports, sends or stores the zip, and an administrator imports it. It can suffice for prototypes or one-off moves, but source control becomes optional documentation and shared environments are hard to coordinate.

**Built-in Dataverse Git integration** brings source capture into the maker experience: makers open a solution's **Source control** page to review changes, resolve conflicts, commit, and pull updates from Azure DevOps or GitHub. Environment binding maps all unmanaged solutions to one repository folder and branch; solution binding separates folders or branches, but one object cannot belong to two bound solutions. It tracks unmanaged development source, so managed deployment still needs Power Platform Pipelines or CI. Current [FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) list managed environments as a prerequisite, support only Azure DevOps and GitHub, disallow cross-tenant use, bind one branch at a time, and require committing all pending solution changes.

**Power Platform Pipelines** orchestrates deployments rather than source control: it exports a solution on request, stores the artifact in a pipelines host, and promotes it through sequential stages. It offers host-side backups and deployment history and can pair with Git integration or CI, but provides no branch collaboration or repository source files.

**Custom Azure DevOps or GitHub pipelines** center delivery on Git: teams choose an unpacked layout, capture source with PAC CLI or provider tasks/actions, review through Git, and build packages in CI. [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) provide building blocks; the team owns orchestration, settings, validation, and security.

**ALM4Dataverse** implements a repository-centric flow on Azure DevOps or GitHub. Each application repository holds unpacked source, `alm-config.psd1`, optional data and assets, hooks, and generated callers; shared implementation lives in a shared repository referenced explicitly. EXPORT writes changes to a branch, BUILD creates a numbered package, and DEPLOY installs it with target settings. The next section covers this model and [approaches.md](approaches.md) compares scripts and third-party accelerators.

## How ALM4Dataverse approaches this

ALM4Dataverse treats the application repository as the durable definition of an application and the shared repository as a versioned dependency. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) keeps `solutions/` for EXPORT-managed source, `alm-config.psd1` for setup and delivery intent, `data/` for versioned configuration records, and generated workflows or pipelines as small callers into shared code.

- **EXPORT owns solution folders.** EXPORT writes unpacked source and increments changed solution versions, so hand edits under `solutions/` do not survive the next export. Use source mappings for built components; see [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/).
- **Generated callers stay generated.** Setup and APPLY-CONFIG create workflow or pipeline files from `alm-config.psd1`; edit configuration, commit, and regenerate. See [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [updating](https://alm4dataverse.github.io/stable/usage/updating/).
- **Shared automation is pinned explicitly.** `repository` and `ref` identify the shared source and its branch, tag, or commit. GitHub can use the public shared repository directly or a fork; Azure DevOps setup imports a copy. Pin a release tag or commit when changes need review before adoption.
- **Target values stay out of source.** Credentials, connection IDs, environment-variable values, and process owners live in GitHub environments/secrets or Azure DevOps service connections, variable groups, and environments; see [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/).
- **Format is a deliberate choice.** The documented layout uses XML under `solutions/<unique-name>/`. If the organization standardizes on YAML, verify that the chosen pipeline, mappings, and hooks support it before migrating.

ALM4Dataverse does not replace branch policies, testing, or backups. Configure reviewers and status checks in Azure DevOps branch policies or GitHub rulesets. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page lists boundaries, and [branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) maps branches to environments.

## Strengths, limitations, and fit boundaries

| Approach | Strong fit | Poor fit or boundary |
| --- | --- | --- |
| Manual export and import | A prototype, one-off tenant move, or temporary recovery without automation | Frequent releases, several makers, change control, or proving which package deployed |
| Built-in Dataverse Git integration | Maker-heavy fusion teams on Azure DevOps or GitHub that can meet managed-environment requirements | XML layouts, cross-tenant repositories, automated branch switching, or no managed environments; deployment needs Pipelines or CI |
| Power Platform Pipelines | In-product deployment of single solutions into managed environments where host-side retention matters | Data, assets, hooks, or multiple solutions in one release; non-managed targets; cross-tenant delivery; deep branch review |
| Custom Azure DevOps or GitHub pipelines | Teams with CI/CD skills, code-first components, custom validation, or unusual data and infrastructure needs | No platform-engineering capacity or a mandate to minimize pipeline maintenance |
| ALM4Dataverse | Teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks, and provider approvals without managed targets | Maker-only in-product deployment, immediate cross-tenant support, or automation that never needs configuration or shared-code upgrades |
| Scripts or third-party accelerators | A narrow, well-understood gap or an evaluated product with a clear support and exit path | New projects considering the retired ALM Accelerator, or scripts without an owner, tests, pinning, or credential isolation |

The trade-off is **control versus operating cost**. More control over source layout, packaging, validation, and approvals means more pipeline code, identities, and review work. A small team with one solution and simple managed targets may get adequate value from in-product capabilities; a multi-solution product with code components and configuration data usually needs a repository-centered process. Keeping source in standard Git and artifacts accessible hedges against lock-in.

## Branches, reviews, and protecting the release path

Release branches need configured controls. Decide which branches may trigger deployment and who may merge into them. A common model uses feature branches for isolated work and a protected integration or production branch whose commits are reviewed and built. Teams in shared environments often export to `develop` and merge to `main` through a pull request; teams with isolated environments can export feature branches and merge through PRs. The [branching strategies guide](https://alm4dataverse.github.io/stable/usage/branching-strategies/) describes the supported models.

| Control | GitHub | Azure DevOps |
| --- | --- | --- |
| Protect release branches | Rulesets or protected branches with required reviews and status checks | Branch policies for reviewers, linked work items, comment resolution, build validation |
| Require specialist review | CODEOWNERS with "Require review from Code Owners" | Automatic reviewers with path filters or required reviewer groups |
| Gate merges on validation | Required status checks; merge queue | Build validation and external status checks |
| Protect deployment credentials | Environment rules, reviewers where supported, branch/tag policies | Environment approvals and checks, exclusive locks, variable-group permissions |
| Restrict privileged automation | Rulesets, CODEOWNERS on workflows, explicit workflow permissions | Branch policies and path-scoped reviewers for pipelines and templates |
| Restrict tags and releases | Tag rulesets or protection where supported | Repository tag and pipeline permissions |

Workflow files and templates are privileged code because they execute hooks and use deployment identities. Require review for `.github/workflows`, shared actions, `pipelines/`, hooks, and `alm-config.psd1` as strictly as for app code. Confirm who can approve deployments: approvals and required reviewers are plan-dependent. On private GitHub repositories, plans below Enterprise Cloud may provide environments without required-reviewer approvals; ALM4Dataverse's manual gate-tag mode records order, not independent approval. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations).

## Secrets and repository hygiene

Treat secrets hygiene as a design property: credentials should never enter Git history, artifacts, or review comments. GitHub and Azure DevOps provide secret stores, variable groups, and workload identity options. The [GitHub secrets reference](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps variable-group reference](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), and [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) document ALM4Dataverse configuration and the difference between application identities and process-owner accounts.

- **Prefer workload identity federation or OIDC.** Federated credentials remove stored client secrets; where a secret is required, scope and rotate it on a schedule.
- **Separate identities by environment.** Use distinct application identities and users for production and non-production; do not reuse maker credentials in automation.
- **Treat fork pull requests as untrusted.** Do not expose secrets or deployment identities to workflows an untrusted PR can modify. Review environment reachability and service-connection authorization.
- **Use provider safeguards.** Enable secret scanning and push protection, restrict who can change workflows, pipelines, and tags, and pin third-party actions or tasks to reviewed versions.
- **Inspect exported content and plan for leaks.** Exported data, logs, hook output, and Terraform plans can contain sensitive values. If a secret is committed, revoke or rotate it, remove it from use, and assess whether history rewriting is needed.

The [security and governance page](security-governance.md) covers pipeline supply-chain security and access governance, and [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/) covers deployment-time role and team changes.

## Choosing Azure DevOps or GitHub

Both providers offer mature Git workflows, pull requests, branch protections, CI runners, environments with plan differences, and ALM4Dataverse support. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#should-i-use-azure-devops-or-github) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) compare details.

- Choose **Azure DevOps** when the organization already uses Azure Boards or Azure Repos, needs inexpensive environment approval checks on private repositories, or prefers one vendor for boards, repos, and pipelines. ALM4Dataverse setup expects the organization and Dataverse environments to share an Entra tenant, and free private hosted jobs have a 60-minute limit.
- Choose **GitHub** when the organization already uses GitHub, wants its marketplace and reusable workflows, or uses public repositories where standard hosted runners are free. Private repositories need a plan with environments; independent required-reviewer approvals generally need GitHub Enterprise Cloud, and minutes and storage differ by plan.
- Do not migrate source control just to adopt a framework. Both providers are supported by ALM4Dataverse and custom pipeline tools; migration carries cost in history, policies, integrations, and identities. Current prices are at [Azure DevOps pricing](https://azure.microsoft.com/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing).

## A repository decision checklist

Before creating or restructuring a repository, answer these questions with its owners:

1. **What is the unit of release?** One solution, several dependent solutions, or an app with data and infrastructure assets? Match repository boundaries to independent release and ownership.
2. **Who edits what, and where?** Do makers work in shared or isolated environments? Will source be committed by Git integration, pipeline EXPORT, or developer pull requests? These choices drive branch design.
3. **Which unpacked format will be used?** XML or YAML, and does every tool support it? Record the decision so solutions do not mix layouts accidentally.
4. **What must never be committed?** Secrets, environment values, build output, Terraform state, customer data, and generated reports; add ignore rules and review habits.
5. **Who reviews privileged changes?** Name owners for solution source, pipeline configuration, workflow or pipeline files, hooks, and shared automation.
6. **Which platform controls exist on the current plan?** Check branch protection, required reviewers, environments, runner minutes, storage retention, and private repository limits.
7. **How will the repository survive a tooling change?** Keep standard Git history, documented identities, and exportable packages so the team can change providers or approaches without losing source.

The [environment and solutions page](environments-and-solutions.md) covers topology and solution segmentation, the [build and artifacts page](build-and-artifacts.md) explains packaging and lineage, and the [custom pipeline reference](custom-pipeline-reference.md) maps each source-control stage to official commands and APIs.

## References and custom-pipeline building blocks

**Microsoft Learn: ALM and solution source**

- [Application lifecycle management basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, and automation concepts.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies, update and upgrade behavior.
- [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) — team development workflow and XML versus YAML format comparison.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) — folder structure and manifest files for Git integration and current packing tools.
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) — command-line arguments, mapping files, and the relationship to PAC CLI.

**Dataverse Git integration**

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — concepts, unmanaged source, and code-first considerations.
- [Connect Git integration to a Git provider](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) — environment versus solution binding and connecting multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) — commit, pull, update, and conflict resolution behavior.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — prerequisites, managed environments, provider support, single-branch behavior, and file size limits.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) — `.pa.yaml` source and known limitations.
- [Connect and disconnect Dataverse from Git by using code](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/git-api) — API entry points for bind, commit, and pull operations.

**Power Platform CLI and provider building blocks**

- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — install, authenticate, and use `pac` across providers and scripts.
- [`pac solution` command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — export, unpack, pack, import, create-settings, and Solution Checker commands.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — extension capabilities, service connection authentication, and task categories.
- [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — individual task inputs for export, pack, import, and checker steps.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — available actions and authentication options.
- [GitHub Actions marketplace: Power Platform actions](https://github.com/marketplace/actions/powerplatform-actions) — action listings and source links.
- [Power Platform Pipelines overview](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — how host-stored solution deployment differs from Git-based delivery.

**GitHub controls and security**

- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) and [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — branch protection, required reviews, and status checks.
- [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) — CODEOWNERS syntax and review routing.
- [Secrets](https://docs.github.com/en/actions/concepts/security/secrets), [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect), and [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) — secret storage, federated credentials, and workflow hardening.
- [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — environment protection rules, required reviewers, and deployment policies.
- [Reusing workflow configurations](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations) — reusable workflows and composite actions for shared automation.
- [Actions limits](https://docs.github.com/en/actions/reference/limits) and [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — runtime, storage, and billing constraints.
- [Secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) and [Push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection) — preventative controls for committed credentials.

**Azure DevOps controls and security**

- [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — reviewers, build validation, status checks, and merge policies.
- [Variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints?view=azure-devops), and [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops) — protected pipeline configuration.
- [Approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — environment approvals, branch control, and exclusive locks.
- [Pipeline security overview](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Secrets in pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) — threat model and secret handling.
- [Templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops) — reusable stages, jobs, and steps for shared automation.
- [Concurrent jobs and licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) — hosted and self-hosted parallel job limits.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) and [GitHub pricing](https://github.com/pricing) — current plan and usage prices.

## Related reading

- [Power Platform ALM approaches compared](approaches.md) — fit, trade-offs, hybrid patterns, and exit paths across manual, built-in, custom, and framework approaches.
- [Power Platform ALM principles and best practices](principles.md) — source of truth, review, ownership, and release control principles.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology, solution segmentation, and branch models.
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md) — how source becomes an immutable package.
- [Application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/) — the concrete ALM4Dataverse repository files and ownership rules.
- [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) — supported branch and environment patterns in ALM4Dataverse.
- [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) and [importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) — how ALM4Dataverse synchronizes development environments and source.
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/) — pinning shared source, regenerating callers, and upgrading safely.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) — provider-specific credential and target configuration references.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — quick answers on providers, branch policies, repositories, and licensing.
