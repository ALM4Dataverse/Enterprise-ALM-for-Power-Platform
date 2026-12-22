---
description: "Start here: how Using ALM4Dataverse organises enterprise ALM for Power Platform, with reading paths, scope and a complete map of every page."
---

# Enterprise ALM for Power Platform

*Using ALM4Dataverse*

## Reading paths

Application lifecycle management (ALM) is how you plan, build, release and operate an application through every change. What do you need to do today?

| Start here | First decision | Then |
| --- | --- | --- |
| [Assess a release](assessing-an-existing-process.md) | Can you trace the last production change back to reviewed source? | [Diagnose the weakest control](anti-patterns.md) |
| [Design a release](foundations.md) | Who owns the source, the environments and the decision to go live? | [Follow one build into production](delivery-pipeline.md#follow-build-184) |
| [Investigate a failed release](approvals-and-promotion.md#deployment-execution-is-not-deployment-success) | Has the operation actually stopped? | [Choose a recovery path](recovery.md) |
| [Bring AI coding agents into the team](pro-code-shift.md) | What can an agent change and who can judge the result? | [Agree the team operating model](pro-code/release-and-team-model.md) |

## Why enterprise ALM?

A two-person team can write an app that approves payments. A hundred people can maintain a read-only catalogue. Which release would you worry about more?

Start with the harm a bad change could do. How long can the service be down? Which transactions could you afford to lose? Who can accept that risk? Those answers tell you whether a quick check with a representative user is enough or whether you need an independent approver, a timed cutover rehearsal and a way to reconcile every transaction.

I'd start with separate development, test and production environments, a custom publisher, reviewed source and managed solutions downstream by default. Build once, retain that numbered package and promote it with target settings supplied separately. Name the person who approves it, test the business outcome and rehearse recovery. [Principles and ownership](principles.md) explains why.

![ALM lifecycle from planning through development, build, deployment and operation back to the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. If a customer receives two notifications after a retry, the next change belongs in your release checks as well as in the app.*

## Which approach should I start with?

I recommend **ALM4Dataverse** on [Azure DevOps or GitHub Actions](choosing-azure-devops-or-github.md). Its shared automation captures solution source for review, builds a numbered package and deploys solutions in dependency order alongside settings, data, scripts and supporting services. [Scaling across repositories](scaling-across-repositories.md) explains why that matters once several teams depend on the same controls.

You still own permissions, target values, tests, support and upgrades. If you already have a shared pipeline that does the job, identify the gap before replacing it. Use [approaches compared](approach-comparison.md) to check the fit, including the limits of Power Platform Pipelines and manual delivery, then [Alternatives, coexistence and migration](choosing-an-approach.md) to plan the move.

For a private GitHub repository, don't assume that paying for Team buys you required deployment reviewers. Check the [plan limits](choosing-azure-devops-or-github.md#what-differs-in-practice) before you rely on independent approval.

Ready to configure it? Start with the [GitHub Actions quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-github/) or [Azure DevOps quickstart](https://alm4dataverse.github.io/stable/getting-started/quickstart-azdo/). In each chapter the general advice comes first. **Configuring in ALM4Dataverse** describes framework behaviour; the final implementation section explains what you'd have to build yourself.

## Scope and audience

This guide assumes basic familiarity with Dataverse solutions. It covers Power Apps, Power Automate, Power Pages, Copilot Studio, Copilot Managed Runtime and Dynamics 365 customer engagement apps on Dataverse. Use the [component playbooks](components-and-platforms.md) alongside the lifecycle chapters and the [glossary](glossary.md) when a term has several meanings.

Application design, licence negotiation, wider tenant administration, legacy Dataverse for Teams environments and the Finance and Operations toolchain are outside scope. Check current platform support and licensing before committing to a design.

## Map of the guide

The map below names every destination page. Each section landing explains the intent and links every page in its section.

| Section | Pages |
| --- | --- |
| Start here | [Enterprise ALM for Power Platform overview](overview.md) |
| The pro-code shift | [The pro-code shift](pro-code-shift.md) · [Why pro-code with AI agents is different](pro-code/why-pro-code-with-ai-agents.md) · [Who is the source of truth?](pro-code/source-of-truth.md) · [Teams without a pro-code background](pro-code/skills-and-support.md) · [Review and quality at agent speed](pro-code/review-and-quality.md) · [Identity, access and trust boundaries for AI tooling](pro-code/identity-and-trust.md) · [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) · [Release discipline and the team operating model](pro-code/release-and-team-model.md) |
| Foundations | [Foundations](foundations.md) · [Principles and ownership](principles.md) · [Assessing an existing process](assessing-an-existing-process.md) · [Environment roles and topology](environment-topology.md) · [Solutions and branching](solutions-and-branching.md) · [Branching and promotion models](branching-and-promotion-models.md) · [Repository structure](repository-structure.md) · [Branches and reviews](branches-and-reviews.md) · [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) · [Approaches compared](approach-comparison.md) · [Alternatives, coexistence and migration](choosing-an-approach.md) · [Scaling across repositories](scaling-across-repositories.md) |
| Delivery lifecycle | [Delivery pipeline](delivery-pipeline.md) · [Build process](build-process.md) · [Artefact management](artifact-management.md) · [Dependencies and pinning](dependencies-and-pinning.md) · [Settings and secrets](settings-and-secrets.md) · [Connections and connection references](connections-and-connection-references.md) · [Deployment identities](deployment-identities.md) · [Security roles and assignments](artifacts/security-roles-assignments.md) · [Data, assets and hooks](data-assets-hooks.md) · [Data migration and reconciliation](data-migration-and-reconciliation.md) · [Migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md) · [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) · [Testing and validation](testing-validation.md) · [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md) · [Test data, validation environments and quality gates](test-data-and-quality-gates.md) · [Approvals and promotion](approvals-and-promotion.md) · [Release cadence, trains and hotfixes](release-cadence-and-feature-flags.md) · [Feature flags in Power Platform ALM](feature-flags.md) · [Recovery](recovery.md) · [Composing delivery actions](composing-delivery-actions.md) |
| Components and platforms | [Components and platforms](components-and-platforms.md) · [Solutions and packages](artifacts/solutions-and-packages.md) · [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md) · [Custom connectors](artifacts/custom-connectors.md) · [Plug-ins, controls and identities](artifacts/plugins-controls-identities.md) · [Web resources and front-end assets](artifacts/web-resources-frontend.md) · [Power Apps Code Apps](artifacts/code-apps.md) · [Power Pages sites](artifacts/power-pages-sites.md) · [Desktop flows and RPA](artifacts/desktop-flows-rpa.md) · [Power Apps canvas apps](power-apps-canvas.md) · [Power Automate cloud flows](power-automate-cloud-flows.md) · [Power Platform dataflows](power-platform-dataflows.md) · [Copilot Studio environments and source](copilot-studio-environments-and-source-control.md) · [Copilot Studio agents](copilot-studio-agents.md) · [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) · [Copilot Managed Runtime apps](copilot-managed-runtime.md) |
| Adjacent technologies | [Adjacent technologies](adjacent-technologies.md) · [Fabric and Power BI](adjacent/fabric-and-power-bi.md) · [Azure infrastructure](adjacent/azure-infrastructure.md) · [SharePoint templates](adjacent/sharepoint-templates.md) |
| Operations and security | [Operations, security and governance](operations.md) · [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md) · [Release supply chain security](release-supply-chain.md) · [Governance and operations](governance-and-operations.md) |
| Reference | [Reference](reference.md) · [Anti-patterns](anti-patterns.md) · [Tools and building blocks](tools-and-building-blocks.md) · [Glossary](glossary.md) |

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — Microsoft's definition, scope and building blocks for ALM.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) and [Develop a tenant environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy) — environment separation and tenant-scale strategy.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — managed and unmanaged solutions, publishers, dependencies and the solution lifecycle.
- [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) — adoption-level guidance for moving toward automated ALM.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — platform-managed governance capabilities and licensing context.
- [Power Platform Well-Architected: Operational excellence](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/) — design guidance connecting ALM with operational reliability.
- [Center of Excellence Starter Kit](https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit) — tenant-wide governance and ALM visibility.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — syncing solutions and objects with Azure DevOps or GitHub from Power Apps.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — platform tasks and actions for export, build, deployment and checker analysis.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [PAC CLI solution command reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) — scripted export, import, pack, unpack and checker commands.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/en-us/power-platform/guidance/alm-accelerator/overview) — status and context for older accelerators.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Set and manage branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — Azure DevOps controls for pipelines, branches and approvals.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — GitHub security, protection rules, reviewers and wait timers.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) — Microsoft and community building blocks for enterprise delivery.
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md), [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md), [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates in ALM](adjacent/sharepoint-templates.md) — non-solution technologies managed together with Power Platform systems.

## Related reading

- [Assessing an existing Power Platform ALM process](assessing-an-existing-process.md)
- [Power Platform ALM delivery pipeline](delivery-pipeline.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
