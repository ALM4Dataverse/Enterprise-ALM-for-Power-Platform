---
description: "Why a green import and a success tag don't prove users can work with a release, and how post-deployment checks and acceptance testing close the gap."
---

# Treating a successful import as a working release

The pipeline goes green, the solution imports cleanly, the success tag appears and the release is announced. Then the first user opens the app and the flow they need is off, or the connection points at a test SharePoint site, or a security role is missing. The import worked. The release didn't.

It's an easy mistake because import success is visible and binary. Everything else about a release is harder to see from a dashboard.

## Why teams fall into it

A green tick is reassuring. The import log says success, the pipeline finished, and everyone moves on. Import is long-running too: if the client times out or the runner is cancelled, Dataverse may still be importing while someone starts a retry. Pipeline view and environment state can diverge just when people are under pressure.

Other factors push the same way:

- Import proves the package was applied, not that users can complete their work. UAT elsewhere with different connections proves less than it seems.
- Post-deployment steps such as process activation, connection authorisation, environment values, ownership and data hooks can finish partially unnoticed.
- Smoke tests are manual, optional and first dropped when a release runs late.
- Nobody defined what "working" means, so the pipeline's record is the only criterion.

## What it costs

Users become your testers, usually at the worst time, and trust drops with every "it worked in test" conversation.

Recovery is harder when nobody checked. You may not know whether the environment is partway through a deployment, whether an import is still running, or whether a hook changed data before failing. Retrying blindly can overlap with the first operation or run a non-repeatable hook twice. Choosing between a forward fix, redeployment and environment restore without knowing what happened is guesswork.

There's an evidence gap too. If the record says only that the import succeeded, an auditor or incident reviewer can't tell what was verified, against which build, or by whom. Validation, testing and deployment success are different things, so a passing static check can't fill it.

## How to spot it

- A release is treated as finished the moment the pipeline goes green.
- There are no post-deployment checks, or they rely on someone remembering to run them.
- Nobody confirms installed solution versions, layers, connection references, environment values, process ownership or activation.
- Users routinely report problems that the release process should have caught.
- Timeouts trigger immediate retries without anyone checking solution history first.

## How to fix it

Keep three questions separate: will the package import or upgrade in a compatible environment, does the application behave as required, and did deployment automation finish? Give each its own evidence and owner.

Define acceptance criteria and what you'll check after deployment: installed versions and layers, connection references and environment values, process ownership and activation, data changes and key user journeys. Automate smoke checks where you can, run them after deployment, and record results next to the build identity. Watch monitoring and alerts. For long-running imports, wait for the job, use bounded timeouts and confirm the environment's state before retrying; hooks should be safe to repeat. If verification fails, choose recovery deliberately. See [testing and validation](../testing-validation.md) and [approvals and recovery](../approvals-recovery.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. BUILD can run optional Solution Checker analysis and fail on findings at or above the threshold, and optional deployment validation imports or upgrades the package and runs hooks in a validation environment. Reports remain with the build artefacts, while preview Environment Analysis compares an environment with its deployed and proposed builds and reports drift and impact. Deployment success is recorded only after the whole sequence completes, not merely after solution import. None of this proves user journeys work: Solution Checker is static analysis, validation isn't a reset, Environment Analysis doesn't simulate deployment, gate DEPLOY or assess everything, and ALM4Dataverse supplies no unit, UI or load tests and no UAT sign-off; see [troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Add verification steps inside the same deployment job after `PowerPlatformImportSolution@2`: check installed solution versions, confirm connection references and environment variable values, activate processes or flows and publish customisations with `PowerPlatformPublishCustomizations@2` as required, then run `PowerPlatformWhoAmi@2`, Playwright, Pester or API smoke checks with representative roles. Upload smoke-test evidence and fail the deployment when a critical check fails. A successful import only proves the package installed; run a real user journey against the target and check flow run history, connector responses and data, treating verification as part of the release rather than a follow-up ticket.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Add verification steps in the same deployment job after `import-solution@v1`: check installed solution versions, connection references and environment variables, publish with `publish-solution@v1`, verify process or flow activation and run Playwright, Pester or API smoke checks. Upload result logs and fail on critical failures. Test with representative user accounts in the target, not only the deployment identity, and record the tested commit, environment, time and result in the deployment record or workflow summary. Don't mark the release complete until the smoke checks pass.

## References and implementation resources

- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and observable recovery.
- [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async) — asynchronous import behaviour and timeouts.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) and [checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker) — static analysis and its limits.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — deployment, publishing and verification tasks and actions.
- [Playwright samples for Power Platform](https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview) and [CI/CD integration](https://learn.microsoft.com/power-platform/developer/playwright-samples/cicd) — UI test tooling.
- [Monitoring overview](https://learn.microsoft.com/en-us/power-platform/admin/monitoring/monitoring-overview) and [alerts](https://learn.microsoft.com/power-platform/admin/monitoring/alerts) — operational signals after release.
- [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — preview drift and impact reporting.

## Related reading

- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Editing production directly](editing-production-directly.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
