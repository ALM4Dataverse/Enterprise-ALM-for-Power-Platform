---
description: "The ten common Power Platform ALM anti-patterns that feel faster under pressure, what each one costs, how to spot it and where to start fixing it."
---

# Power Platform ALM anti-patterns

I've lost count of the Power Platform projects I've walked into and found the same handful of problems. A zip file on someone's desktop. A production environment only one person dares touch. A pipeline that looks disciplined until you notice it rebuilds everything per stage. The teams aren't careless. They're busy, under pressure, and the shortest path today usually wins.

That's what makes an anti-pattern sticky. It isn't a silly mistake; it's a reasonable-looking shortcut whose cost lands later, in a failed upgrade, an awkward audit question or a Friday night incident. By then it's a habit.

These pages describe the ten anti-patterns I see most often in Power Platform and Dynamics 365 ALM. Each explains what it looks like, why it's tempting, what it costs, how to spot and fix it, and opens implementation tabs for ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows. Use them as a diagnostic, not a lecture.

## The ten anti-patterns at a glance

| Anti-pattern | Why it appears | Main consequence |
| --- | --- | --- |
| [Editing production directly](anti-patterns/editing-production-directly.md) | An urgent fix and a maker with access | Production diverges from source; managed imports conflict with the edit |
| [Desktop zip releases](anti-patterns/desktop-zip-releases.md) | A maker exports a zip to whoever can import it | No review, unknown contents, lost versions, no record |
| [Rebuilding for every environment](anti-patterns/rebuilding-for-every-environment.md) | Each stage is treated as its own release | The package tested isn't the one deployed; the evidence chain breaks |
| [Target values in source or secrets in Git](anti-patterns/target-values-and-secrets-in-git.md) | Expedient early on | Credential exposure, wrong-environment deployments and painful rotation |
| [One giant solution or uncontrolled splitting](anti-patterns/giant-or-uncontrolled-solutions.md) | Nobody owns deployment boundaries | Slow, coupled releases, or dependency cycles and layering conflicts |
| [Unmanaged customisations downstream](anti-patterns/unmanaged-customizations-downstream.md) | A quick production change seems easier than a release | Upgrades conflict, drift grows and the source of truth blurs |
| [Broad, long-lived pipeline credentials](anti-patterns/broad-long-lived-credentials.md) | The shortest path through setup | One token can change many environments; rotation breaks everything |
| [Approval after deployment or automatic approval](anti-patterns/approval-after-deployment.md) | The gate was added late or misunderstood | Production changes without anyone accepting the risk |
| [Treating a successful import as a working release](anti-patterns/successful-import-as-working-release.md) | Automation reports success and everyone moves on | Users find the defect and test evidence is missing |
| [Solutions-only thinking](anti-patterns/solutions-only-thinking.md) | The solution is the visible unit, so everything else gets forgotten | Imports succeed but the app is broken by missing data, settings, identities or infrastructure |

The diagram contrasts the mechanics of these anti-patterns with a controlled flow. It doesn't claim every manual step is wrong; it shows where risk moves when review, target settings and evidence are built into the path.

![Comparison of rebuilding and handing off changes by hand versus reviewing source, building once, approving and promoting the same build with recorded evidence](assets/diagrams/principles-comparison.svg)

*Figure 1. Reviewing source, building once, approving and promoting the same build keeps the evidence that manual hand-offs lose.*

## What they have in common

They're usually missing controls, not missing tools. Each trades a future risk for a present convenience: access instead of approval, a rebuild instead of a retained artefact, a shared secret instead of a scoped identity, a green tick instead of verification. Most stay invisible until something goes wrong or someone asks for evidence.

They cluster too. Direct production edits lead to drift and unmanaged layers. Desktop zips make it impossible to prove what was tested. Broad credentials make manual shortcuts more dangerous. Solutions-only thinking hides all the pieces the solution never carried. Fixing one in isolation often disappoints, whilst fixing the weakest high-risk control first tends to unlock the next.

