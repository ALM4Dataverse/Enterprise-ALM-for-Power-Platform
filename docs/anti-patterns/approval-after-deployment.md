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

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

    ALM4Dataverse uses the provider's native gates. On Azure DevOps, stages wait for configured approvals and checks, and setup creates an approvers team per target that you populate. On GitHub it uses environment protection in environment-approval mode. Where a plan lacks private-repository approvals, setup can generate manual gate-tag mode: each stage is dispatched with the same build identity and checks the previous gate passed. That enforces recorded order, not independent approval, and depends on restricting who can edit workflows and move tags. Name the exact build, because a blank selector chooses the latest successful build.

    ALM4Dataverse doesn't choose approvers, write approval reasons or create reviewers. Optional Environment Analysis (preview) gives a read-only comparison before deployment but doesn't gate DEPLOY. Your team still owns approver groups, branch protection, bypass prevention, change windows and the hotfix process; see [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Attach the approval check to the target deployment **environment** (or a pre-deployment gate) so the job doesn't start until approval is recorded, and bind the approval to the exact build or run ID whose artefact the job downloads. Don't add an approval step after import or ask for sign-off in chat.

    If a post-change verification is required, keep it as a separate verification step after the approved deployment and record the result; don't confuse verification with authorisation. Give approval permissions to an independent group, and restrict bypass and self-approval.

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Put required reviewers on the deployment job's **environment** so the job waits before it downloads secrets or imports anything. The reviewer sees the run and commit; the deployment must use that run's artefact. Don't put approval in a comment, issue or later workflow step that runs after production has changed.

    If your GitHub plan doesn't enforce environment reviewers, put a separate approval gate before the deploy job or use an external approval system, and record the approver against the run. Keep post-deployment smoke checks as verification evidence, not as the approval decision.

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
