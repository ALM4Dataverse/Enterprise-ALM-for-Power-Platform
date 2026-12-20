---
description: "Assess an existing Power Platform ALM process: trace one change, find the weakest control, place maturity honestly, and sequence the first fixes."
---

# Assessing an existing Power Platform ALM process

You can't improve a delivery process you haven't actually seen. Interviews produce the process as described; tracing one real change produces the process as it happens — who touched what, which steps were manual or skipped under pressure, and what evidence survived. Assessment starts there: pick one application that matters and one recent change that reached production, and follow it from request to release.

Judge evidence, not intentions. A team that says "we always build once" while production runs last month's zip has an ad hoc process with confident narration. The questions in this chapter are written to be answerable from artefacts — commits, build records, deployment history, approvals — rather than from memory. Where the evidence isn't there, that absence is itself the finding.

The output is deliberately small: a maturity placement, the weakest control that carries real risk, and a short staged sequence that fixes that control before the next. [Principles, ownership and assessment for trustworthy delivery](principles.md) sets out the controls you're assessing against; [anti-patterns](anti-patterns.md) names the failure shapes you'll probably recognise along the way.

## Assessing an existing process

<span id="assessing-an-existing-process"></span>

Pick one application that matters and trace one recent change from request to production. Record who performed each stage, what evidence it left and how the team would know if it went wrong, then place the process on a maturity scale.

| Level | Characteristics | Typical risk | Next step |
| --- | --- | --- | --- |
| Ad hoc | Changes go straight to environments; steps live in people's heads | High; surprises are normal | Separate development from production and share solution source |
| Repeatable | A documented path exists, but checks, settings and evidence are partly manual | Medium; outcomes vary under pressure | Automate packaging and target settings; require pull requests |
| Controlled | Builds are immutable, promotions use approvals, identities are scoped and validation is required | Lower; failures are usually caught before production | Add post-deployment verification, drift comparison and recovery tests |
| Measured and improving | Lead time, failure rate, recovery tests and drift are tracked and reviewed | Managed; risk is understood and reduced | Use metrics to simplify gates and fix root causes |

Questions that reveal the real state of a process:

- Can you name the exact source commit behind the production build without relying on memory?
- Could you rebuild a development environment from source today, and where do production secrets live?
- Who can deploy to production, who can approve, and are those different people?
- If deployment fails halfway, is there an idempotent retry path and a tested recovery decision?
- How do you know production matches the approved build, and who owns retention?

Focus the first improvement on the weakest control point that carries real risk: source control before approval matrices, and immutable builds and target settings before more documentation. A staged plan is usually more durable than a redesign.

| Horizon | Focus | Evidence of progress |
| --- | --- | --- |
| First 30 days | Separate development from production, create a custom publisher, put source in a shared repository, limit production write access | One reviewed change reached test from source; production changes only through deployment |
| Days 31 to 60 | Build a numbered package from a commit, move target settings and secrets to CI, add static checks, require validation before merge | The same build identity reached test and production; a target value changed without editing source |
| Days 61 to 90 | Add human approval on a protected production environment, post-deployment checks, drift comparison, recovery tests and retention | A simulated failure was recovered or forward-fixed; the team can show who approved what |

The order can change with risk and licensing; address your biggest risk first and extend the plan as the team matures.

![Release learning loop from change request and reviewed source commit through a numbered build, checks and approval, deployment, verification, evidence and improvement](assets/diagrams/release-learning-loop.svg)

*Figure 1. The release learning loop: evidence from each release should improve the controls for the next one.*

These principles are a direction, not a free lunch. Smaller boundaries increase dependency coordination, managed-only environments can feel slower than direct edits, and mandatory reviewers become a ritual when review information is poor. Reproducibility has limits because hosted runners, platform releases and external services change independently, and logs or artefacts may contain sensitive details. They don't replace testing either: a managed solution can deploy perfectly and still break a business process. [Testing and validation](testing-validation.md) turns these control points into checks.

> [!TIP]
> **Adopt in small steps.** Fix the weakest high-risk control first, add automation and gates only as the team can operate them, and review the release loop after each significant incident.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse gives an assessment something to inspect: build tags and manifests name the exact source behind a package, deployment records show which build reached which target under whose approval, Solution Checker reports and **PREVIEW** Environment Analysis expose drift, and the `alm4d` CLI validates configuration and plans operations before they run. Trace a change through those records and the gaps announce themselves — a target deployed from a branch tip rather than the built artefact, values that exist only in a variable group nobody reviews, a promotion with no approval record. The tooling supplies evidence; the judgement about risk, sequencing and what to fix first stays yours, and no report makes an unowned control owned.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on the evidence they natively produce for an assessment, and what you would build to make the same trace possible.

### Custom Azure DevOps pipeline

Azure DevOps natively retains pipeline run history, deployment records, approvals, branch-policy compliance and audit logs, and Power Platform Build Tools runs appear in that history. Tracing one change is possible today — but assembling it means correlating pipeline definitions, variable groups, service connections and manual steps by hand, because nothing ties the build identity to target settings and approvals in one record. To match the baseline you'd build and maintain that evidence chain: consistent build numbering and manifests, retained checker and validation reports, and deployment records that name the exact artefact, settings version and approver.

### Custom GitHub Actions workflow

GitHub Actions natively retains workflow runs, artefacts and Releases, environment deployment history and audit logs where the plan allows. The same correlation work applies: evidence exists, but scattered across workflows, environments and manual procedures, with plan-dependent gaps where required reviewers aren't enforceable. Matching the baseline means building the joined-up record yourself — immutable build identity from commit to target, settings and approval evidence per deployment, and a drift check you can run during the assessment rather than reconstruct afterwards.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - scope of ALM and its core disciplines.
- [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - solution lifecycle, validation and rollback planning.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - the approval, protection and evidence controls an assessment will look for.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - the control points and evidence the primary route produces.

## Related reading

- [Principles, ownership and assessment for trustworthy delivery](principles.md)
- [Power Platform ALM anti-patterns](anti-patterns.md)
- [Choosing an approach](choosing-an-approach.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

