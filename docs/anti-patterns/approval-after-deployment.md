---
description: "Why approvals after deployment or automatic gates let production change without anyone accepting the risk, and how to put a real gate first."
---

# Approval after deployment or automatic approval

The pipeline deploys to production, then sends a message asking someone to approve it. Or the approval stage auto-approves because nobody wanted to block the release. Or the approver gets a link, sees a green tick and clicks approve without reading anything.

On paper there's a gate. In reality, production changed before anyone with authority considered it, or changed with nobody looking properly. A post-deployment approval is a notification with a tick box, not a control.

## Why teams fall into it

Often the gate was added late, maybe because an auditor asked for one. Notifying someone is easier than restructuring the pipeline so a protected stage waits before deploying.

Misunderstanding provider features does the rest. Azure DevOps has both pre-deployment and post-deployment approvals, and choosing the wrong one is easy. GitHub environment protection needs the right plan and configuration, and ALM4Dataverse stages can run automatically if no protection rules exist. Add busy approvers with no summary of what they're approving, plus a small team where the requester is also the approver and deployer, and you get a gate in name only. An email or Teams "reply approve" convention feels like approval, but it doesn't stop the deployment while people decide.

## What it costs

The direct cost is that production changes without an accountable person accepting the risk. If something goes wrong, nobody can say the release was reviewed against its evidence and the target's state. An approval recorded afterwards can't prevent harm; it just timestamps it.

Weak gates corrode too. When approvers see no build identity, change summary, test evidence or target information, they learn that clicking approve is the safe social choice. Approval history fills with names and timestamps but no reasons, which is poor evidence. And if an approver approves "the latest build from main", the build that deploys a minute later may not be the one they saw. Secrets available before the checkpoint make the protection cosmetic.

## How to spot it

- The approval task sits after the import or deployment task.
- Auto-approval is configured, or the approver group is empty.
- The same person requests, approves and deploys, or approvers can edit workflows, hooks and environment settings.
- Approval records show a name and timestamp but no build, target or reason.
- Approvals are always instant and nobody can remember the last rejection.

## How to fix it

Put the gate before deployment, on a protected environment or stage that holds the deployment credentials. Approvers should be separate from deployers and from anyone who can edit workflows, hooks, configuration or promotion records. Small teams can combine roles, but the control should be explicit.

Give approvers the exact build identity, target, changes since the last deployment, test results, known limitations and how recovery would work. Ask for a reason or linked change item with each decision. Restrict bypass paths through permissions, branch protection and environment rules, and review approval records periodically. For freezes and urgent fixes, define a compressed hotfix path in advance. The [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's primary enterprise route and uses the provider's native gates; [approvals and recovery](../approvals-recovery.md) and [core principles](../core-principles.md) set out the controls.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse uses the provider's native gates. On Azure DevOps, stages wait for configured approvals and checks, and setup creates an approvers team per target that you populate. On GitHub it uses environment protection in environment-approval mode. Where a plan lacks private-repository approvals, setup can generate manual gate-tag mode: each stage is dispatched with the same build identity and checks the previous gate passed. That enforces recorded order, not independent approval, and depends on restricting who can edit workflows and move tags. Name the exact build, because a blank selector chooses the latest successful build.

ALM4Dataverse doesn't choose approvers, write approval reasons or create reviewers. Optional Environment Analysis (preview) gives a read-only comparison before deployment but doesn't gate DEPLOY. Your team still owns approver groups, branch protection, bypass prevention, change windows and the hotfix process; see [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Azure Pipelines environments provide pre-deployment approvals and checks, and Azure Repos branch policies protect the path changes take. Microsoft Power Platform Build Tools tasks perform the deployment once the gate is satisfied. To match ALM4Dataverse, you would have to build and maintain the generated stage topology and per-target approver groups, bind each approval gate to the exact build identity and artefact the deployment consumes, prevent self-approval and permission bypass, and keep records that show who approved which build for which target. The native gate only enforces what your pipeline structure and permissions ask of it.

### Custom GitHub Actions workflow

GitHub environments provide required reviewers and protection rules on plans that support them, and branch protection or rulesets control who can change workflows and deployment branches. GitHub Actions for Microsoft Power Platform supplies the deployment actions. To match ALM4Dataverse, you would have to build and maintain generated workflow wiring and environment protection configuration, ensure the gate runs before secrets are available or anything is imported, bind approval to the exact run and artefact, and restrict bypass and workflow editing. Where the plan lacks private-repository environment approvals, you would also need to build and maintain a separate gate or manual tag-based ordering scheme that records who authorised the run, or integrate an external approval system; ALM4Dataverse generates a manual gate-tag mode for this case that enforces recorded order only.

## References and implementation resources

- [Azure Pipelines approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) — pre-deployment approvals, checks and locks.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — required reviewers and protection rules.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — review and build validation controls.
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — protecting workflows and deployment branches.
- [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) — approval options by plan.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what remains with your team.

## Related reading

- [Editing production directly](editing-production-directly.md)
- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Broad, long-lived pipeline credentials](broad-long-lived-credentials.md)
- [Power Platform ALM principles](../principles.md)
- [Core principles for trustworthy Power Platform delivery](../core-principles.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
