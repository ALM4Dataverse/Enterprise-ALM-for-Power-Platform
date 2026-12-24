---
description: "Run Power Platform releases after go-live: policies that affect deployment, named owners, alerts worth reading and a way to notice when work stops."
---

# Governance and operations

Securing the release pipeline answers who can deploy. It doesn't answer what exists in each environment, who can reach it, or what happens when something drifts. That's the job of governance and operations, and the two have to agree: a tightly locked pipeline deploying into an open environment still leaves the business exposed.

## Policies that change what a release can do

| Governance area | Platform controls | ALM implications |
| --- | --- | --- |
| Tenant and identity access | Entra ID, Conditional Access, security groups, guest access settings, admin roles | Use dedicated deployment identities and service accounts; keep admin roles out of automation; review access regularly |
| Environment strategy | Managed environments, environment groups and rules, sharing limits, environment routing | Separate development, validation and production; apply consistent rules; account for licensing |
| Data policies | DLP connector policies, endpoint controls, custom connector governance | Solutions adding connectors or endpoints must comply before deployment; policy changes can break running apps and flows |
| Data protection and residency | Dataverse auditing, Purview activity logs, region placement, retention, cross-geo controls | Export only intended configuration data; avoid personal data in repositories and artefacts; test restores and retention |
| Cost and capacity | Managed environment licensing, storage and capacity limits, runner minutes and paid parallelism | Budget for validation, backups, artefact retention, and long imports; monitor consumption |

**Environment groups and rules** let a policy published on a group lock the corresponding setting across member environments, so environment administrators can't override it locally. **Managed environments** unlock sharing limits, extended backup retention, solution checker enforcement and environment groups. They complement deliberate environment and identity design; they don't replace it.

**Data loss prevention (DLP) policies** define which connectors can be used together and can restrict endpoints. They interact with ALM in both directions. A solution that adds a connector outside policy might import successfully but then fail at runtime for users, so validate against target policies before release.

A tightened policy can break a production app or flow without any deployment at all, so treat policy changes as operational changes with communication and testing.

Auditing should cover both administration and data access. Dataverse auditing records changes and access where it's enabled, with configurable retention, whilst Power Platform admin activity logs in Microsoft Purview capture environment lifecycle and setting changes. Use both alongside platform logs so an investigator can connect a pipeline approval to the identity that changed an environment.

## Who owns what

- **Platform team:** owns the shared automation version, platform organisation policies, runner images, and pipeline patterns; reviews template changes; supports onboarding.
- **Application team:** owns its repository, solutions, hooks, data definitions, environment values, tests, and release decisions; keeps hooks repeatable and avoids exporting personal data.
- **Security and governance team:** owns Conditional Access, administrative roles, DLP and environment group policy, audit access, and access reviews; sets the control baseline.
- **Release managers and approvers:** authorise changes for their targets, confirm evidence, and decide during incidents whether to fix forward, redeploy, or restore.

Version and pin shared templates, review updates, test them on representative applications, and roll them out deliberately. Onboarding covers repository and environment access, approved identities, and runbook training. Before offboarding, transfer ownership of flows, connections, scheduled work and alerts. Run them as the successor and check that support receives failures. Only then remove obsolete repository access, approver membership, application users, service accounts, connections, scheduled jobs, and stale environments or backups. Document deployment, recovery, rotation, and incident procedures, and revisit them after incidents.

## Alert on what changes risk

Monitor failed or unexpected production deployments, approval rejections or bypass attempts, workflow or environment setting changes, elevated identity permissions, secret expiry, policy changes, confirmed drift, and retention settings that remove packages too soon. Platform audit logs, deployment run history, environment comparison reports and Purview activity logs are evidence sources; route them where people review them.

> [!TIP]
> **Review a few meaningful signals.** Failed production deployments, approval bypasses,
> unexpected permission changes, confirmed drift and expiring credentials are more useful
> than a large dashboard nobody reads.

### When nothing fails but nothing arrives

For the [supplier app](release-story.md#monday-morning), compare approved suppliers with the references finance sends back. If an approved supplier has no reference after an hour, tell the duty operator. That's an example threshold: agree it with the service owner. Alert separately if the check itself stops reporting. No approvals over a weekend is quite different from a broken monitor.

The operator checks the last successful run, owner access, policy changes and the receiving system. Pause automatic replay if you can't tell whether a request was accepted. Once repaired, reconcile the backlog by supplier and follow one new record end to end. Record how many were affected, how long they waited and who agreed service was restored.

## Measure a few things

Useful measures include deployment frequency, lead time from merge to production, failed or reversed changes, time to restore service, approval waiting time, confirmed drift findings, secret age and expiry, unmanaged solutions, active warning suppressions and their age or justification, contributor onboarding time and help load, and whether recovery packages are still retained. Choose a small set, review trends, and avoid using them as individual performance targets.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Compare a deployed environment with its build](https://alm4dataverse.github.io/stable/usage/environment-analysis/) (**PREVIEW**) and [add checks around DEPLOY](https://alm4dataverse.github.io/stable/usage/deployment-assurance/) (**PREVIEW**, off by default). Either can miss things. Neither watches whether work is flowing between deployments.

## References and implementation resources

- [Data loss prevention policies](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) — connector and endpoint policy design and enforcement.
- [Manage Dataverse auditing](https://learn.microsoft.com/en-us/power-platform/admin/manage-dataverse-auditing) — enabling auditing, retention, and retrieving audit history.
- [View Power Platform admin logs in Microsoft Purview](https://learn.microsoft.com/en-us/power-platform/admin/activity-logging-auditing/activity-logs-power-platform-admin) — admin activity categories and Purview access.

## Related reading

- [Identities and access](deployment-identities.md): the access you're reviewing.
- [Recovery](recovery.md): what the alerts should lead to.
- [Solution layers](solution-layers.md#stop-unmanaged-changes-before-they-start): stop drift at the source.
