---
description: "Operations, security and governance for enterprise Power Platform ALM: trust boundaries, supply-chain security, identity, environments and daily governance."
---

# Operations, security and governance

**What changed overnight?** People are still using the app, but nothing has reached the finance system since midnight. Start with the last confirmed delivery and the first missing one.

- **A deployment ran.** Match its build and target to the [approval record](approvals-and-promotion.md). Check for a partial import before retrying.
- **No deployment ran.** Check the [flow owner, connections and trigger](power-automate-cloud-flows.md), then look for a [policy or access change](governance-and-operations.md).
- **You can't account for the change.** Preserve the run and audit records, restrict further writes and trace the [release identity and automation](release-supply-chain.md).

Give the service desk an owner and a next update time. Restoring the trigger is only half the job: someone must account for the missing notifications.

## Secure the release supply chain

[Release supply chain security](release-supply-chain.md) covers the trust boundaries a change crosses from commit to Dataverse: least-privilege permissions, federation and short-lived credentials, protecting configuration and code, runner integrity, artefact provenance, and how ALM4Dataverse helps apply those controls.

## Govern and operate the platform

[Governance and operations](governance-and-operations.md) covers identity, environment and data governance, including managed environments, environment groups, data loss prevention policies, auditing and the multi-team operating model. It also covers monitoring and responding to risky changes: failed or unexpected production deployments, approval bypasses, permission changes, secret expiry, policy changes, confirmed drift and retention gaps.

## Keep AI-assisted delivery inside the controls

[AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md) covers how AI assistants, MCP endpoints and local helpers fit into reviewed source, approval, identity and evidence without becoming an unreviewed route around them. It explains the technical trust model, supply-chain and network limits, and why confirmation prompts do not replace scoped access or automatic checks.

The [security briefing](pro-code/security-with-ai-agents.md) explains the same problem for teams: confirmation fatigue, insecure identity defaults, supply-chain risk and what to do when people cannot assess every prompt.

## What good looks like day to day

- You have named owners for environments, identities, repositories, pipeline definitions and secret stores.
- Production changes come from reviewed source and an approved immutable build, not from a personal token or a manual edit.
- Developer and build identities can do their jobs without tenant-wide administrator rights, and credentials are federated or scoped per environment where possible.
- Logs and reports tell you what changed, who was asked to approve it and what deployed. Backup and restore steps have been rehearsed.
- Exceptions are documented, time-limited and reviewed. When a control fails, you can find out which one and why.

The ALM4Dataverse `alm4d` CLI covers identity, approval, environment, value and plan operations, and the **PREVIEW** project dashboard shows deployments and approvals. Optional COMPARE reports run read-only Environment Analysis as **PREVIEW** functionality that may be incomplete or incorrect. They do not run hooks or change the environment, and they report areas they cannot assess.

Guided setup and `alm-config.psd1` keep target values out of source. Azure DevOps uses `Environment-<name>` variable groups and a Power Platform service connection with workload identity federation or client secret according to the connection. GitHub uses environment variables, explicitly mapped stage secrets and OIDC or an application secret according to the generated workflow.

The framework records build identities, tags, deployment pointers and deployment reports. It does not choose your roles, approve changes, run restore drills, enforce every branch policy or manage environment lifecycle. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - script injection, least-privilege tokens and pinning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - identities, protected resources and pipeline security.
- [Power Platform admin center security and governance](https://learn.microsoft.com/en-us/power-platform/admin/security) - environment, identity and policy guidance.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) - platform-managed governance capabilities and licensing context.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse leaves to your team.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration and identity settings.
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md) - platform runner, approval, storage and plan-cost differences.

## Related reading

- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Securing the release supply chain](release-supply-chain.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
