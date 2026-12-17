---
description: "Plan a custom Power Platform pipeline: what it must own, a minimum-viable blueprint, fit boundaries, and where to find stage references and checklists."
---

# Power Platform ALM reference map for custom pipelines

A custom Power Platform pipeline isn't a single product. It's a chain of decisions and platform calls your team assembles: exporting solutions from a development environment, reviewing source changes, packing an artefact, validating it, resolving environment-specific settings, importing it under an approval gate, and proving what happened afterwards. The platform supplies capable primitives for each step, but it deliberately leaves the end-to-end workflow, evidence and failure handling to you.

This page is the hub for that work. It explains what your scripts and pipeline definitions must own, sketches a minimum-viable loop to start with, and sets out where custom pipelines fit alongside the alternatives. Examples stay provider-neutral and apply to Azure Pipelines, GitHub Actions, or any orchestrator that can run command-line tools and call HTTP APIs.

The rest of the reference map lives alongside this page:

- [Power Platform custom pipeline lifecycle stages reference](lifecycle-stages-reference.md) maps each lifecycle stage to its official Microsoft, Azure DevOps, GitHub and identity references, and lists the pitfalls that span stages.
- [Power Platform custom pipeline security and reliability checklist](custom-pipeline-checklist.md) collects the pinning, secrets, permissions, idempotency and recovery checks that separate a demonstration from a production-ready pipeline.
- [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md) is the full annotated reference list, grouped by concern.

## What a custom pipeline must own

Microsoft provides the building blocks: the Power Platform CLI (PAC CLI) for solution and environment operations, Dataverse Web API messages, the checker service, admin APIs and PowerShell, and first-party Azure DevOps tasks and GitHub actions. What it doesn't provide is a complete operating model: which solutions belong together, how a build is identified, who approves production, which secrets reach which job, or how you recover after a destructive migration.

So a custom pipeline has to own four things at every stage:

- **A defined input and output.** A source commit becomes a versioned package; that package becomes a recorded deployment in one environment.
- **A control point.** Branch policies, validation gates, protected environments, least-privilege identities, and environment locks are controls you configure, not automatic pipeline features.
- **Evidence.** Record the build identity, source commit, target environment, settings version, approver, and verification result.
- **A failure path.** Exports conflict, imports time out, and data scripts run twice. Design each stage to repeat safely and be investigated later.

The map below is a decision aid, not a required product sequence: a small team may combine stages into one workflow, while a larger organisation may split build and release across repositories or projects. Stage-by-stage detail is in the [lifecycle stages reference](lifecycle-stages-reference.md).

![Reference map of a custom Power Platform pipeline showing lifecycle stages from shaping and reviewing source through build, check, settings, approval, deployment, data and assets, and recovery, with typical official building blocks at each stage](assets/diagrams/custom-pipeline-map.svg)

*Figure 1. The custom pipeline reference map: each lifecycle stage pairs official platform building blocks with evidence and controls your pipeline must add.*

The flow below expands the map: capture and review around source control, build once into an immutable package, promote with environment-specific identity, settings, approvals, and imports, then verify and recover. Most boxes are orchestration you own, not a single platform action.

![Custom pipeline stages grouped into capture and review, build once, and promote and operate, from source export through immutable artefact storage and post-deployment verification](assets/diagrams/custom-pipeline-stages.svg)

*Figure 2. End-to-end flow of a custom pipeline: capture, build once, then promote with gated, environment-specific deployment and idempotent post-steps.*

## A minimum-viable custom pipeline blueprint

Designing all ten stages at once is risky. Start with the smallest loop that captures maker changes in source control, produces one immutable package per build, and deploys that package through a gated, environment-specific release with enough evidence to recover. The flow below helps you choose between building that loop, using built-in pipelines, or adopting a framework.

> [!TIP]
> **Start with one loop.** One protected branch, one reviewed export, one immutable artefact,
> one validation gate and one environment deployment expose the real ownership and
> failure-handling work before you scale stages.

![Decision path for starting with built-in Power Platform Pipelines or a minimum viable custom pipeline, then extending or hardening the pipeline before production](assets/diagrams/custom-pipeline-mvp.svg)

*Figure 3. Decision flow for a minimum-viable custom pipeline: confirm the built-in option does not fit, start with one loop, then extend only as far as your team can secure and operate.*

The blueprint assumes one application repository, a protected main branch, a development environment, and at least one downstream environment. Each provider implements the same stages differently.

