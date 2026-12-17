---
description: "Overview of Power Platform ALM security, governance and operations: trust boundaries, approach comparison, fit trade-offs and where to start."
---

# Power Platform ALM security, governance, and operations

A release pipeline holds credentials that can change production. The people who request and approve a release trust the pipeline to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool sitting inside it.

**Application lifecycle management (ALM) security** has two sides. One is securing the delivery supply chain: source control, reviewers, pipeline definitions, identities, secrets, runners and artefacts. The other is governing what the pipeline is allowed to change in Power Platform and Dataverse: environment access, application users, connector policies, audit settings, retention and cost. Operations is what connects them, by producing evidence that controls worked, spotting drift and giving people a repeatable response.

This page is the overview. It compares the main delivery approaches and sets out where each one fits. Platform security and administration documentation remains authoritative for product capabilities; the focus here is applying it to ALM. The practical detail lives in two focused chapters:

- [Power Platform release supply chain security](release-supply-chain.md) walks through trust boundaries in the release path and the controls for each one: least-privilege tokens and permissions, federation and narrow secret scoping, protecting the code and configuration that run with deployment rights, and runner and artefact integrity.
- [Power Platform ALM governance and operations](governance-and-operations.md) covers identities, environments and data; a multi-team operating model; and the alerts and evidence that keep operations observable and repeatable.

## How common approaches handle security and governance

### Manual export and import

Manual delivery has almost no pipeline supply chain to secure, because people export and import by hand. Governance then rests on environment roles, Conditional Access and manual discipline. Approvals are social or ticketed, files can be mishandled, and evidence ends up scattered. It might suit small or isolated environments that have no automation identity, but don't expect much separation of duties or traceability.

### Built-in Git integration

Built-in Git integration improves source governance through branches and pull requests. It doesn't create a deployment supply chain, deployment identity or approval gate, though. Whoever imports the solution still needs platform access and environment governance. It's a source-control layer, and it has to be paired with a governed release path.

### Power Platform Pipelines

Pipelines in Power Platform runs inside the platform and inherits its governance model. Administrators control the host, managed environments and environment groups, connector policies, and who can create or share pipelines. The admin deployment page shows deployments and approvals across hosts. Delegated deployment with a service principal or stage owner separates the requesting maker from the deploying identity, and approvals run through configured Power Automate flows or gated extensions.

The trade-offs here are platform boundaries rather than defects. Pipelines doesn't replace provider controls for source review, secret management or third-party supply chains, and it isn't designed for multi-solution, unmanaged target or cross-tenant delivery. Extensions add Power Automate flows and connections that you also need to own and monitor. Your organisation still owns Conditional Access, DLP content, backups, capacity and access reviews.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines give you the deepest control over the supply chain. You choose the runner model, token permissions, federation subjects, secret storage, action or task pinning, artefact handling and policy checks. They also expose the most surface to misconfiguration: a permissive token, an unpinned action, a long-lived secret or a shared runner can undermine otherwise sound Dataverse governance. They fit organisations with platform security expertise and a maintenance owner. They fit poorly when they're built once and then left unowned.

### Maintained frameworks and accelerators

Maintained frameworks and accelerators, including ALM4Dataverse, package conventions, stage handling and generated provider files so teams don't rebuild everything from scratch. That cuts down on bespoke automation, but it doesn't hand you governance on a plate. You still own environments, identities, approvals, credentials, provider configuration and recovery, and the shared automation becomes a dependency you review and update.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse works with the provider's security model rather than replacing it. Its generated workflows and pipelines encode a specific permission set, credential pattern and packaging approach. Tenant governance, provider settings and environment data remain yours.

The two focused chapters explain how that works in practice:

- [Release supply chain security](release-supply-chain.md#how-alm4dataverse-approaches-this) covers the declared workflow permissions, federated identities, scoped secrets and pinned automation built into the generated provider files.
- [Governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this) covers declarative security assignments, read-only environment analysis, the CLI operations that support governance, and the controls you still own.

Its limits matter just as much. ALM4Dataverse does not configure Conditional Access, DLP, environment groups, backups, branch policies, or Dataverse roles, and does not guarantee recovery. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub credentials](https://alm4dataverse.github.io/stable/config/github-secrets/), [Azure DevOps service connections](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/), [variable groups](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [security assignments](https://alm4dataverse.github.io/stable/setup/security-assignments/), and [updating and credential rotation](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access). Plan and runner limits are in [platform pricing and limits](https://alm4dataverse.github.io/latest/setup/platform-pricing-and-limits/).

</aside>

## Fit boundaries and trade-offs

So which approach fits? It depends on how much of the supply chain and platform governance you want the tool to own, and how much you're willing to build and maintain yourself.

| Approach | Governance built in | What you still own | Fit and limits |
| --- | --- | --- | --- |
| Manual export and import | Dataverse roles, auditing, DLP, backups | Approvals, artefact handling, evidence, repeatability | Small or isolated environments; weak traceability and separation of duties |
| Built-in Git integration | Source branches, commits, pull requests | Deployment identity, gates, supply-chain controls | Source governance only; needs a separate release path |
| Power Platform Pipelines | Managed environments, host administration, run history, delegated deployment, extension model | Source review, DLP content, Conditional Access, backups, extension flows, capacity | Good fit for maker-led single-solution delivery; limited multi-solution, unmanaged, and cross-tenant scenarios |
| Custom Azure DevOps or GitHub pipelines | Provider identity, environment, branch, secret, and approval primitives | Every supply-chain control and its ongoing maintenance | High control and flexibility; requires platform security ownership |
| ALM4Dataverse | Provider-native gates and permissions, WIF support, scoped secrets, pinned automation, security assignments, packaged scripts | Tenant governance, provider configuration, environment lifecycle, backups, hooks, and review of shared updates | Fit for Git-based, config-driven delivery; more components to operate than in-product pipelines |

Whichever approach you choose, start with a small baseline: strong authentication for administrators, dedicated environments and identities, federation or tightly scoped secrets, protected deployment branches, an environment approval for production, connector policies, auditing with retention, tested backups, and an owner for every pipeline. Review the baseline after incidents and at a regular cadence. Governance that's never tested tends to exist only on paper.

## References and custom-pipeline building blocks

The full grouped reference lists for each side of the boundary are in [release supply chain security](release-supply-chain.md#references-and-custom-pipeline-building-blocks) and [governance and operations](governance-and-operations.md#references-and-custom-pipeline-building-blocks). These are useful cross-cutting starting points:

- [Power Platform security overview](https://learn.microsoft.com/en-us/power-platform/admin/security/security-overview) — platform security model, environments, and administrative roles.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) — premium governance, security, and operational capabilities.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — host and target requirements, licensing, and limitations.
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [Security overview (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, and agents.
- [Business continuity and disaster recovery](https://learn.microsoft.com/en-us/power-platform/admin/business-continuity-disaster-recovery) — continuity and recovery planning.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse operational responsibilities.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — managed environment, provider, and alternative comparisons.

## Related reading

- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Power Platform custom pipeline lifecycle stages reference](lifecycle-stages-reference.md)
- [Power Platform custom pipeline security and reliability checklist](custom-pipeline-checklist.md)
- [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
