---
description: "Why Power Platform ALM manages Fabric and Power BI, Azure infrastructure and SharePoint templates alongside Dataverse solutions in one release lifecycle."
---

# Adjacent technologies in enterprise ALM

A real Power Platform system rarely consists of Dataverse solutions alone. It usually depends on other Microsoft cloud services and community tools: a Microsoft Fabric workspace or Power BI semantic model behind the reports, an Azure Key Vault or Function App behind a plug-in, a SharePoint site or provisioning template behind a document process, and provider automation that deploys them all. They aren't Dataverse solution components, but they're common in real-world Power Platform systems. Leaving them outside ALM doesn't make them safer; it just creates a second, undocumented release process. This section covers them together so you can version, build, promote and verify them through the same enterprise routes as your solutions.

Some of these technologies are Microsoft cloud services outside Power Platform proper; Power BI belongs to the wider Microsoft Power Platform and Fabric family and has its own workspace-based lifecycle. Either way, they sit outside the Dataverse solution-file model. They're included here because the application depends on them, not because they are alternative delivery approaches. ALM4Dataverse is the primary enterprise implementation route this guide uses and recommends for them too, with custom Azure DevOps pipelines and custom GitHub Actions workflows compared on native capability and what you'd extend to match.

## What belongs in this section

These guides cover technologies that aren't Dataverse solution components but commonly travel with a Power Platform application release:

- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md) covers workspace-scoped semantic models, reports, notebooks, lakehouses and data pipelines, their Fabric Git format, per-environment workspace and parameter values, and the ALM4Dataverse Fabric support for `fab deploy` and `fabric-cicd`.
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) covers Bicep and Terraform modules, remote state, target parameters, least-privilege deployment identities and ordering relative to solution imports.
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) covers PnP provisioning templates, site URLs, permissions, idempotent application and post-provisioning verification.

The [delivery pipeline](delivery-pipeline.md) and [components and platforms](components-and-platforms.md) sections cover artefacts that are Dataverse or Power Platform content, such as solutions, custom connectors, web resources, Code Apps, Power Pages sites, configuration data and deployment hooks. The distinction matters when you plan ordering and ownership, not when you decide whether a change needs review, a build identity, target settings, approval and evidence.

## Why manage them together

**They share the same release.** A new report can depend on a lakehouse that a Fabric pipeline creates, or a canvas app can call an Azure Function backed by Key Vault secrets. If those pieces are deployed by four different people from four different machines, the audit trail stops at the application boundary. One release identity and one ordered promotion path make dependencies visible and retries predictable.

**They share the same controls.** The same identity and role boundaries, approvals, secret handling, artefact retention and recovery decisions apply to infrastructure and workspace definitions. A pipeline that deploys Bicep or Fabric content can use the provider's environment checks, variable groups, OIDC or federated credentials and evidence retention that you already use for solutions. Separate deployment routes mean separate gaps to review.

**They don't share the same transaction.** Managing them together doesn't mean pretending they deploy atomically. Azure deployment isn't transactional with Dataverse solution import, Fabric deployment publishes definitions but not data, and SharePoint template application can overwrite later site changes. Each guide keeps its own ordering, idempotency and verification contract, then composes that contract into the shared pipeline.

## Tools and building blocks

There's no shortage of Microsoft and community tools for these services. Pick a small set that fits your route, pin it and give every tool one clear job. The main building blocks are the Fabric CLI and `fabric-cicd` for Fabric and Power BI, Azure CLI and Bicep or Terraform for Azure infrastructure, and PnP provisioning templates with PnP PowerShell for SharePoint. The [tools and building blocks catalogue](tools-and-building-blocks.md) lists the wider set, with the owner, purpose and boundaries to plan for.

Provider tasks, actions and community tools are building blocks, but assembling them into a separate bespoke pipeline in every application repository creates many large, drifting pipelines to maintain. ALM4Dataverse's shared implementation and pinned `ref` model is what scales consistent lifecycle behaviour for adjacent technologies across many repositories; [scaling across repositories](scaling-across-repositories.md) covers that challenge in depth.

## References and implementation resources

- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md), [Azure infrastructure in ALM](adjacent/azure-infrastructure.md) and [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md) - the focused guides in this section.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration for modules, templates, workspaces and other assets.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team still owns.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider automation around Dataverse and adjacent steps.
- [Fabric CLI](https://microsoft.github.io/fabric-cli/), [fabric-cicd](https://microsoft.github.io/fabric-cicd/latest/) and [Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration) - Microsoft building blocks for Fabric and Power BI delivery.
- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) and [PnP provisioning templates](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-pnp-provisioning) - Microsoft building blocks for Azure infrastructure and SharePoint sites.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Components and platforms](components-and-platforms.md)
- [Operations, security and governance](operations.md)
- [Reference](reference.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md)
- [Azure infrastructure in ALM](adjacent/azure-infrastructure.md)
- [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md)
