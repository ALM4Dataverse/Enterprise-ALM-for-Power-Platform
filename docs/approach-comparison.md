---
description: "Compare ALM4Dataverse, your own Azure DevOps or GitHub pipelines, Power Platform Pipelines, Dataverse Git integration and manual export, and how to leave."
---

# Approaches compared

**Power Platform Pipelines already promotes the same exported solution through ordered stages.** If all you want is to stop people picking a different ZIP for production, give it credit for solving that problem.

Now take [Contoso's payment terms change](release-story.md). The reviewer needs to see the form change alongside the plug-in source. The build must compile that code and package it with the new reference rows and the script that converts existing suppliers. The data owner needs evidence of a rehearsed upgrade before anyone touches production.

That's where I'd choose **ALM4Dataverse**. I also wrote it, so read this comparison knowing that and check the claims that matter to you. It supplies a maintained implementation on Azure DevOps or GitHub Actions. The team can review source and promote one numbered build across those boundaries without writing the whole delivery system. Check [the cost of switching](#leaving) before deciding.

## Where Power Platform Pipelines and manual export stop

Power Platform Pipelines deploys one solution per request, from a single development environment for that solution to managed targets. It handles connections and variables, supports delegated deployment and exposes extension points. An extension can start other work. That doesn't put compiled inputs, arbitrary data, hooks and workspace definitions under one reviewed build identity or order several solutions for you. It can't deploy across tenants.

Manual export and import can get a prototype moving. It leaves selection of the source, file, settings and target to the operator. A history entry showing a successful import can't establish that the file was built from a reviewed commit or passed the previous gate.

If one solution, in one tenant, with managed targets and no data or code to coordinate is genuinely all you have, use Power Platform Pipelines. You'll be running sooner and Microsoft supports it. Move on when a release needs something it can't carry, not because a guide told you that you were an enterprise.

## What each option controls

1. **ALM4Dataverse** — the primary enterprise route, implemented in depth.
2. **Custom Azure DevOps pipelines or GitHub Actions workflows** — built with PAC CLI, Power Platform Build Tools, Microsoft's Power Platform Actions, PowerShell or Dataverse APIs. Strong platform primitives, but your team builds and owns the ALM layer.
3. **Manual export and import** — through Power Apps or the admin centre, sometimes with Configuration Migration Tool or Package Deployer. Context only.
4. **Built-in Dataverse Git integration** — in-product source control for unmanaged solutions. A source layer, normally paired with Power Platform Pipelines or a custom pipeline.
5. **Power Platform Pipelines** — Microsoft's in-product solution deployment orchestration. Context only.
6. **Other accelerators and custom automation** — scripts, partner products and retired tools. Microsoft deprecated the ALM Accelerator for Power Platform; it is not a new-project option.

![Landscape of Power Platform ALM approaches showing manual export and import, Power Platform Pipelines, custom Azure DevOps or GitHub pipelines, and ALM4Dataverse with fit and watch points alongside other models](assets/diagrams/approach-landscape.svg)

*Figure 1. The range of common starting points grouped by fit and watch points alongside scripts, partner accelerators and retired tools; it is a comparison map, not a ranking.*

Compare ALM4Dataverse with the best custom route you could maintain: one shared, versioned implementation, thin application repositories and a team accountable for fixes. Both avoid copied pipelines. With a custom route you own the packaging, ordering, target binding and recovery logic. With ALM4Dataverse you still test upgrades against representative apps, update pinned references, maintain hooks and support teams that need exceptions. If your existing shared implementation already meets those needs, the migration has to earn its keep.

### What if the maintainer stops?

Ask this about any open-source framework, and particularly about one its author is recommending. ALM4Dataverse is MIT-licensed community software. You don't get a Microsoft support contract with it. Before you adopt it:

- look at its [release history and contributors](https://github.com/ALM4Dataverse/ALM4Dataverse) and decide whether that's enough activity for you;
- pin a release, and keep a copy of the shared repository you control;
- have somebody on your team read and debug the PowerShell, before an outage makes them;
- run the exit once: take a retained build and deploy its solutions with `pac`.

If nobody can own that, choose a route with a vendor behind it. Custom pipelines carry the same risk, by the way. The maintainer is just somebody in your own team.

## Side by side

| Approach | Role in this guide | Source control and review | Build and release control | Multi-solution and data, assets, hooks | Approvals |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Primary enterprise route; implemented in depth | Unpacked XML, config, data, assets, hooks; Azure DevOps or GitHub pull requests | Numbered immutable packages, managed or unmanaged, optional checker, deployment validation and tags | Multiple solutions in dependency order per branch; branch-based development environments; configuration data, assets, hooks, Fabric, Azure infrastructure, SharePoint PnP and Power Pages | Azure DevOps approvals and exclusive locks; GitHub reviewers per plan or gate tags |
| Custom Azure DevOps or GitHub pipelines | Alternative; native platform capability and the extension work to build | Any Git layout; pull requests, branch policies or rulesets and checks | Team-built pack, validation, numbering, storage and promotion using Power Platform tasks, actions or `pac` | Any grouping and parallel development; you build dependency ordering, branch mapping, packaging, manifests and ordering | Azure DevOps or GitHub environments and checks; plan limits apply; you design gate semantics and evidence |
| Manual export and import | Context | Ad hoc files or zips; manual review | Maker export; no standard build | Manual coordination; overwrites likely; out-of-band tools only; no artefact | Environment permissions only |
| Built-in Dataverse Git integration | Context | Unmanaged YAML in Git; in-product commit and pull; pull requests | None; supplies source to Power Platform Pipelines or a custom pipeline | Multiple development environments per repo and branch; one branch per binding; source only, no data or hooks | Pull request review; deployment approval through Pipelines or a custom pipeline |
| Power Platform Pipelines | Context | Host exports and history, not Git; optional Git integration | Platform export on request; same artefact through sequential stages | One solution per deployment; shared or delegated stages; one development environment per solution; solutions, connections and variables only, no table data or packaged hooks | Cloud-flow extensions, delegated identities, admin hub |

| Approach | Setup effort and maker experience | Prerequisites and licensing | Cross-tenant and region | Support and operating cost | Observability, recovery and exit |
| --- | --- | --- | --- | --- | --- |
| ALM4Dataverse | Moderate setup; configuration-driven generated workflow and pipeline files and `alm4d` CLI; pipeline-triggered maker path | Azure DevOps or GitHub, Entra identity, Dataverse access; no managed targets | Not a standard cross-tenant path; Azure DevOps expects one Entra tenant; only public cloud tested | Open-source shared code run by team; Azure DevOps or GitHub costs; shared-version upgrades, identities and hooks owned | Logs, immutable artefacts, tags, deployment pointers, optional preview; backups yours; exit with Git source, zips and hooks |
| Custom Azure DevOps or GitHub pipelines | High build and maintenance; developer-oriented; you own configuration and design | Platform plan, runners, storage, identities; no managed targets | Possible with per-tenant design, not turnkey | Internal engineering plus platform usage; repeated upgrades and fixes per repository | Whatever the team builds; you add drift comparison and evidence; Git and zips portable, pipeline code owned |
| Manual export and import | Low setup; familiar maker screens | Dataverse licences, environment access; no managed targets | Human-driven; governed per move | Low tooling cost, high human risk | Minimal history; backups and manual records; trivial to stop |
| Built-in Dataverse Git integration | Moderate setup; in-product maker source control | Azure DevOps or GitHub; managed environments listed in current FAQ | No cross-tenant; Azure DevOps cross-geo consent | Microsoft feature; Git platform and managed licences | Commit and pull history; source recovery only; YAML portable, deployment separate |
| Power Platform Pipelines | Low-to-moderate setup; strongest maker deployment | Targets managed; premium licences; host and developer rules | No cross-tenant; cross-region via host opt-in | Microsoft product; custom host uses capacity | Run history, host backups, retry, optional redeploy; not rollback; host exports and history |

### When ALM4Dataverse is the wrong choice

**ALM4Dataverse** fits teams on Azure DevOps or GitHub that want configuration-driven, multi-solution releases with data, assets, hooks, adjacent technologies and Azure DevOps or GitHub approvals, without managed targets. Its opinionated contract expects shared-code upgrades, PowerShell and hook ownership, its documented XML layout, one Entra tenant for Azure DevOps setup, and public-cloud testing.

It is a poor fit for maker-only button deployment, for governance that forbids a framework, or where you need a control it does not provide.

Have your answers to these before you decide:

| Question | Why it changes the decision | Evidence to gather |
| --- | --- | --- |
| Who owns releases and approves production? | Decides which Azure DevOps or GitHub approval controls fit and whether duties can be separated. | Named owners, approval matrix, audit expectations. |
| Which environments, licences and plans exist? | Platform plans govern approvals, runners and storage; confirm tenant boundaries and managed status. | Environment and managed status, licence coverage, runner and storage limits. |
| What is in one release? | Multi-solution ordering and external data, assets or hooks need a composite build and ordering. ALM4Dataverse supplies this from configuration; a custom pipeline leaves the team to build it. | Dependency map, data and asset inventory, ordering needs. |
| How many developers and environments run in parallel? | Isolated development and branch policies shape source capture and environment mapping. | Team topology, branch strategy, environment lifecycle. |
| What recovery and evidence must exist? | Run history and tags aren't backups; regulators may require retention and independent approval. | Backup policy, recovery objectives, retention rules. |
| What can the team operate and how would it exit? | Support, upgrades and maintenance decide sustainability; ALM4Dataverse shares one implementation, while custom pipelines multiply the code you own. | Staffing, skills, upgrade process, exit plan. |

## Running more than one route

Most organisations don't replace every process at once. Different application classes can use different enterprise routes if each solution and environment has one release owner and deployment history. The figure shows the usual patterns.

![Delivery path choices from multiple apps or delivery needs to manual export, Power Platform Pipelines, custom pipelines, accelerators, or ALM4Dataverse, all converging on one release path per solution and environment](assets/diagrams/approach-delivery-map.svg)

*Figure 2. Coexistence routing keeps one release path per solution and environment across application classes.*

- **Built-in Git integration for source plus a controlled release path.** Contributors commit and pull in Power Apps; Azure DevOps or GitHub validates, packages and approves through ALM4Dataverse or a custom pipeline.
- **ALM4Dataverse as the primary enterprise route.** Assign each solution one path; a custom Azure DevOps or GitHub pipeline is valid where you need a control ALM4Dataverse doesn't provide and can own the ALM layer. Never deploy one solution through two pipelines to production; histories, approvals and source of truth conflict.
- **Shared platform services.** A central team owns identities, templates, the shared implementation version or reusable workflows; application teams own repositories and `alm-config.psd1`. Document approval and pinning for shared updates; [Many repositories](scaling-across-repositories.md) covers that split.
- **Time-boxed migration.** Freeze the old path, migrate one app or solution at a time, switch credentials and keep the old path for audit until retention expires.

Keep elevated production import permissions only until the controlled path is proven.

## If you sell the solution

This guide assumes you own the environments you deploy to. If you publish to Microsoft Marketplace (formerly AppSource) or ship to customers, the release changes in ways it doesn't cover fully:

- customers choose when to upgrade, so you'll support several versions at once and must test upgrades from each of them;
- you can't fix a customer's environment by hand, so removals, migrations and defaults have to work unattended;
- managed properties decide what customers may change, and loosening them later is easier than tightening them;
- Microsoft expects a [Marketplace package](https://learn.microsoft.com/en-us/power-platform/developer/marketplace/create-package-app) built around Package Deployer, along with its certification checks.

Source control, repeatable builds and upgrade rehearsal still apply. The approval and environment chapters mostly don't, because the last mile belongs to somebody else. ALM4Dataverse's Package Deployer output is **PREVIEW** and isn't a Marketplace submission.

## Leaving

A good approach is one you can leave without losing your application or its history. Before adoption, confirm where source lives, what artefacts exist and which identities you control.

| From | What stays usable | What must be rebuilt or re-owned |
| --- | --- | --- |
| Built-in Dataverse Git integration | Git history and YAML source, packable with current Microsoft tooling | Deployment path, Git platform policies if migrating, hooks and data steps absent from source |
| Custom Azure DevOps or GitHub pipelines | Git history, solution zips, scripts in source | Platform-specific workflow logic, the ALM layer you built, connections, secrets, and protections when changing platforms; delete unused custom steps |
| ALM4Dataverse | Git source, solution packages, data, hook scripts | `alm-config.psd1`, generated workflow and pipeline files, framework conventions; adapt hooks; retain or fork shared code if continuing |
| Scripts or third-party accelerators | Git and solution artefacts the tool wrote | Tool-specific metadata, orchestration, and support agreements; export before ending a contract |

Move the source of truth first, then a non-production target, then production. Prove the new path twice in a representative target and rehearse recovery. At cutover, disable the old triggers and revoke the old production grants before enabling the replacement. Check that only the new path can write. Update documentation and training so makers don't keep reaching for a retired button or connection.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Read what it does and what stays with you](https://alm4dataverse.github.io/stable/concepts/responsibilities/) before you compare anything else. If a control you must have is missing, that page should show you.

[Set up one application in preview first](https://alm4dataverse.github.io/stable/setup/automated-setup/). Pin a release tag for the trial and freeze the old path for that application. Widen the trial after one repeat deployment and one recovery exercise.

## References and implementation resources

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — capabilities, scope, hosting, and frequently asked questions.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — native source control concepts and fusion development.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) — task categories, service connections, and inputs.

## Related reading

- [Building your own pipelines](your-own-pipelines.md): what the custom route takes.
- [Azure DevOps or GitHub](choosing-azure-devops-or-github.md): the platform underneath.
- [Many repositories](scaling-across-repositories.md): the argument for sharing.
