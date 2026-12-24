---
description: "Choose Power Platform environments for development, validation, test and production, know what each is for, and plan for licensing, isolation, backup and reset."
---

# Environments

An environment is a container for apps, flows, data and connections, bound to one tenant and region and holding at most one Dataverse database. Apps use only their environment's data sources, so isolation is the foundation of ALM, and each environment needs its own access, identities and monitoring. Microsoft's [environment strategy guidance](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) recommends at least separate development, test and production environments.

![Power Platform delivery path from development through validation, UAT and pre-production to production, with shared platform controls for managed environments, environment groups, backups, regions and tenants alongside](assets/diagrams/environment-topology.svg)

*Figure 1. A typical path promotes one build from development through validation, UAT and pre-production to production, with shared platform controls alongside.*

## Environment roles and types

Most teams need a small set of recognisable roles. The names do not matter much. What matters is that everyone knows what each environment is for and what is never allowed to happen there.

| Environment role | Typical type | Purpose and access | ALM notes |
| --- | --- | --- | --- |
| Branch development | Sandbox or managed developer | Builders create one branch or feature | One per active branch or shared; never a release target |
| Build validation | Sandbox | Automation verifies import and upgrade | Updated in place without reset; disposable |
| Test and UAT | Sandbox | Testers and business users verify deployment and requirements | Managed builds; non-production data; sign-off names a build identity |
| Pre-production | Sandbox or production-like | Final checks with production-like configuration and integrations | Matches production state before release; no development |
| Production | Production | Live service for end users and automation | Approved managed builds only; block direct edits |
| Default | Default | Shared space for personal productivity | Not a delivery target; no manual backups |

Start with development, test and production. A small team can schedule integration checks and user acceptance in the same test environment if the data stays stable and neither interrupts the other. Give destructive upgrade rehearsals a disposable target. Add development environments when work must proceed in parallel, and separate regional targets where residency rules demand it. Budget for storage, copies and licences before promising each branch its own environment.

### Default, developer and team environments

The default environment is shared by every tenant user, and new users join its Environment Maker role. It suits personal productivity and is unsuitable for controlled delivery. Administrators can restrict creation and use [environment routing](https://learn.microsoft.com/en-us/power-platform/admin/default-environment-routing) to send makers to personal developer environments. Microsoft also recommends [securing the default environment](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/secure-default-environment).

Developer and team environments are changing. At the time of writing (December 2026), unmanaged developer environments are deprecated. You can no longer create one. Since 15 December 2026 existing ones have been marked **Suspended**, which is only a warning: they keep working. Deletion starts on 15 January 2027, with 28 days for a tenant administrator to recover one. Dates roll out by region. Convert anything you need to a managed environment, or move its solutions, before then. Each user can create one managed developer environment.

Dataverse for Teams environments are also deprecated: creation ended on 15 November 2026, the same warning state begins on 15 September 2027 and deletion starts on 30 October 2027. See [important changes](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) and [Dataverse for Teams environments](https://learn.microsoft.com/en-us/power-platform/admin/about-teams-environment).

## Regions and update order

Environments belong to one tenant and region. Data, apps, connections and gateways stay in that region. See the [regions overview](https://learn.microsoft.com/en-us/power-platform/admin/regions-overview) and [macro region geography](https://learn.microsoft.com/en-us/power-platform/admin/macro-regions).

Service updates roll out through geographic stations in sequence, so environments can briefly run different versions. Microsoft warns that a solution cannot reliably be imported into an environment older than the one it was exported from. Keep development in the same or an earlier station than production.

## Managed environments and licensing

Managed environments are premium governance capabilities enabled on production, sandbox, trial or developer environments. They include environment groups, sharing limits, usage insights, data policies, solution checker and extended backup retention. See the [managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview).

They create licensing obligations. Licences such as Power Apps Premium, Power Automate Premium, Copilot Studio, Power Pages, qualifying Dynamics 365 licences and certain pay-as-you-go meters include managed environments. Every active user running an app or cloud flow there needs a licence, and Microsoft has announced that from February 2027 users without one will be blocked from opening apps after notification stages. Review the [licensing requirements](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-licensing).

Managed environments are required for some platform-native features, including Dataverse Git integration; check current Microsoft requirements before choosing them. Environment groups add policy rules such as sharing limits and solution-checker enforcement, and only managed environments can join a group. See [environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups).

## Shared or isolated development?

Treat each development environment as belonging to one branch at a time. A shared development environment per branch or team has the lowest overhead, but concurrent edits can overwrite each other and exports include all current changes. An environment per branch or feature isolates work and can be short-lived and recreated from source, at the cost of more environments, provisioning, target configuration and cleanup.

Microsoft's [team development guidance](https://learn.microsoft.com/en-us/power-platform/alm/team-development-alm) recommends developer isolation, with the active solution unmanaged and dependencies managed. Many teams start shared and move to isolated environments as concurrency grows. Move sooner if two makers are regularly overwriting each other.

If an environment must be shared between streams, reserve it explicitly for one branch at a time and serialise exports, imports and validation runs. Parallel streams need separate environments, not a queue for the same one. [Branching and promotion](branching-and-promotion-models.md) compares the common branch models, pairs them with development environments and explains how changes merge.

## Create, copy, reset and restore

- **Creation.** Enabling Dynamics 365 apps is a provisioning-time decision that cannot be changed later. Choose name, type, region, security group and database deliberately ([Create and manage environments](https://learn.microsoft.com/en-us/power-platform/admin/create-environment)).
- **Backups and restore.** System backups default to seven days; production managed environments can extend this to 28 days. Manual backups are unavailable for the default environment. Restores stay in the same region, target a sandbox or developer environment (switch production to sandbox and back for a production restore), and match the managed property ([Back up and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments)).
- **Reset, copy and delete.** Reset permanently deletes and reprovisions a sandbox or developer environment ([Reset](https://learn.microsoft.com/en-us/power-platform/admin/reset-environment)). Copy stays within the same tenant and region, never targets production, and may omit components outside solutions ([Copy](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment)). Deletion frees storage and blocks URL reuse for at least 24 hours ([Delete](https://learn.microsoft.com/en-us/power-platform/admin/delete-environment)). Pipeline configuration needs updating after a reset or deletion.

Plan when each branch environment is retired, and who does it.

## When two applications share a target

Keep a register of which applications share each target. If the supplier and finance apps share test, agree who can reset it and who restores the baseline. A disposable environment for one team may hold another team's only rehearsal data. See [Many repositories](scaling-across-repositories.md).

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Map the environments you already have](https://alm4dataverse.github.io/stable/usage/branching-strategies/). Creating, copying, resetting and licensing them stays with you. BUILD validation updates its environment in place, so don't share it between parallel streams.

## References and implementation resources

- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - environment separation, service update stations and solution import direction.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) - capabilities, configuration and licence obligations.
- [Important changes coming in Power Platform](https://learn.microsoft.com/en-us/power-platform/important-changes-coming) - deprecation timelines for unmanaged developer environments and Dataverse for Teams.

## Related reading

- [Branching and promotion](branching-and-promotion-models.md): pair branches with these environments.
- [Identities and access](deployment-identities.md): keep a mistake in one environment out of the others.
- [Recovery](recovery.md): what a restore really involves.
