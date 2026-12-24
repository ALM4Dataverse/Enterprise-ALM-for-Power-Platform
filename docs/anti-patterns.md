---
description: "Ten common Power Platform ALM shortcuts, how to spot each one in your own process, what it costs you later and the first thing to fix, in one table."
---

# Anti-patterns

Nobody chooses these because they're careless. Each one is the quickest way through a busy afternoon, and the bill arrives later. [Trace one real change](principles.md#assess-what-you-have) through your process and see how many you meet.

| Shortcut | How to spot it | What it costs | Fix first |
| --- | --- | --- | --- |
| <span id="editing-production-directly"></span>**Editing production directly** | Makers have standing write access. Components have [unmanaged layers](solution-layers.md) nobody can explain. | Source no longer describes production. The next release hides the fix or removes it. | Remove standing access and make the [hotfix path](approvals-and-promotion.md#freezes-and-hotfixes) quicker than the shortcut. |
| <span id="desktop-zip-releases"></span>**Releasing a ZIP from somebody's desktop** | `CRM_v2_managed_FINAL.zip` in a chat message. | Nobody can review it, or say which one is in production. | Keep source in Git and [promote a numbered build](build-process.md). |
| <span id="unmanaged-customisations-downstream"></span>**Unmanaged solutions in test or production** | Unmanaged imports outside development. | Changes hide each other, and removals never happen. | [Convert to managed](solutions.md#moving-an-unmanaged-estate-to-managed) and block new unmanaged changes. |
| <span id="rebuilding-for-every-environment"></span>**Rebuilding for every environment** | An export or pack step in every stage. | Production gets a package nobody tested. | [Build once](build-process.md#what-every-build-must-guarantee) and supply target values at deployment. |
| <span id="target-values-and-secrets-in-git"></span>**Target values and secrets in Git** | Connection IDs, URLs or `.env` files in the history. | Deleting the line doesn't delete the secret. | Rotate it, then move values to [the environment](settings-and-secrets.md). |
| <span id="one-giant-solution-or-uncontrolled-splitting"></span>**One giant solution, or dozens nobody planned** | A label change redeploys everything, or a clean install fails on dependencies. | Slow imports in one case, circular dependencies in the other. | [Choose boundaries](solutions.md#one-solution-or-several) by ownership and release cadence. |
| <span id="broad-long-lived-pipeline-credentials"></span>**One powerful credential for everything** | The same service principal in every environment, or a personal account. | One leak reaches production, and the audit log can't say who acted. | [One identity per environment](deployment-identities.md#one-identity-per-environment), federated where you can. |
| <span id="approval-after-deployment-or-automatic-approval"></span>**Approval after the fact** | The gate runs after import, approves itself or shows only a green tick. | Nobody accepted the risk. They just recorded it. | Put the [approval](approvals-and-promotion.md#gates-that-match-the-risk) before the deployment and name the exact build. |
| <span id="treating-a-successful-import-as-a-working-release"></span>**Calling a successful import a release** | Users find out first. | [Monday morning](release-story.md#monday-morning). | Define what "working" means and [check it](testing-validation.md). |
| <span id="solutions-only-thinking"></span>**Forgetting everything outside the solution** | The import is clean and the app is broken. | Missing rows, unbound connections, absent roles. | List [everything the app needs](data-assets-hooks.md), with an owner and an order for each. |

Start with whichever one could hurt you most this month, not with the first row.

## Related reading

- [Principles and ownership](principles.md): the controls these replace.
- [The release that went wrong](release-story.md): a release with most of this right.
- [Governance and operations](governance-and-operations.md): keep them from coming back.
