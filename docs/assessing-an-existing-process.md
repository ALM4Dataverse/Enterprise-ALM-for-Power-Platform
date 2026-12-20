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


Assess from evidence, not interviews. Guided setup's preview and the project
dashboard expose build identity tied to a commit, deployment history, approvers,
checker/validation reports and preview drift — trace one recent change through
`alm-config.psd1`, tags and records, and the weakest control announces itself.
Opting environments into scheduled comparison during setup
(`scheduledAnalysisEnvironments`) keeps that evidence current between assessments.
None of it assigns ownership or sequences fixes: that judgement stays with you,
against the controls in [principles](principles.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

Assessment needs evidence, and both providers already emit most of it: run history, approvals, artefact records and audit logs. In your own pipelines, make assessment a query, not an excavation — every run should record commit, artefact identity, checker results and approver in one place you can read back.

```yaml
# GitHub Actions — publish the evidence bundle with every build
      - uses: actions/upload-artifact@<full-commit-sha>
        with:
          name: release-evidence-${{ github.run_id }}
          path: |
            reports/
            build-manifest.json
```

```yaml
# Azure DevOps — the same bundle as a pipeline artefact
- publish: reports/
  artifact: release-evidence-$(Build.BuildId)
```

Be honest about the limit: neither provider can tell you whether a production change was *right*. They can only show who approved what, which artefact moved, and whether checks ran. Tracing one change end to end — logs, artefacts, approvals, then the target's actual state — is a reporting exercise you assemble yourself; there is no snippet that scores maturity for you.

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

