---
description: "A neutral comparison of Power Platform ALM approaches: manual export and import, Dataverse Git integration, Pipelines, custom CI/CD, and ALM4Dataverse."
---

# Power Platform ALM approaches compared

Microsoft Power Platform supports several legitimate ways to move solutions from development to production. A small team can export and import through the maker portal; another organization can connect environments to Git and deploy through Power Platform Pipelines; a platform team can build Azure DevOps or GitHub pipelines around the Power Platform CLI (PAC CLI); and another can adopt ALM4Dataverse or a partner accelerator. Each model divides responsibility differently among makers, administrators, release managers, and pipeline code.

There is no universally best approach. Fit depends on who owns the release process, how many solutions and developers are involved, whether configuration data and assets must move with the solution, which environments and licenses exist, how much pipeline engineering the organization can sustain, and what evidence regulators or auditors expect. This page compares the main approaches neutrally, identifies their fit boundaries, and explains how organizations can combine or migrate between them. It does not replace the official requirements or the detailed ALM4Dataverse setup guides linked below.

## What every ALM approach has to decide

Application lifecycle management (ALM) for Power Platform takes an app from development through testing, release, operation, and retirement. A **solution** packages Dataverse apps, tables, flows, roles, and other components; **unmanaged solutions** are editable in development, while **managed solutions** deploy downstream and should come from a controlled build. Any credible approach answers eight questions.

| Responsibility | Question the approach must answer | Failure sign when it is implicit |
| --- | --- | --- |
| Source control and review | Where is source, how do changes arrive, and who reviews them? | Zips in chat, or unreviewed production-bound changes. |
| Build and packaging | What creates an immutable package, with pinned tools? | Rebuilt from a changed environment, or one version with different content. |
| Environment configuration and identity | How are connections, variables, settings, ownership, and credentials resolved? | Hand-edited target values, secrets in source, personal production credentials. |
| Validation and testing | What proves import, upgrade, and app behavior? | Deployment success treated as a working app. |
| Data, assets, and hooks | How do rows, infrastructure, portal assets, and hooks move in order? | Import succeeds but data or resources are missing. |
| Approvals and separation of duties | Who authorizes promotion, independent of the deployer? | One identity writes, approves, and deploys without a record. |
| Observability and recovery | What history, evidence, and backups exist, and how are partial failures recovered? | Expired logs, tags mistaken for backups, assumed rollback. |
| Ownership and support | Who operates, upgrades, and owns failures? | A prototype loses its owner. |

Approaches differ in how much the platform supplies, how much the Git provider owns, and how much the team builds. Compare the whole list, not one feature such as whether a YAML file exists.

## The landscape of Power Platform ALM approaches

Six models recur in practice:

1. **Manual export and import** through Power Apps or the admin center, sometimes with Configuration Migration Tool or Package Deployer.
2. **Built-in Dataverse Git integration**, in-product source control for unmanaged solutions; a source layer normally paired with Pipelines or provider CI for deployment.
3. **Power Platform Pipelines**, Microsoft's in-product solution deployment orchestration through the platform host or an administrator-configured custom host, with extensions and delegated deployments.
4. **Custom Azure DevOps or GitHub pipelines** built with Power Platform CLI (PAC CLI), Power Platform Build Tools, GitHub Actions, PowerShell, or Dataverse APIs and maintained by the organization.
5. **ALM4Dataverse**, an open-source configuration-driven framework generating provider callers and shared export, build, deployment, data, and hook behavior.
6. **Other accelerators and custom automation**, including scripts, partner products, and retired tools. Microsoft deprecated the ALM Accelerator for Power Platform; its docs state that no new features are added and issues are no longer reviewed, so it is not a new-project option.

![Landscape of Power Platform ALM approaches showing manual export and import, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, and ALM4Dataverse with fit and watch points alongside other models](assets/diagrams/approach-landscape.svg)

*Figure 1. The landscape groups common starting points by fit and watch points alongside scripts, partner accelerators, and retired tools; it is a comparison map, not a ranking.*

The four starting points in Figure 1 are not mutually exclusive. Built-in Git integration can supply source to Power Platform Pipelines or a custom pipeline. Pipelines can use extensions to call Azure DevOps or GitHub, and provider pipelines can call Pipelines through PAC CLI. ALM4Dataverse runs inside Azure DevOps or GitHub rather than replacing it. The key question is which layer owns each responsibility, and where overlapping layers lack a clear owner.

