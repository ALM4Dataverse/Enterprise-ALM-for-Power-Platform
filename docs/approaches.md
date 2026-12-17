---
description: "An overview of Power Platform ALM approaches: how the main options differ, where to compare them in detail, and how to choose one for your team."
---

# Power Platform ALM approaches

There isn't one correct way to run application lifecycle management (ALM) for Microsoft Power Platform. Manual export and import still gets small teams started. Built-in Dataverse Git integration, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, ALM4Dataverse, and a range of scripts and accelerators all solve real problems for real teams. Which one fits you depends on much more than a feature list: who owns releases, how many solutions and developers you have, what has to travel alongside a solution, which environments and licences you already pay for, and how much pipeline engineering your team can sustain.

This page is the hub for that part of the guide. It gives you a quick view of the approaches and then points you to the two companion pages:

- [Power Platform ALM approaches compared](approach-comparison.md) is the detailed, neutral comparison. It covers the landscape, delivery capabilities, operating characteristics, and the fit, strengths, and limitations of each approach.
- [Choosing a Power Platform ALM approach](choosing-an-approach.md) covers the decisions every approach has to make, platform requirements and boundaries, hybrid and coexistence patterns, a decision path with a checklist, and exit and migration paths.

Use the comparison when you're weighing options. Use the decision guide when you already know roughly what you want and need to check whether platform limits or your operating model agree. The rest of the fieldbook then shows how these approaches behave at each stage of the lifecycle.

## At a glance

| Approach | What it is | A reasonable fit when | Main trade-offs to examine |
| --- | --- | --- | --- |
| Manual export and import | A maker exports a solution and someone imports it into the next environment | Releases are rare, the team is small, and documented manual checks are enough | Error-prone repetition, weak evidence, and few controls on what reaches production |
| Dataverse Git integration | Built-in syncing of solutions and solution objects between a developer environment and Azure DevOps or GitHub | Makers want familiar source control without leaving Power Apps, and have simple branch flows | Deployment, validation, and approvals still need pipelines or another process |
| Power Platform Pipelines | In-product deployment pipelines configured by admins and run by makers | Makers should deploy with a few clicks, targets are managed environments, and solution-only deployment fits | Single development environment per solution, one solution per deployment, managed target and licensing requirements |
| Custom provider pipelines | Azure DevOps pipelines or GitHub workflows assembled from PAC CLI, Build Tools, or GitHub Actions | The team needs control over build steps, review, approvals, multiple solutions, data, identities, or cross-tenant flows | The team owns and maintains the pipeline logic, security, and edge cases |
| ALM4Dataverse | A shared automation framework layered on Azure DevOps or GitHub Actions | The team wants configuration-driven export, dependency-ordered deployment, settings, data, and hooks without writing every step | Operating repositories, identities, provider permissions, retention, and custom hooks remains the team's responsibility |
| Other accelerators and scripts | Community or vendor frameworks and bespoke scripts | A maintained framework closely matches an existing provider, process, and support model | Support lifecycles vary. The ALM Accelerator for Power Platform is [deprecated](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) |

This table is deliberately shallow. It's a map, not a ranking, and it doesn't tell you whether an option will actually hold up once the details bite. Every approach mixes platform features, provider features, and things your team builds. The [detailed comparison](approach-comparison.md) weighs them on the same dimensions, and the [decision guide](choosing-an-approach.md) turns that into a choice you can defend.

## How common approaches handle this

Here's the short version of what each approach really owns:

- **Manual export and import** puts a person in the middle of every move. Through Power Apps or the admin centre, sometimes with Configuration Migration Tool or Package Deployer, this works for prototypes and one-off moves. It gets fragile the moment production depends on it.
- **Built-in Dataverse Git integration** gives makers in-product source control for unmanaged solutions. It's a source layer: you usually pair it with Power Platform Pipelines or provider CI for deployment. Confirm YAML support and managed-environment coverage first.
- **Power Platform Pipelines** is Microsoft's in-product solution deployment orchestration through the platform host or an administrator-configured custom host, with extensions and delegated deployments. It's maker-led and Microsoft-supported, but it deploys one solution at a time into managed targets and doesn't move table data or package custom hooks.
- **Custom Azure DevOps or GitHub pipelines** are built by your team around Power Platform CLI (PAC CLI), Power Platform Build Tools, GitHub Actions, PowerShell, or Dataverse APIs. You get maximum flexibility and you own everything that makes it work.
- **ALM4Dataverse** is an open-source, configuration-driven framework that generates provider callers and shared export, build, deployment, data, and hook behaviour inside Azure DevOps or GitHub. It doesn't replace your provider.
- **Scripts and other accelerators** cover narrow gaps or vendor products. Microsoft deprecated the ALM Accelerator for Power Platform; its docs state that no new features are added and issues are no longer reviewed, so it isn't a new-project option. Evaluate any accelerator on the same dimensions as everything else.

