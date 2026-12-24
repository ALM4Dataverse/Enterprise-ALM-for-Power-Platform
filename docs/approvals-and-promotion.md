---
description: "Promote one Power Platform build through each environment with approvals that mean something, a sustainable cadence and a hotfix path nobody has to bypass."
---

# Approvals and promotion

Every deployment changes an environment people depend on, so you need two clear answers before it runs: *Should this change reach this environment?* and *Is the package that arrives the same package that was reviewed?* Approval answers the first and promotion answers the second.

## Promote one build

The central rule is **build once, deploy the same artefact to every target**. The build creates an immutable package from a specific commit. Each environment receives that package with target-specific values supplied at deployment time.

| Element | Carried by the artefact | Supplied per target at deployment |
| --- | --- | --- |
| Solutions and components | Managed or unmanaged solution files | Installed solution state determines import or upgrade behaviour |
| Scripts, hooks, assets | Included in the package | Secrets and target values hooks read at runtime |
| Configuration data | Definitions packaged with the release | Connections, owners, and settings applied to the target |
| Connection references and variables | Schema names and solution defaults | Target connection IDs and environment-variable values |
| Build identity | Version, source commit, run ID, and provenance | Not changed after the build |

Rebuilding between environments breaks the link between an approval and its content. A fresh dependency, tool download, configuration file, or commit can change what reaches production. Promotion works best when the approver sees an exact build identity and the pipeline deploys only that identity, not "the latest build from the branch".

## Gates that match the risk

A gate is useful when it blocks a specific failure and leaves evidence. Different gate types answer different questions.

| Control | Question it answers | What it does not prove |
| --- | --- | --- |
| Build and quality checks | Did the package build and pass configured checks? | Safety for a target or user acceptance |
| Environment checks | Are prerequisites present, such as access, app versions, or policy? | That configuration produces intended behaviour |
| Manual approval | Does an accountable person accept this exact change in this target? | That the import will succeed |
| Exclusive lock | Could two deployments modify the environment at once? | That an earlier timed-out import stopped |
| Change freeze or window | Is this a permitted time to change the environment? | That the deployment is technically ready |

Keep **approval** and **technical success** distinct: approval records human judgement about risk; a technical result records what automation observed.

### Separate approval from deployment

**Separation of duties** means the approver isn't also the only person able to alter the workflow, hooks, credentials, or promotion records. Small teams may hold both roles, but the control should be explicit:

- Approvers review the exact build identity, target, changes since the last deployment, and known limitations.
- The deployment identity can deploy without rewriting its own approval rules or workflow definition.
- Editing hooks, pipeline definitions, or environment settings requires review by someone other than the author where risk warrants it.
- Emergency access is documented, time-bound, and reviewed afterward.

### What I'd put in the approval request

> **Supplier onboarding, production, build 184 replacing 171.** Changes since 171 reviewed; list attached. Package digest matches the protected build record. Build 179 was rejected because 23 suppliers had no mapped term. The repeat with 184 reconciles all 412: 343 Net 30, 46 Net 60 and 23 end of month. The approval limit was raised to £25,000 directly in production; the stored value said £10,000 and has been corrected. The finance connection has only been tested in test. The service owner will follow the first production supplier into finance.

The last two sentences matter most. They tell the approver what nobody has proved yet and who will check it. Link the change, evidence and exact build. If a later candidate replaces 184, ask again. An approval of “the next successful build” leaves the most important decision to chance.

![Sequence showing a reviewed change built once, tested, evaluated by a promotion gate, then deployed to production with outcome and evidence recorded](assets/diagrams/approval-sequence.svg)

*Figure 1. Approval releases a named build to a named environment. The deployment record captures what happened afterward, including failure.*

## Choose a cadence you can sustain

Release cadence is how often changes reach an environment, especially production. There's no universally correct rhythm, and copying another team's fortnightly train won't make your releases safer. Work out what your constraints actually are:

- **Change volume and risk.** A small internal app with one team may carry continuous small releases. A finance or case-management platform with many integrations, data migrations and regulatory checks may need more structured windows.
- **Test and acceptance capacity.** UAT and business sign-off are often the bottleneck, not deployment. A cadence the testers can't absorb becomes a backlog of half-tested builds.
- **Support and recovery capacity.** Releases need people available to watch them, answer questions and fix problems. Deploying late on a Friday because the pipeline finished is a scheduling decision, not a delivery outcome.
- **Environment availability.** Shared test and UAT environments, validation targets and desktop test machines impose limits. Serialise shared use or give streams separate targets.
- **Platform and dependency timing.** Microsoft service updates, connector and platform changes, Azure resources, third-party services and Dynamics 365 apps may change outside your release. Monitor platform release plans and test major updates in a non-production environment before they reach production.
- **Team workflow.** Trunk-based development with short-lived branches favours frequent small releases. Feature branches with isolated environments can integrate on a regular cadence; the longer branches live, the more integration and testing a train has to absorb.

Whatever you choose, make it predictable and write it down: when work must be ready, when the test window closes, when approvals are needed and who can call an off-cycle release. Predictability matters more than frequency.