## How the approaches compare

The first table compares delivery capabilities; the second compares operating characteristics. Cells summarize typical behavior, with requirements and exceptions covered below.

| Approach | Source control and review | Build and release control | Multi-solution and multi-developer | Data, assets, and hooks | Approvals |
| --- | --- | --- | --- | --- | --- |
| Manual export and import | Ad hoc files or zips; manual review | Maker export; no standard build | Manual coordination; overwrites likely | Out-of-band tools; no artifact | Environment permissions only |
| Built-in Dataverse Git integration | Unmanaged YAML in Git; in-product commit and pull; provider PRs | None; supplies source to Pipelines or CI | Multiple development environments per repo and branch; one branch per binding | Solution and canvas source; no data or hooks | PR review; deployment approval via Pipelines or CI |
| Power Platform Pipelines | Host exports and history, not Git; optional Git integration | Platform export on request; same artifact through sequential stages | One solution per deployment; shared or delegated stages; one development environment per solution in current docs | Solutions, connections, variables; no table data; flow extensions | Cloud-flow extensions, delegated identities, admin hub |
| Custom Azure DevOps or GitHub pipelines | Any Git layout; PRs, branch policies, checks | Team-built pack, validation, storage, promotion | Any grouping; feature branches, parallel development | Custom scripts, steps, hooks for anything | Provider environments and checks; plan limits |
| ALM4Dataverse | Unpacked XML, config, data, assets, hooks; provider PRs | Numbered packages, managed or unmanaged, optional checker and validation, tags | Multiple solutions in dependency order per branch; branch-based development environments | Data, assets, hooks, infrastructure, PnP, Power Pages, security | Azure DevOps approvals and locks; GitHub reviewers per plan or gate tags |

| Approach | Setup effort and maker experience | Prerequisites and licensing | Cross-tenant and region | Support and operating cost | Observability and recovery | Exit path |
| --- | --- | --- | --- | --- | --- | --- |
| Manual export and import | Low setup; familiar maker and admin screens | Dataverse licenses, environment access; no managed targets | Human-driven; governed per move | Low tooling cost, high human risk | Minimal history; backups and manual records | Trivial: stop |
| Built-in Dataverse Git integration | Moderate setup; in-product maker source control | Azure DevOps or GitHub; current FAQ lists managed environments | No cross-tenant; Azure DevOps cross-geo consent | Microsoft feature; provider and managed licenses | Commit and pull history; source recovery only | Git history and YAML portable; deployment separate |
| Power Platform Pipelines | Low-to-moderate setup; strongest maker deployment | Targets managed; premium licenses; host and developer rules | No cross-tenant; cross-region via host opt-in | Microsoft product; custom host uses capacity | Run history, host backups, retry, optional redeploy; not rollback | Host exports and history; Git source only if paired |
| Custom Azure DevOps or GitHub pipelines | High build and maintenance; developer-oriented | Provider plan, runners, storage, identities; no managed targets | Possible with per-tenant design, not turnkey | Internal engineering plus provider usage | Whatever the team builds | Git and zips portable; pipeline code owned |
| ALM4Dataverse | Moderate setup; pipeline-triggered maker path | Azure DevOps or GitHub, Entra identity, Dataverse access; no managed targets | Not a standard cross-tenant path; Azure DevOps setup expects one Entra tenant; only public cloud tested | Open-source code run by team; provider costs; upgrades and hooks owned | Logs, immutable artifacts, tags, optional comparison preview; backups yours | Git source, zips, hooks; framework config replaced or ported |

**Maker experience** differs from governance: manual import is familiar but weakly reviewed; custom pipelines control delivery strongly with little in-product guidance. **Observability** differs from recovery: history shows attempts, but upgrades, deleted components, and data changes may not reverse cleanly. Backups and tested recovery remain essential. Scripts and third-party accelerators vary by implementation; evaluate them on the same dimensions.

## Fit, strengths, and limitations by approach

