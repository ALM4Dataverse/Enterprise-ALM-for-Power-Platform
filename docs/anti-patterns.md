---
description: "The ten common Power Platform ALM anti-patterns that feel faster under pressure, what each one costs, how to spot it and where to start fixing it."
---

# Power Platform ALM anti-patterns

I've lost count of the Power Platform projects I've walked into and found the same handful of problems. A zip file on someone's desktop. A production environment only one person dares touch. A pipeline that looks disciplined until you notice it rebuilds everything per stage. The teams aren't careless. They're busy, under pressure, and the shortest path today usually wins.

That's what makes an anti-pattern sticky. It isn't a silly mistake; it's a reasonable-looking shortcut whose cost lands later, in a failed upgrade, an awkward audit question or a Friday night incident. By then it's a habit.

These pages describe the ten anti-patterns I see most often in Power Platform and Dynamics 365 application lifecycle management (ALM). Each explains what it looks like, why it's tempting, what it costs, how to spot and fix it, and links to ALM4Dataverse implementation guidance — the primary enterprise route this book uses, which encodes several of the fixes in its export, build, deployment and import flow. Where a custom Azure DevOps pipeline or custom GitHub Actions workflow is an alternative, the pages compare its native capability and what you would have to extend to match. Use them as a diagnostic, not a lecture.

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

The scan table is a starting point, not a scorecard. Be honest, then focus your first improvement on the weakest high-risk control rather than redesigning everything at once. [Principles and assessment](principles.md) helps you place the process on a maturity scale, [core principles](core-principles.md) explains the controls behind each question, and [approaches compared](approach-comparison.md) shows how the main approaches handle them.

For the detail behind each fix, start with [environments and solutions](environments-and-solutions.md), [source control](source-control.md), [builds and artefacts](build-and-artifacts.md), [deployment settings](deployment-settings.md), [testing and validation](testing-validation.md), [approvals and recovery](approvals-recovery.md) and [security and governance](security-governance.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline); for this page: ALM4Dataverse encodes several of the fixes above in its export, build, deployment and import flow. EXPORT writes reviewed source to an application branch, BUILD creates one numbered immutable package, DEPLOY promotes that build with target-specific settings and installs managed solutions by default, and IMPORT synchronises development from source. Optional Solution Checker, deployment validation and **PREVIEW** Environment Analysis add checks around promotion, and tags and release records preserve deployment history.

It's a framework, not a cure. It doesn't remove anyone's production access, design solution boundaries, clean up unmanaged layers, choose approvers, write your tests or guarantee recovery. Branch policies, backups, identity scoping, secret rotation, retention and hook safety remain the team's responsibility, as listed in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). Anti-patterns are mostly operating decisions, and no tool can make those for you.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book and encodes several of the fixes above in its configuration-driven delivery flow. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for preventing or exposing these anti-patterns, and what you would have to extend or build to match ALM4Dataverse. Both remain valid alternatives when you need a control ALM4Dataverse doesn't provide, but the pipeline mechanics and evidence become your team's engineering product.

### Custom Azure DevOps pipeline

Azure DevOps natively provides branch policies with build validation, linked work item requirements, restrictions on bypassing policies, environment approvals and checks, deployment history and run logs, service connections, variable groups, pipeline permissions, retention policies and audit logs. Power Platform Build Tools and the Power Platform CLI provide export, pack, check, import, upgrade, data and environment operations, so the building blocks for a controlled path to production exist in the provider.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform delivery layer that encodes the fixes: configuration-driven export, build and deployment workflows that make reviewed source the path to production; one numbered immutable package built once and promoted with target-specific settings; managed-solution deployment by default and a separate development synchronisation path; optional checker, deployment validation and drift comparison with honest limits; tags, pointers and release records that preserve deployment history; and checks that fail when the approved build identity, artefact version or required manual evidence is missing. To close the remaining anti-patterns you would also need a policy setup that keeps **Bypass policies** restricted to a small audited group, records who approved what in run and environment histories, keeps production access and approver choices out of automation's hands, and documents recovery, secret rotation and retention ownership.

### Custom GitHub Actions workflow

GitHub Actions natively provides rulesets, protected branches and required status checks, environment protection rules with required reviewers where the plan allows, CODEOWNERS, OIDC federation, scoped secrets, full-SHA action pinning, workflow run history, environment deployment history, audit logs, Releases and artefacts with retention controls. Power Platform Actions and the Power Platform CLI provide export, pack, check, import, upgrade, data and environment operations, so the building blocks for a controlled path to production exist on GitHub.

What you would have to build and maintain to match ALM4Dataverse is the Power Platform delivery layer that encodes the fixes: configuration-driven generated workflows where reviewed source is the path to production; one numbered immutable package built once and promoted with target-specific settings; managed-solution deployment by default and a separate development synchronisation path; optional checker, deployment validation and drift comparison with honest limits; and tags, release records and run evidence that preserve deployment history. To close the remaining anti-patterns you would also need approval gates that tie reviewers to a specific commit or workflow run rather than the latest push, no automation bypass on the protected default branch, honest handling where a GitHub plan cannot enforce required reviewers (recording stage order rather than claiming independent approval), separation of production access and approver choices from automation, and documented recovery, secret rotation and retention ownership.

## References and implementation resources

### Microsoft ALM and governance

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) — environments, solutions, source control, branching and automation.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — managed and unmanaged lifecycle and layering.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions) and [use segmented solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm) — solution boundaries and layering.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery planning.

### Git integration and provider automation

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — in-product source control and repository context.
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
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