| Blueprint stage | Provider-neutral action | Azure DevOps building blocks | GitHub Actions building blocks |
| --- | --- | --- | --- |
| **Trigger and review** | Require review before main; validate pull requests | Branch policies, pull-request triggers, pipeline templates, conditions | Rulesets or protected branches, `pull_request` events, reusable workflows |
| **Identity** | One federated identity per target; no stored client secret where possible | Pipeline-scoped service connections with workload identity federation, variable groups, environment stages | GitHub environments with OpenID Connect, `id-token: write`, and a separate Entra federated credential per environment |
| **Export** | Export configured solutions from development, unpack, and commit or open a pull request | Export Solution and Unpack Solution tasks, script step to commit | `export-solution` and `unpack-solution` actions, script step to commit |
| **Build** | Pack from the exact commit, compute a build identity, write a manifest, store the artefact | Pack Solution task, Publish Pipeline Artifacts, tags, artefact as pipeline resource | `pack-solution` action, `actions/upload-artifact` or release assets, tags, artefact retention settings |
| **Validate** | Run static and dependency checks; block merge on agreed failures | Power Platform Checker task, WhoAmI task, script or test tasks | `check-solution` action, `whoAmI` action, test steps in a reusable workflow |
| **Release** | Select one artefact, approve, resolve identity and settings, import asynchronously, upgrade, publish | Deployment job with environment approvals, Import Solution, Apply Solution Upgrade, Publish Customizations tasks | Environment with required reviewers, `import-solution` action with deployment settings and asynchronous wait, `upgrade-solution` action |
| **Record and recover** | Record build, target, settings version and approver; alert on failure; back up before production | Run and stage logs, Backup Environment task, work item or release notes | Run summary and artefacts, deployments API, `backup-environment` action, issue or release notes |

A workable minimum contract looks like this:

- **One package per commit.** Build records the source commit, build identifier, tool versions, and checksums. Releases select that artefact; they never re-pack source per environment.
- **One approval per environment transition.** The protected environment gates secrets, and approval references the artefact under review.
- **Settings are data, not code forks.** Each environment's deployment settings file is generated from a committed template; connections and users are created and validated beforehand.
- **Imports fail closed.** Start the import, capture the job identifier, poll to a bounded timeout, and lock the environment against concurrent imports. A timeout is an unknown state, not a success.
- **Verify after import.** Publish customisations, confirm solution presence and version, run a small smoke check, and record the result next to the deployment.
- **Know the recovery move.** Back up before destructive production changes, retain artefacts longer than the approval and recovery window, and rehearse restoring a copy. Decide in advance when to fix forward.

Defer multi-solution orchestration, data migrations, hooks, Power Pages or code apps, custom approval tooling, and environment provisioning until this loop runs reliably. Once it does, the [lifecycle stages reference](lifecycle-stages-reference.md) helps you choose building blocks for each stage, and the [checklist](custom-pipeline-checklist.md) covers the security and retry details.

## Fit boundaries for custom pipelines

A custom pipeline fits when the organisation needs control the built-in options don't provide: multiple solutions with dependency ordering, configuration data and non-solution assets, provider-native code review and approvals, cross-project or cross-tenant promotion, or integration with existing engineering standards. It also suits teams with Azure DevOps or GitHub expertise that can treat pipeline code as a product with owners, tests, and an upgrade path.

It's a poor fit when the team wants deployment capability without owning that product. Every stage becomes your code, security review, and maintenance. The table below compares the alternatives.

| Approach | Strengths | Limits and costs | Reasonable fit |
| --- | --- | --- | --- |
| **Built-in Power Platform Pipelines and Git integration** | Low setup effort, maker-facing experience, platform approvals and deployment history, Microsoft-managed runtime | Solution-centric scope; environment and licensing prerequisites; less freedom for custom assets, arbitrary gates, or provider-native workflows | Teams that want governed deployments without owning pipeline infrastructure, especially when solutions are the main deliverable |
| **Custom Azure DevOps or GitHub pipeline** | Maximum control over stages, artefacts, validation, data, hooks, approvals, and integration with existing engineering practice | You own scripts, identities, security, upgrades, observability, and recovery; requires ongoing engineering capacity | Organisations with provider expertise and requirements that built-in pipelines do not cover |
| **Maintained framework or accelerator (for example ALM4Dataverse)** | Packaged stages, conventions, data and asset handling, generated provider pipelines, documented responsibilities | You adopt its conventions and shared automation lifecycle; you still own environments, identities, approvals, credentials, and recovery; setup and updates add a dependency | Teams that want custom-pipeline breadth with less bespoke code to maintain |
| **Manual export and import** | No pipeline investment; useful for learning, prototypes, or isolated emergency changes | Poor repeatability, weak evidence, high risk of missed settings or data, and no enforceable gate | Early exploration or genuinely exceptional changes only |

ALM Accelerator for Power Platform is another historical accelerator; Microsoft has deprecated it in favour of Power Platform Pipelines, source-control integration, and extended pipelines, so treat it as a migration source rather than a new design choice. The [approaches comparison](approaches.md) and [frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) cover these trade-offs in more depth.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is one implementation of the reference map, distributed as shared automation templates and scripts with generated application pipelines or workflows. It wraps PAC CLI, Dataverse and Power Platform admin operations, and provider features in conventions so each application does not rebuild every stage from scratch. Configuration lives in `alm-config.psd1`, and guided setup generates provider files and the shared repository structure.