| Approach | Best fit | Strengths | Limitations and poor fit |
| --- | --- | --- | --- |
| Manual export and import | Prototypes, one-off moves, small teams with infrequent releases and low change control | No new pipeline; immediate; existing permissions suffice | Weak review and audit, drift, configuration errors, poor multi-maker coordination; poor fit once production depends on it |
| Built-in Dataverse Git integration | Fusion teams wanting in-product source control on Azure DevOps or GitHub with managed environments | Low-friction commit, pull, and conflict experience; readable YAML; source foundation for Pipelines or CI | Source only, one branch per binding, all pending changes per solution committed, no cross-tenant or XML, managed-environment prerequisite; poor fit without managed licensing |
| Power Platform Pipelines | Maker-led deployment of one solution at a time into managed environments where scheduling, validation, and host backups matter | Microsoft-supported quick maker path, preflight validation, connection and variable prompts, shareable stages, delegated service principal | Solutions only, no table data, no custom build or packaged hooks, managed targets, no cross-tenant, extension setup; poor fit for data-heavy or multi-solution products |
| Custom Azure DevOps or GitHub pipelines | Teams with CI/CD skills and needs beyond in-product features: multiple solutions, data, infrastructure, tests, or compliance gates | Maximum flexibility; provider-native review, approvals, and integration with engineering systems | Ongoing ownership of packaging, identities, error handling, retention, security, docs; poor fit without platform engineering capacity |
| ALM4Dataverse | Teams on Azure DevOps or GitHub wanting configuration-driven multi-solution releases with data, assets, hooks, and provider approvals without managed targets | Guided setup, generated callers, immutable builds, ordering, target settings, hooks, extensibility, both providers | Opinionated contract, shared-code upgrades, PowerShell and hook ownership, documented XML layout, provider limits; poor fit for maker-only button deployment or where governance forbids operating a framework |
| Scripts and accelerators | A narrow gap or evaluated product with clear vendor support | Tailored to unusual needs | Support, security, testing, and upgrade burden vary; retired ALM Accelerator is not a new-project option; poor fit with unclear ownership or exit path |

Start with the simplest model that meets real requirements, then move when a boundary hurts. With managed environments and one solution, Pipelines plus optional Git integration can provide reviewed, repeatable deployment. Multi-solution builds, data, assets, or hooks need a provider pipeline, ALM4Dataverse, or another supported accelerator. Manual export and import is a temporary bridge, not production control.

## How ALM4Dataverse approaches this

