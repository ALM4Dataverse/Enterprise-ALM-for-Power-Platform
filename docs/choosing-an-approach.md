---
description: "When a custom Power Platform ALM route is justified, how alternatives can coexist with ALM4Dataverse, and how to migrate between routes safely."
---

# Alternatives, coexistence and migration

ALM4Dataverse on Azure DevOps or GitHub Actions is the primary route this guide uses and recommends; [why ALM4Dataverse, and how alternatives compare](approach-comparison.md) sets out that case and the enterprise boundaries that rule out Power Platform Pipelines and manual export and import as enterprise delivery routes.

What sits around that decision matters: platform requirements that constrain any route, when a custom pipeline route is justified, how different routes coexist, and how to leave one without losing your application or its history.

## Platform requirements and boundaries

Platform requirements, not preference, often decide which enterprise route fits. Check current Microsoft documentation before you finalise a choice, because licensing, enforcement and preview status change. [Approaches compared](approach-comparison.md#why-power-platform-pipelines-and-manual-export-do-not-fit-enterprise-alm) explains why Power Platform Pipelines and manual export and import aren't enterprise routes, so they aren't part of this decision.

For ALM4Dataverse and the custom pipeline alternatives, confirm:

- **Azure DevOps plan and controls.** Azure DevOps includes environment approvals and branch policies. Plan for agent capacity, storage, service connection permissions and who maintains the YAML; with ALM4Dataverse the shared implementation owns generated workflow and pipeline files and templates, while your team reviews configuration and Azure DevOps controls. Free private-project hosted jobs have a 60-minute ceiling, so long imports may need a paid parallel job or a secured self-hosted agent.
- **GitHub plan and controls.** Private repositories need a plan with environments, and required reviewers generally need Enterprise Cloud. Plan for runners, storage, environment protection and who maintains workflows and actions; with ALM4Dataverse your team reviews generated workflow and pipeline files, configuration and the shared pin. Where environment reviewers aren't available, manual gate tags record stage order rather than independent approval. [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) compares plans, runners, approvals and storage costs.
- **Identity and tenant boundaries.** ALM4Dataverse on Azure DevOps expects the setup account, organisation and Dataverse environments to share an Entra tenant and targets the commercial public cloud for setup, with other clouds through cloud selection ([platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/)). Cross-tenant delivery is a custom design with per-tenant identities, explicit authorisation and residency review.
- **Managed environments where required.** ALM4Dataverse and the custom pipeline routes covered here don't require managed target environments; confirm managed-environment licensing only where another platform feature you use requires it. [Environment roles and topology](environment-topology.md) covers lifecycle, isolation and licensing.

## When a custom pipeline route is justified

A custom Azure DevOps pipeline or custom GitHub Actions workflow is a valid choice when you need a control or integration ALM4Dataverse doesn't provide and have the platform engineering capacity to own the ALM layer.

Typical justifications include compliance or approval semantics Azure DevOps or GitHub supports but the framework doesn't model, integration with an established engineering or change process, unusual data or infrastructure needs beyond built-in hooks, or a tenant, cloud or platform boundary outside ALM4Dataverse's tested scope.

It's an engineering product your team owns. To match ALM4Dataverse, you build and maintain branch-to-environment mapping and configuration validation, build-once package numbering and dependency ordering.

You also own manifests and dependency locks, target-settings rendering, connection, environment value, process owner and identity handling, ordered data, Fabric, Azure infrastructure, SharePoint and hook steps with retry safety, drift comparison and evidence reporting, and setup and upgrade tooling for shared templates, generated workflow and pipeline files and pinned tools.

Platform plans, tenant boundary design and who maintains each script, connection and credential also stay with you.

![Decision path comparing manual delivery, Power Platform Pipelines, platform-native pipelines, custom pipelines, and ALM4Dataverse based on review needs, scope, platform capacity and ownership](assets/diagrams/approach-decision-path.svg)

*Figure 1. A first-pass decision tree routes work by review need, target management, release scope, platform capacity and appetite to operate custom or framework code.*

Use the tree to narrow options, then test them against the platform boundaries and checklist below. Built-in Dataverse Git integration is an optional source-capture layer.

### Decision checklist

Record the answers, and revisit them when licences, teams or requirements change.

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides which Azure DevOps or GitHub approval controls fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Platform plans govern approvals, runners and storage; confirm tenant boundaries and managed status. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Multi-solution ordering and external data, assets or hooks need a composite build and ordering. ALM4Dataverse supplies this from configuration; a custom pipeline leaves the team to build it. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags aren't backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades and maintenance decide sustainability; ALM4Dataverse shares one implementation, while custom pipelines multiply the code you own. | Staffing, skills, upgrade process, exit plan. |

## Hybrid and coexistence patterns

Most organisations don't replace every process at once. Different application classes can use different enterprise routes if each solution and environment has one release owner and deployment history. Figure 2 shows common routing patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

*Figure 2. Coexistence routing keeps one release path per solution and environment across application classes.*

> [!TIP]
> **Document the hand-off between paths.** Different application classes can use
> different approaches, but each solution and environment still needs one release owner,
> one deployment history and one source of truth.

Common patterns:

- **Built-in Git integration for source plus a controlled release path.** Contributors commit and pull in Power Apps; Azure DevOps or GitHub validates, packages and approves through ALM4Dataverse or a custom pipeline.
- **ALM4Dataverse as the primary enterprise route.** Assign each solution one path; a custom Azure DevOps or GitHub pipeline is valid where you need a control ALM4Dataverse doesn't provide and can own the ALM layer. Never deploy one solution through two pipelines to production; histories, approvals and source of truth conflict.
- **Shared platform services.** A central team owns identities, templates, the shared implementation version or reusable workflows; application teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates; [scaling ALM across repositories and projects](scaling-across-repositories.md) covers that split.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials and keep the old path for audit until retention expires.

Keep elevated production import permissions only until the controlled path is proven.

## Exit and migration paths

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, Git platform policies if migrating, hooks and data steps absent from source |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Platform-specific workflow logic, the ALM layer you built, connections, secrets, and protections when changing platforms; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated workflow and pipeline files, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Freeze the old path and remove its credentials once the new path has proved repeatable through a repeated deployment and a recovery exercise. Update documentation and training so makers don't keep reaching for a retired button or connection.

> [!WARNING]
> **Do not retire the old path until the replacement is proven.** Keep audit access and
> artefacts through the agreed retention period, and remove old credentials only after a
> repeated deployment and recovery check succeed.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives you a low-risk way to adopt enterprise ALM one application at a time. Run guided setup, review the preview — `alm-config.psd1`, generated workflow and pipeline files and the shared `repository`/`ref` pin, using a release tag rather than a moving branch for the trial — and store target values in Azure DevOps or GitHub.

Then prove a repeated deployment and a recovery exercise while the old path stays frozen for that application; widen only when both work.

To configure this, run guided setup for each application you bring in and commit its `alm-config.psd1`. Exit and coexistence costs are yours to judge. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/); routes are compared in [approaches compared](approach-comparison.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

A custom route is a build-your-own version of the skeleton in [approaches compared](approach-comparison.md). The migration advice is the same on Azure DevOps and GitHub: prove it on one application, keep the old path frozen while you test repeated deployment and recovery, then widen.

```yaml
# GitHub Actions — a deliberately custom pipeline
on: [push]
jobs:
  build:
    runs-on: windows-latest
    permissions: { contents: read, id-token: write }
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - uses: actions/upload-artifact@<full-commit-sha>
        with: { name: ContosoCore, path: ./out/ContosoCore.zip }
  deploy:
    needs: build
    environment: TEST
    runs-on: windows-latest
    steps:
      - uses: actions/download-artifact@<full-commit-sha>
        with: { name: ContosoCore, path: ./release }
      - uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
        with:
          environment-url: ${{ vars.DATAVERSE_URL }}
          app-id: ${{ vars.POWERPLATFORM_CLIENT_ID }}
          tenant-id: ${{ vars.POWERPLATFORM_TENANT_ID }}
          client-secret: ${{ secrets.POWERPLATFORM_CLIENT_SECRET }}
          solution-file: ./release/ContosoCore.zip
```

On Azure DevOps the same shape uses `PowerPlatformPackSolution@2`, an artefact publish, then a deployment job whose `environment: TEST` carries the approval and a `PowerPlatformImportSolution@2` step.

Coexistence means both paths exist briefly with one frozen; state which is authoritative per application. Exit is the reverse: source and settings are yours already, so leaving means replacing pipeline logic, not rescuing applications. Budget the pipeline code as a product: upgrades, pin updates and evidence formats are yours for as long as the route runs.

## References and implementation resources

**Platform controls and platform context**

- [GitHub deployments and environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [Actions limits](https://docs.github.com/en/actions/reference/limits) — protection rules and runtime limits.
- [Azure DevOps approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — environment and merge controls.
- [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [GitHub pricing](https://github.com/pricing) and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — current plan and usage costs.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) and [managed environment licensing](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing) — capabilities and licence requirements.

**ALM4Dataverse and platform setup**

- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) — what the primary route automates, what your team owns, and the setup entry points.
- [Platform limitations](https://alm4dataverse.github.io/stable/setup/platform-limitations/) and [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/) - supported tenants, clouds and platform plan limits.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — platform differences, free versus paid runner, approval and storage limits, and their effect on setup.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — platform tasks, actions, CLIs and community tools.

## Related reading

- [Why ALM4Dataverse, and how alternatives compare](approach-comparison.md) — capabilities, operating characteristics, fit, strengths, and limitations.
- [Scaling ALM across repositories and projects](scaling-across-repositories.md) — why copied pipelines stop scaling and how shared implementations keep application repositories thin.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) — platform differences, free versus paid runner, approval and storage limits.
- [Power Platform ALM principles and assessment](principles.md) — control points, ownership, and anti-patterns behind any approach.
- [Power Platform environment roles and topology](environment-topology.md) — environment topology and solution segmentation that shape approach fit.
- [Source control and repository structure](repository-structure.md) — repository layout, formats, secrets hygiene, and Git platform controls.
- [Power Platform ALM anti-patterns](anti-patterns.md) — common shortcuts that undermine delivery controls and how to fix them.
