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

Give approvers the exact build identity, target, changes since the last deployment, test results, known limitations and how recovery would work. Ask for a reason or linked change item with each decision. Restrict bypass paths through permissions, branch protection and environment rules, and review approval records periodically. For freezes and urgent fixes, define a compressed hotfix path in advance. [Approvals and recovery](../approvals-recovery.md) and [core principles](../core-principles.md) set out the controls.

## How common approaches handle this

| Approach | What it gives you | What it leaves with you |
| --- | --- | --- |
| Manual export and import | Approvals in tickets, email or chat | Nothing enforces them; the importer prepared the package; weak evidence |
| Dataverse Git integration | Pull request review for source changes | Source review isn't production approval; merging doesn't deploy |
| Power Platform Pipelines | Stage ordering and optional delegated deployments with approvals through flows or extensions | No universal approval by default; extensions vary by host and region |
| Custom Azure DevOps or GitHub pipelines | Pre-deployment approvals, checks, locks and environment protection | You configure who approves what and keep bypass paths closed |
| Other accelerators and scripts | Varies by product | Check where the gate sits and whether it can be bypassed |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse uses the provider's native gates. On Azure DevOps, stages wait for configured approvals and checks, and setup creates an approvers team per target that you populate. On GitHub it uses environment protection in environment-approval mode. Where a plan lacks private-repository approvals, setup can generate manual gate-tag mode: each stage is dispatched with the same build identity and checks the previous gate passed. That enforces recorded order, not independent approval, and depends on restricting who can edit workflows and move tags. Name the exact build, because a blank selector chooses the latest successful build.

The limits matter. ALM4Dataverse doesn't choose approvers, write approval reasons or create reviewers. Optional Environment Analysis (preview) gives a read-only comparison before deployment but doesn't gate DEPLOY. Your team still owns approver groups, branch protection, bypass prevention, change windows and the hotfix process; see [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

- [Azure Pipelines approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) — pre-deployment approvals, checks and locks.
- [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — required reviewers and protection rules.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) — review and build validation controls.
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — protecting workflows and deployment branches.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment identities and approval separation in Pipelines.
- [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) — approval options by plan.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what remains with your team.

## Related reading

- [Editing production directly](editing-production-directly.md)
- [Unmanaged customizations downstream](unmanaged-customizations-downstream.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Broad, long-lived pipeline credentials](broad-long-lived-credentials.md)
- [Power Platform ALM principles](../principles.md)
- [Core principles for trustworthy Power Platform delivery](../core-principles.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