None of these starting points is mutually exclusive. Built-in Git integration can supply source to Power Platform Pipelines or a custom pipeline. Pipelines can use extensions to call Azure DevOps or GitHub, and provider pipelines can call Pipelines through PAC CLI. ALM4Dataverse runs inside Azure DevOps or GitHub. The real question is which layer owns each responsibility, and where overlapping layers lack a clear owner.

My advice is to start with the simplest model that meets real requirements, then move when a boundary starts to hurt. With managed environments and one solution, Pipelines plus optional Git integration can give you reviewed, repeatable deployment. Multi-solution builds, data, assets, or hooks need a provider pipeline, ALM4Dataverse, or another supported accelerator. Manual export and import is a temporary bridge, not production control.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is one option in this landscape, aimed at teams using Azure DevOps or GitHub that want a shared implementation of repository-based delivery. Guided or manual setup writes `alm-config.psd1` and generates provider callers for EXPORT, BUILD, DEPLOY, IMPORT, COMPARE, and cleanup. Managed environments aren't required for target deployment.

It isn't a managed service. Your team still owns identities, secrets, branch policies, tests, backups, hooks, retention, and shared-version upgrades, and the [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page sets those out. The [FAQ](https://alm4dataverse.github.io/stable/faqs/#why-should-i-use-this-instead-of-power-platform-pipelines) explains where Power Platform Pipelines may fit better. For a full description of what the framework automates, see [ALM4Dataverse footnote](approach-comparison.md#how-alm4dataverse-approaches-this) in the comparison.

</aside>

## References and custom-pipeline building blocks

**Microsoft Learn: ALM strategy and comparison**

- [ALM basics with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, automation, and team development concepts.
- [Overview of tools and apps used for ALM](https://learn.microsoft.com/en-us/power-platform/alm/tools-apps-used-alm) — Configuration Migration Tool, PowerShell, DevOps, SolutionPackager, and PAC CLI.
- [Use scenarios to implement healthy ALM](https://learn.microsoft.com/en-us/power-platform/alm/implement-healthy-alm) — staged adoption scenarios from new projects to team development.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies, updates, and upgrades.
- [Automate deployments with Dataverse Git integration and pipelines](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/enterprise-power-platform-alm) — Microsoft reference architecture combining Git integration, Pipelines, and Azure DevOps governance.
- [ALM Accelerator for Power Platform (Deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — retirement notice and historical options comparison.

**Provider approvals, environments, and pricing**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing), and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.

The companion pages carry the full reference lists for source formats, Pipelines, environment governance, and custom pipeline building blocks.

## Related reading

- [Power Platform ALM approaches compared](approach-comparison.md) — detailed capabilities, operating characteristics, fit, strengths, and limitations.
- [Choosing a Power Platform ALM approach](choosing-an-approach.md) — responsibilities, platform boundaries, hybrid patterns, decision checklist, and exit paths.
- [Power Platform ALM principles and best practices](principles.md) - control points, ownership and assessment behind any approach.
- [Power Platform ALM anti-patterns](anti-patterns.md) - the shortcuts that undermine those controls and how to spot and fix them.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology and solution segmentation that shape approach fit.
- [Power Platform source control and repository structure](source-control.md) — repository layout, formats, secrets hygiene, and provider controls.
- [Power Platform builds, packages and release artefacts](build-and-artifacts.md) — build-once, artefact identity, validation, and retention.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — target configuration and authentication design.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — what lives outside solutions and how it reaches environments.
- [Approvals, promotion, and recovery](approvals-recovery.md) — gates, separation of duties, partial failures, and honest recovery.
- [Power Platform ALM security, governance, and operations](security-governance.md) — supply-chain security, access governance, and operating model.
- [Custom pipeline reference map](custom-pipeline-reference.md) — official building blocks for building a pipeline from scratch.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — Power Platform Pipelines alternatives, provider choice, licensing, and ALM Accelerator status.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what ALM4Dataverse automates and what your team still owns.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [platform pricing and runner limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) — ALM4Dataverse setup and provider cost details.