| Reference-map stage | ALM4Dataverse mechanism | Where to read more |
| --- | --- | --- |
| **Source and export** | `EXPORT` runs pre-export hooks, exports configured solutions to unpacked source, compares changes, reserves and updates solution versions, exports configured data, runs post-export hooks, then commits and pushes | [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/), [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) |
| **Branch and pull request** | Branch-to-development-environment conventions, configurable branch strategies, and optional pull-request validation using `BUILD` | [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/), [Configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) |
| **Build and pack** | `BUILD` creates a numbered package with managed and unmanaged solutions, assets, data, packaged deployment scripts, dependency locks, and `build-version.json`; GitHub also publishes release assets | [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Git tags](https://alm4dataverse.github.io/stable/config/git-tags/) |
| **Validate and check** | Optional PAC Solution Checker and Dataverse deployment validation during `BUILD`; `COMPARE` provides a read-only environment analysis report | [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Solution checker setup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/), [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) |
| **Settings and identity** | Per-environment variable groups or GitHub environments, service connections or OIDC, deployment settings, service-account process ownership, and plug-in managed identities | [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub variables](https://alm4dataverse.github.io/stable/setup/github-variables/), [Azure DevOps variable group](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [Managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/) |
| **Deploy and import** | `DEPLOY` selects a successful build and applies it without rebuilding, using target settings, hooks, ownership activation, and deployment history; `IMPORT` synchronizes a development environment with unmanaged solutions | [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) |
| **Data and assets** | Declarative `data` entries, lifecycle hooks, Bicep and Terraform infrastructure modules, classic Power Pages, SharePoint PnP templates, and Code Apps packaging | [Configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/), [Infrastructure modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/), [Classic Power Pages](https://alm4dataverse.github.io/stable/setup/classic-power-pages/), [SharePoint PnP](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/) |
| **Approvals and recovery** | Provider environment approvals and gates, deployment tags and history, retry and redeploy guidance, and `COMPARE` environment analysis (a preview feature whose results can be incomplete) | [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Pipeline reference](https://alm4dataverse.github.io/stable/config/pipelines/) |
| **Governance and operations** | Shared repository treated as a versioned dependency with pinned refs and optional upstream release tracking; explicit split of platform and customer responsibilities | [Updating and customizing](https://alm4dataverse.github.io/stable/usage/updating/), [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) |

Its fit boundaries matter as much as its features. ALM4Dataverse does not create environments, prove an application works, or guarantee rollback; those remain yours. It expects environment conventions and provider configuration, and its shared automation is a dependency to update and review. If built-in pipeline capabilities suffice, Power Platform Pipelines may be a smaller commitment; if you need control over every stage, the custom blueprint is the more direct route.

</aside>

## References and custom-pipeline building blocks

The full annotated reference map lives in [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md). It groups official references by lifecycle concern: ALM concepts, PAC CLI and packaging APIs, build tools and provider automation, Dataverse solution APIs and assets, identity and admin, testing and migration, and Azure DevOps, GitHub and standards references. If you're working stage by stage, start with the [lifecycle stages reference](lifecycle-stages-reference.md).

Three good starting points if you're new to custom pipelines:

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/overview-alm) — entry point to Microsoft's ALM concepts, scenarios, and tooling guidance.
- [Microsoft Power Platform CLI introduction](https://learn.microsoft.com/power-platform/developer/cli/introduction) — installation, authentication, and command execution basics.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/power-platform/alm/pipelines) — built-in pipelines, prerequisites, approvals, and extension points.

## Related reading

- [Power Platform custom pipeline lifecycle stages reference](lifecycle-stages-reference.md)
- [Power Platform custom pipeline security and reliability checklist](custom-pipeline-checklist.md)
- [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md)
- [Power Platform ALM Fieldbook (Preview)](overview.md) — hub page and route through the full guide.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind this reference map.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology, solution segmentation, and branch promotion.
- [Power Platform source control and repository structure](source-control.md) — what belongs in Git and how repository layout supports pipelines.
- [Power Platform ALM approaches compared](approaches.md) — neutral comparison of manual, built-in, custom, framework, and accelerator options.
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md) — build identity, packaging, artefact storage, and validation.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — settings files, connection references, and secretless authentication.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — non-solution deployment concerns and idempotency.
- [Power Platform ALM testing and validation](testing-validation.md) — quality gates, environment validation, and test evidence.
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md) — gates, asynchronous imports, and recovery choices.
- [Power Platform ALM security, governance, and operations](security-governance.md) — pipeline supply chain, identity, policy, and operating model.
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) — ALM4Dataverse settings that drive generated pipelines and workflows.
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/) — generated provider files, environment analysis, and direct PowerShell usage.
- [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/) and [GitHub variables](https://alm4dataverse.github.io/stable/setup/github-variables/) — per-environment configuration for ALM4Dataverse on GitHub.
- [Azure DevOps environment variable group](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) and [service connection](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — per-environment configuration on Azure DevOps.
- [Git tags](https://alm4dataverse.github.io/stable/config/git-tags/) — build, solution, and release tag conventions used by ALM4Dataverse.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), and [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) — how generated pipelines are created and what providers restrict.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [glossary](glossary.md), [troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/), and [frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — operating boundaries, terminology, and recovery guidance.