ALM4Dataverse is one option in the landscape for teams using Azure DevOps or GitHub that want a shared implementation of repository-based delivery. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) explains where Power Platform Pipelines may fit better, and the [README comparison](https://github.com/ALM4Dataverse/ALM4Dataverse/blob/main/README.md#how-it-compares) summarizes feature coverage.

The framework keeps a small application repository per application and a shared automation repository referenced by an explicit `repository` and `ref`. Guided or manual setup writes `alm-config.psd1` and generates provider callers for EXPORT, BUILD, DEPLOY, IMPORT, COMPARE, and cleanup. EXPORT writes unpacked source from development to a branch. BUILD produces a numbered package with pinned dependencies, optional Solution Checker, and optional deployment validation. DEPLOY installs the selected package in dependency order and applies target connections, environment values, process ownership, security assignments, hooks, and optional infrastructure or data moves. Authorization uses provider features: Azure DevOps environment approvals and locks, or GitHub environment reviewers where the plan supports them, with manual gate tags as a fallback that records order rather than independent approval. Managed environments are not required for target deployment.

ALM4Dataverse is not a managed service. The team owns identities, secrets, branch policies, tests, backups, hooks, retention, and shared-version upgrades. Its [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page lists these obligations; [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) covers setup choices; and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) compares provider constraints. Environment Analysis is **PREVIEW** and may be incomplete or incorrect. [Source control](source-control.md) covers repository structure and [build and artifacts](build-and-artifacts.md) covers packaging.

## Platform requirements and boundaries

Approach fit is often decided by platform requirements rather than preference. Check current Microsoft documentation before finalizing a choice, because licensing, enforcement, and preview status change.

| Boundary | Official requirement or behavior | Consequence for the decision |
| --- | --- | --- |
| Managed targets for Pipelines | All pipeline targets must be managed environments, which require premium use rights. Host and development environments need not be managed. | Budget for managed licensing and admin work. Enforcement from October 2026 gives an unmanaged target a 30-day grace period plus one 30-day extension before deployments are blocked. |
| Managed environments for Git integration | The Git integration FAQs list managed environments as a prerequisite for connected development and target environments and all users in the environment. | Not an escape from managed licensing; confirm coverage for every bound environment. |
| Pipelines scope | Deploys solutions plus connection references and environment variables, not table records. One solution per deployment; no unmanaged; default import upgrades without overwriting customizations. | Do not use Pipelines for multi-solution bundles, configuration data, custom packaging, or packaged hooks. |
| Hosts and stages | All participating environments need Dataverse databases. Platform-host personal pipelines support three environments, cannot be shared or extended, and cannot target default or Teams environments. Custom hosts recommend a dedicated production environment and support up to seven stages, sharing, and extensions; one environment per host. Deleting a host deletes pipelines and run data. | Platform host suits lightweight personal flows; governed delivery needs a custom host and its lifecycle. |
| Cross-tenant and region | Pipelines cannot deploy across tenants; cross-region within a tenant needs the cross-geo setting. Git integration does not support cross-tenant scenarios and requires consent when an Azure DevOps environment and repository are in different geographies. | Cross-tenant ALM needs a provider-based or manual design with explicit identities and data-residency review. |
| Extensions and approvals | Pipelines approvals, delegation, and gates use gated extensions and cloud flows; extension features roll out by region and custom hosts may need package updates. Personal pipelines cannot be extended. Stage-owner delegated deployments cannot use OAuth connection references. | Treat governance as a configuration project and test flows, ownership, and connections. Updating connection references without an existing target value and custom deployment settings for stage-owner delegation need workarounds. |
| Provider plans, deprecated and preview tools | Azure DevOps includes environment approvals; GitHub private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. ALM Accelerator is deprecated; Pipelines Power BI dashboards and datasets are preview and unsupported. | Approval design and cost depend on the provider plan; gate tags or extra minutes do not add missing GitHub features. Avoid retired or preview controls in regulated paths. |

Implementation details also matter. Pipelines centers on one development environment per solution, making isolated per-developer environments a weaker fit than Git branching. Service-principal delegation needs enterprise-application ownership, Deployment Pipeline Administrator in the host, and System Administrator in targets; review those privileges periodically. ALM4Dataverse expects the Azure DevOps organization and environments to share an Entra tenant and notes only public cloud is tested end to end; GitHub workflows also rely on plan environments. Cross-tenant delivery is a custom design with per-tenant identities, explicit authorization, and residency review.

Official sources for these boundaries include the [Power Platform Pipelines overview](https://learn.microsoft.com/en-us/power-platform/alm/pipelines), [platform host prerequisites](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines), [custom host prerequisites](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines), [admin deployment settings](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub), [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs), [delegated deployments](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup), [extensions](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines), and the [ALM Accelerator notice](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview).

## Hybrid and coexistence patterns

Most organizations do not replace every process at once. Different application classes can use different approaches if each solution and environment has one release owner and deployment history. Figure 2 shows common routing patterns.

```mermaid
flowchart TB
    Start["Multiple apps or delivery needs"] --> Simple["Maker-led single-solution apps"]
    Start --> Complex["Multi-solution, code-first, or data and asset releases"]
    Start --> Prototype["Prototypes and one-off moves"]

    Simple --> P1{"Targets can be managed<br/>and licensing fits?"}
    P1 -->|"Yes"| P["Power Platform Pipelines<br/>optional Git integration for source"]
    P1 -->|"No"| Complex

    Complex --> C1{"Have provider CI/CD<br/>skills and capacity?"}
    C1 -->|"Yes"| C["Azure DevOps or GitHub pipeline<br/>or ALM4Dataverse from Git"]
    C1 -->|"No"| A["Supported accelerator or<br/>managed product; build capacity"]

    Prototype --> M["Manual export and import<br/>with documented exit criteria"]
    M -->|"Before production dependence"| Complex

    P --> Rule["One release path per solution and environment<br/>Retire duplicate paths and credentials"]
    C --> Rule
    A --> Rule

    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class P,C,Rule core
    class Simple,Complex,Prototype,P1,C1 accent
    class M warn
    class Start,A neutral
```

*Figure 2. Coexistence routing separates maker-led, repository-based, and manual delivery, converging on one release path per solution and environment.*

Several patterns work well:

- **Built-in Git integration for source plus a provider pipeline for release.** Makers commit and pull in Power Apps; Azure DevOps or GitHub validates, packages, and approves. Confirm YAML support and managed-environment coverage.
- **Pipelines for simple apps, a provider pipeline or ALM4Dataverse for complex ones.** Assign each solution one path. Never deploy one solution through two pipelines to production; histories, approvals, and source of truth conflict.
- **Manual intake for prototypes.** Allow manual moves while an app proves value, with a named owner and trigger to adopt a controlled path before production data or users.
- **Shared platform services.** A central team owns identities, templates, shared automation versions, or reusable workflows; app teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials, and keep the old path for audit until retention expires.

Avoid one solution with two active deployment paths, which splits approvals and incident response, and keep elevated production import permissions only until the controlled path is proven.

## Choosing an approach with a decision path

Figure 3 provides a first-pass decision tree. Use it to narrow options, then validate against the platform boundaries and the decision checklist below.

```mermaid
flowchart TB
    Q0{"Need versioned review and<br/>repeatable release?"} -->|"No"| Manual["Manual export and import<br/>accept weak audit and drift risk"]
    Q0 -->|"Yes"| Q1{"Single solution, maker-led,<br/>and targets can be managed?"}
    Q1 -->|"Yes"| Q2{"Need table data, assets, hooks,<br/>or multi-solution releases?"}
    Q2 -->|"No"| Pipelines["Power Platform Pipelines<br/>optional Git integration for source"]
    Q2 -->|"Yes"| Q3

    Q1 -->|"No"| Q3{"Have Azure DevOps or GitHub<br/>CI/CD capacity?"}
    Q3 -->|"No"| Accel["Supported accelerator,<br/>managed product, or build capacity"]
    Q3 -->|"Yes"| Q4{"Need custom build, test, or data<br/>logic beyond provider actions?"}
    Q4 -->|"No"| Provider["Provider-native pipeline<br/>with Build Tools or Actions"]
    Q4 -->|"Yes"| Q5{"Will you own configuration,<br/>hooks, and shared upgrades?"}
    Q5 -->|"Yes"| ALM["ALM4Dataverse or a fork<br/>with hooks and extensions"]
    Q5 -->|"No"| Custom["Modular custom pipeline<br/>or supported third-party product"]

    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef warn fill:#fdecea,stroke:#b42318,color:#4a1511
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class Pipelines,Provider,ALM core
    class Q0,Q1,Q2,Q3,Q4,Q5,Provider accent
    class Manual warn
    class Accel,Custom neutral
```

*Figure 3. A first-pass decision tree routes work by review need, target management, release scope, provider capacity, and appetite to operate custom or framework code.*

The tree treats built-in Git integration as an optional source-capture layer beside Pipelines or provider CI. Without managed environments the Pipelines branch is unavailable; Azure DevOps capacity still leaves the question of whether owning custom logic is worthwhile.

### Decision checklist

Record the answers below with the decision, and revisit them when licenses, teams, or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides whether maker, provider, or extension approvals fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licenses, and plans exist? | Pipelines and Git integration depend on managed environments; provider plans govern approvals, runners, storage. | Environment and managed status, license coverage, runner and storage limits. |
| What is in one release? | Pipelines deploys one solution at a time; multi-solution ordering and external data, assets, or hooks need a composite build. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags are not backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades, hooks, and maintenance decide sustainability; portable artifacts protect against lock-in. | Staffing, skills, upgrade process, exit plan. |

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artifacts exist, and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Manual export and import | Solution zips and hand-made Git commits | Source history, packaging, environment settings, approvals, evidence |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, provider policies if migrating, hooks and data steps absent from source |
| Power Platform Pipelines | Exported solution artifacts and run records from host history | Git source if absent, packaging, data and hooks, provider approvals; pipeline definitions are host configuration |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Provider-specific workflow logic, connections, secrets, and protections when changing providers; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated callers, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artifacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Migrate source of truth first, then a non-production target, then production. Freeze the old path and remove its credentials after the new path demonstrates a repeatable deployment, a repeated deployment, and a recovery exercise. Update documentation and training in the same change so makers do not keep using a retired button or connection.

## References and custom-pipeline building blocks

**Microsoft Learn: ALM strategy and comparison**

- [ALM basics with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, automation, and team development concepts.
- [Overview of tools and apps used for ALM](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) — Configuration Migration Tool, PowerShell, DevOps, SolutionPackager, and PAC CLI.
- [Use scenarios to implement healthy ALM](https://learn.microsoft.com/en-us/power-platform/alm/implement-healthy-alm) — staged adoption scenarios from new projects to team development.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies, updates, and upgrades.
- [Automate deployments with Dataverse Git integration and pipelines](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/enterprise-power-platform-alm) — Microsoft reference architecture combining Git integration, Pipelines, and Azure DevOps governance.
- [ALM Accelerator for Power Platform (Deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — retirement notice and historical options comparison.

**Built-in Dataverse Git integration and source formats**

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.
- [Connect Dataverse Git integration to a Git provider](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/connecting-to-git) — environment versus solution binding and multiple development environments.
- [Source control operations](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/source-control-operations) — commit, pull, updates, and conflict resolution.
- [Git integration FAQs](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/faqs) — managed-environment prerequisites, provider and tenant limits, and file size behavior.
- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) and [Source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) — YAML versus XML layouts and team workflows.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) — `.pa.yaml` representation and limitations.

**Power Platform Pipelines and environment governance**

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, scope, hosting, and frequently asked questions.
- [Set up pipelines](https://learn.microsoft.com/en-us/power-platform/alm/set-up-pipelines) — platform host versus custom host and personal pipelines.
- [Create pipelines using the platform host](https://learn.microsoft.com/en-us/power-platform/alm/platform-host-pipelines) — three-environment limit, prerequisites, and limitations.
- [Configure pipelines using a custom host](https://learn.microsoft.com/en-us/power-platform/alm/custom-host-pipelines) — environment roles, up to seven stages, sharing, and security roles.
- [Run pipelines](https://learn.microsoft.com/en-us/power-platform/alm/run-pipeline) — deployment flow, scheduling, monitoring, and cancellation.
- [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) — gated extensions, events, actions, and approval logic.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment prerequisites, sharing, and approval.
- [Admin deployment page](https://learn.microsoft.com/en-us/power-platform/alm/admin-deployment-hub) — tenant deployment management and managed-environment enforcement.
- [Import solutions from a pipelines host](https://learn.microsoft.com/en-us/power-platform/alm/import-from-pipelines-host) and [Redeploy past solution versions](https://learn.microsoft.com/en-us/power-platform/alm/redeploy-past-solution-versions) — recovery from host-side backups.
- [Enable cross-geo solution deployments](https://learn.microsoft.com/en-us/power-platform/alm/enable-cross-geo-solution-deployments) — cross-region opt-in and data-sharing implications.
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — group rules and managed-environment capabilities.
- [Managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — premium use rights and licensing requirements.

**Custom Azure DevOps and GitHub pipeline building blocks**

- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [Build tool tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) — task categories, service connections, and inputs.
- [Power Platform Build Tools marketplace listing](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.PowerPlatform-BuildTools) — extension install and release notes.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [Power Platform actions marketplace](https://github.com/marketplace/actions/powerplatform-actions) — action capabilities and authentication options.
- [Power Platform CLI overview](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [`pac solution` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scriptable export, unpack, pack, import, settings, and checker commands.
- [`pac pipeline` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/pipeline) — run and manage Power Platform Pipelines from the CLI.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings file format and import parameters.
- [Use environment variables in Power Platform solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [Solution Checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — configuration and validation concepts.
- [Package Deployer tool](https://learn.microsoft.com/en-us/power-platform/alm/package-deployer-tool) and [Move configuration data with the Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data) — out-of-band packaging and data movement alternatives.

**Provider approvals, environments, and pricing**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing), and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.

## Related reading

- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md) — build-once, artifact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
- [Custom pipeline reference map](custom-pipeline-reference.md) — official building blocks for building a pipeline from scratch.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — Power Platform Pipelines alternatives, provider choice, licensing, and ALM Accelerator status.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse automates and what your team still owns.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) — ALM4Dataverse setup and provider cost details.