### Release trains

A release train groups changes into a scheduled release: work that misses the cutoff waits for the next train. It fits teams that benefit from batching — shared UAT cycles, coordinated business communications, several dependent apps releasing together, or controlled change windows — or where the cost of frequent production change outweighs the cost of waiting.

1. **Admission.** Changes join the train only when they meet the entry criteria: reviewed source, a passing build, required tests, environment-specific settings and deployment evidence. Don't let unreviewed or untested changes ride along because the train leaves tomorrow.
2. **Cutoff and freeze.** At the cutoff, the candidate build is fixed. Changes after that are either excluded or handled as a documented exception with a new build and re-test. The train deploys one identified build, not whatever happens to be on a branch.
3. **Integration and acceptance.** Run the candidate through validation, test and UAT in the target-like environments. Check shared dependencies, data migrations, feature flag states and operational readiness alongside functional tests.
4. **Go/no-go.** Review evidence, known defects, rollback or forward-fix plans, support cover and communications. If it isn't ready, delaying the train or dropping a change is cheaper than a risky release.
5. **Deploy and observe.** Deploy the approved build with the same target settings and env-specific configuration used in rehearsal, then watch smoke tests, monitoring and support channels during a defined hypercare period.
6. **Close the loop.** Record what shipped, what was deferred, any exceptions and lessons for the next train. Update release notes and notify users.

Release trains can hide risk if they become too large: six months of changes is hard to test, hard to roll back and likely to be postponed as a whole. Keep batches small, open the train often enough that waiting isn't painful, and keep an explicit emergency path for hotfixes.

## Freezes and hotfixes

A **release freeze** or **change window** limits when changes may reach an environment, such as during a financial close. A calendar note doesn't enforce it. Enforce it through who may approve and deploy, scheduled controls, or a documented emergency process.

A **hotfix path** should be a faster version of the same controlled path. Fix on a short-lived branch, build one immutable package, run the minimum agreed checks, obtain expedited approval, promote that package through the compressed chain, and merge the fix back. Rebuilding or importing outside this controlled path loses the identity, evidence, and repeatability of the normal path.

A finance freeze is only as good as the least restricted route into production. Test it with a scheduled release and an ordinary manual dispatch from different repositories. Both should stop. Check that the expedited path still requires a named approver and records the exception. See [Many repositories](scaling-across-repositories.md).

## A finished deployment isn't a successful one

Power Platform imports are long-running server operations. A client timeout, runner cancellation, or closed browser doesn't establish that Dataverse stopped importing. That gap between the pipeline's view and the environment's state is where many retry incidents begin.

| Failure signal | Possible true state | Safe next step |
| --- | --- | --- |
| Import step times out | Import, upgrade, or hook may still be running | Inspect solution history and active operations before retrying |
| Pending upgrade or holding solution exists | Earlier staging or upgrade did not complete | Resolve the pending state deliberately; applying or removing it can affect data |
| Later solution fails after an earlier one succeeded | Environment is partway through the release | Identify completed solutions, hooks, and data changes first |
| Hook fails | Hook may have changed data first | Inspect its effects and make it safe to repeat |
| Runner cancelled while a newer run starts | Operations may overlap on one environment | Confirm the first operation ended and serialise deployments |
| Deployment succeeds, application fails | Automation completed but behaviour is wrong | Treat as a failed change; verify, then fix forward or restore |

Two properties make retries safer. **Idempotency** means repeating an operation doesn't duplicate records or corrupt data. **Clear ownership** means one person or role decides whether to retry, fix forward, or restore. Hooks that notify or change external systems deserve care because retries rerun them.

After deployment, verify installed solution versions, connection references, environment values, process ownership and activation, data changes, integrations, and key user journeys. A successful tag records that automation finished, not that the release is acceptable. When the state is wrong, [Recovery](recovery.md) sets out the options.

### When two repositories deploy to one environment

If two repositories deploy into the same environment, try starting both releases together in test. Can they both write? Give the teams a shared lock or a single deployment queue for that target. A lock scoped to one repository can't protect it from the other. See [Many repositories](scaling-across-repositories.md).

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Deploy a chosen build to the next environment](https://alm4dataverse.github.io/stable/usage/deploying/). Always name the build; "latest" can change between approval and deployment. Where your plan can't enforce reviewers, manual ordering records a sequence, not an independent approval.

[Pick a numbered build and promote it](https://alm4dataverse.github.io/stable/usage/deploying/). It doesn't run a release calendar: cutoffs, admission and hypercare live in your schedules and approvals.

## References and implementation resources

- [Define approvals and checks (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) — approvals, checks, gates, deployment targets, and permissions.
- [GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — protection rules, required reviewers, wait timers, branch or tag policies, and setup prerequisites.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and rollback planning.

## Related reading

- [Recovery](recovery.md): when the answer after deployment is no.
- [Feature flags](feature-flags.md): deploy before the business is ready.
- [Testing](testing-validation.md): the evidence an approver needs.