## Using these pages to assess an existing process

Pick an application that matters and trace one recent change from request to production. At each step, ask which anti-pattern shows up. Who could have edited production? Can you name the exact build that reached production? Where do connection IDs and secrets live? Who approved the change, and did they see the evidence first? How would you know it worked? Are downstream environments managed? What would a restore tonight actually involve?

The scan table is a starting point, not a scorecard. Be honest, then focus your first improvement on the weakest high-risk control rather than redesigning everything at once. [Principles and assessment](principles.md) helps you place the process on a maturity scale, [core principles](core-principles.md) explains the controls behind each question, and [approaches compared](approaches.md) shows how the main approaches handle them.

For the detail behind each fix, start with [environments and solutions](environments-and-solutions.md), [source control](source-control.md), [builds and artefacts](build-and-artifacts.md), [deployment settings](deployment-settings.md), [testing and validation](testing-validation.md), [approvals and recovery](approvals-recovery.md) and [security and governance](security-governance.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse encodes several fixes above in shared Azure DevOps and GitHub automation. EXPORT writes reviewed source to an application branch, BUILD creates a numbered immutable package, DEPLOY promotes that build with target-specific settings and installs managed solutions by default, and IMPORT synchronises development from source. Approvals use provider environment controls, tags and release records preserve deployment history, and optional Solution Checker, deployment validation and preview Environment Analysis add checks around promotion.

    It's a framework, not a cure. It doesn't remove anyone's production access, design solution boundaries, clean up unmanaged layers, choose approvers, write your tests or guarantee recovery. Branch policies, backups, identity scoping, secret rotation, retention and hook safety remain the team's responsibility, as listed in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). Anti-patterns are mostly operating decisions, and no tool can make those for you.

=== "Custom Azure DevOps pipeline"

    - Protect the main branch with Azure Repos branch policies: minimum reviewers, linked work items and a required **Build validation** pipeline. Restrict **Bypass policies** to a small, audited group.
    - Put production behind a deployment job targeting an Azure Pipelines **environment** with an approval check and an exclusive lock. Give each target its own Power Platform service connection and variable group so the deployment job cannot select the wrong environment by accident.
    - Authorise service connections and variable groups per pipeline, keep secrets in Key Vault-linked variable groups, and review changes to YAML and templates as carefully as application code.
    - Make an Azure Pipelines check or a script step fail when the approved build identity, artefact version or required manual evidence is missing. Record who approved what in the run and environment histories.

=== "Custom GitHub Actions workflow"

    - Protect the default branch with a GitHub **ruleset** or branch protection: pull requests, required reviews, CODEOWNERS for pipeline files and required status checks. Block direct pushes and do not give automation a bypass.
    - Define `test` and `production` GitHub **environments** with required reviewers and deployment branch policies. Scope environment secrets to them and grant workflows least privilege in a top-level `permissions:` block.
    - Pin third-party actions to full commit SHAs, lock deployment jobs with a `concurrency` group, and require a specific commit or workflow run to be approved rather than approving the latest push.
    - Use a dedicated Entra application per environment. Microsoft's Power Platform Actions authenticate with an application ID and client secret; store that secret only as an environment secret and rotate it on a schedule. Where you need federation, run `pac` CLI steps with OpenID Connect instead of a stored secret.

## References and implementation resources

### Microsoft ALM and governance

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, branching and automation.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — managed and unmanaged lifecycle and layering.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) and [use segmented solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) — solution boundaries and layering.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery planning.

### Pipelines, Git integration and provider automation

- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — in-product deployment and source control options.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider automation building blocks.

### Security, approvals and source protection

- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — identity, protected resources and gates.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — tokens, pinning and reviewers.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — review and merge controls.

### ALM4Dataverse

- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — what the framework leaves to your team.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — build identity, target settings and promotion.

## Related reading

- [Power Platform ALM principles and assessment](principles.md)
- [Core principles for trustworthy Power Platform delivery](core-principles.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
