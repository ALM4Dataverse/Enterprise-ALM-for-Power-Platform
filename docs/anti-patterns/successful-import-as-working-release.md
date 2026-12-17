---
description: "Why a green import and a success tag don't prove users can work with a release, and how post-deployment checks and acceptance close the gap."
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

    ALM4Dataverse can make validation part of BUILD. Optional Solution Checker analysis fails the build on findings at or above the threshold, and optional deployment validation imports or upgrades the package and runs hooks in a validation environment, failing the build if that goes wrong. Reports stay with the build artefacts, and preview Environment Analysis compares an environment with its deployed and proposed builds, reporting drift and impact. Technical completion is recorded after the whole sequence.

    None of that proves the process works. Solution Checker is static analysis, validation is not a reset, and Environment Analysis doesn't simulate deployment, gate DEPLOY or assess everything. ALM4Dataverse supplies no unit, UI or load tests and no UAT sign-off. You still decide acceptance criteria, write functional tests, manage test data, watch monitoring and decide what to do when verification fails; see [troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Follow `PowerPlatformImportSolution@2` with verification steps inside the deployment job: check installed solution versions, confirm connection references and environment variable values, activate processes or flows as required, publish customisations and run smoke tests with `PowerPlatformWhoAmi@2`, Playwright, Pester or API checks. Upload smoke-test evidence and fail the deployment if a critical check fails.

    A successful import only proves the package installed. Run a real user journey with representative roles against the target and check flow run history, connector responses and data. Treat verification evidence as part of the release, not a follow-up ticket.

=== "Custom GitHub Actions workflow"

    Follow `import-solution@v1` with verification steps in the same deployment job: check solution versions, connection references and environment variables, publish with `publish-solution@v1`, verify process/flow activation and run Playwright, Pester or API smoke checks. Upload result logs and fail on critical failures.

    Test with representative user accounts in the target, not only the deployment identity. Record the tested commit, environment, time and result in the environment deployment or workflow summary. Don't mark the release complete until the smoke checks pass.

## References and implementation resources

- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and observable recovery.
- [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async) — asynchronous import behaviour and timeouts.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) and [checker enforcement in managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-solution-checker) — static analysis and its limits.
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
