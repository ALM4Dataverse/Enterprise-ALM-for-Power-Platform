---
description: "Why emailing solution zips between desktops loses review, version history and deployment evidence, and how a shared repository and pipeline replace it."
---

# Desktop zip releases

You export a solution from the maker portal, save the zip to your desktop, and drop it into Teams or an email. Someone with production access imports it, and the change is live. For a small app with one maker, that's the whole release process. It's also where the release stops being knowable.

I'm not saying the zip is bad. But nobody can review its contents, tell whether the test zip and production zip are the same package, or connect what's in production to an agreed change.

## Why teams fall into it

Export and import are built into the maker experience and work immediately. Setting up a repository, branch policies, a build and a deployment takes thought and help, so the zip route wins by default.

It survives through handovers too: a consultant builds the app in their own environment, exports a zip and sends it to an administrator. Nobody's being lazy; the shortest route from "done" to "live" is a file attachment. The team says it'll add source control and pipelines once things settle. They rarely settle.

## What it costs

The first cost is review. A packed zip hides structure in XML or archive entries, so nobody reads the diff. It can carry unmanaged customisations, the wrong publisher prefix, environment-specific values or a secret in a variable default. By the time that's discovered, it's in production.

Then version history. Soon a folder holds `CRM_v2_managed_FINAL.zip`, a colleague's copy under a different name and a file someone edited by hand. No one can say which is in test, which is in production, or what changed between them. When a defect turns up months later, there's no commit, linked work item or build identity to inspect.

Deployment leaves no reliable record either. Imports are done by whoever has access, with settings typed into the wizard, and steps in somebody's head get forgotten under pressure. When an auditor asks what's running in production and who approved it, the honest answer is a screenshot and a memory.

## How to spot it

- Solution zips live in chat, email, shared drives or people's desktops.
- Filenames contain dates, "final" or "v2", and people ask which one is latest.
- There's no shared repository holding the solution source, or the repository was updated from an export once and then forgotten.
- Imports are done by hand in the maker or admin portal with no pipeline run behind them.
- Nobody can produce the package that was promoted to production last month.

## How to fix it

Put the solution source in a shared repository and make changes arrive through reviewed pull requests. Have a pipeline build an immutable, numbered package from the reviewed commit, then promote that exact package through environments. Retain it and record which build reached each environment.

You don't have to fix everything at once. First stop emailing files: keep source in one repository, store released packages in one place with a named owner, and write down what went where. Then automate the build and deployment. [Source control and repository structure](../source-control.md), [builds and artefacts](../build-and-artifacts.md) and [approaches compared](../approaches.md) cover the options.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. EXPORT writes unpacked source to an application branch, BUILD packs a numbered package, and DEPLOY promotes that exact build identity rather than a hand-supplied zip. Packages and reports stay as provider artefacts, and on GitHub the archive attaches to a prerelease Release so a retained copy survives Actions expiry. Source and deployment tags record what was built and where it went; treat any import that bypasses the generated callers as an exception to reconcile, not a release path.

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Make deployment jobs accept only the build artefact, with checksums verified before import; don't add a stage or parameter that imports a zip from a chat message or desktop. If an emergency manual import is unavoidable, record the exception against the source commit, tag the commit, rebuild through the pipeline and reconcile the target so the next deployment doesn't conflict with the hand-imported change.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Deployment jobs should download only the workflow run's artefact, or the attached prerelease Release asset, and verify its checksums; don't accept a locally zipped file or attachment as release input. If an exception is approved, commit the source, build through the workflow, reconcile the target and record the exception in the release notes. Protect release tags and branches so nobody can attach an unverified zip as a release, and keep the commit SHA, run ID and checksums with the artefact.

## References and implementation resources

- [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions) and [import, update and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — context only: the manual portal export and import flow.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — context only: in-product source control as an alternative to Git-based delivery.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — context only: in-product stored artefacts and sequential managed promotion.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider build and deployment building blocks.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — ALM4Dataverse build identity, artefact retention and promotion.
- [Azure Pipelines artefacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts) and [GitHub Actions artefacts REST API](https://docs.github.com/en/rest/actions/artifacts) — storing packages for promotion and retention.
- [Managing releases in a repository](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) — durable release assets on GitHub.

## Related reading

- [Editing production directly](editing-production-directly.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Treating a successful import as a working release](successful-import-as-working-release.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform source control and repository structure](../source-control.md)
- [Power Platform builds, packages, and release artefacts](../build-and-artifacts.md)
- [Power Platform ALM approaches compared](../approaches.md)
