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

    ALM4Dataverse replaces the desktop handoff with generated provider pipelines. EXPORT writes unpacked source to an application branch, BUILD packs a numbered package with a manifest and dependency lock, and DEPLOY promotes that exact build identity into each target with environment-specific settings applied at deployment. Packages and reports are stored as provider artefacts, and on GitHub the archive attaches to a prerelease Release so a retained copy survives Actions expiry. Source and deployment tags record what was built and where it went.

    The framework doesn't remove your responsibilities. You still configure branch protection and reviewers, decide retention, check hooks and assets, and stop people importing zips around the pipeline. ALM4Dataverse is maintained by the team using it, not a managed service; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Make the build pipeline, not a person with a zip, produce every downstream package. Export or check out reviewed source, pack managed and unmanaged zips with `PowerPlatformPackSolution@2` or `pac solution pack`, compute checksums and publish them with `PublishPipelineArtifact`. Deployments download that build's artefact and use a rendered deployment settings file.

    Don't accept a zip attached to a chat message or copied from a desktop as deployment input. If an emergency manual import is unavoidable, record the exception, commit the source, rebuild through the pipeline and reconcile the target afterwards. Tag the source commit and retain the artefact.

=== "Custom GitHub Actions workflow"

    Make a workflow build every package from a reviewed commit with `pack-solution@v1` or `pac solution pack`, compute checksums and upload it as a workflow artefact or GitHub Release. Deploy jobs download that exact artefact and never accept a locally zipped file as release input.

    If an exception is approved, create a follow-up commit and build through the workflow, reconcile the target and record the exception in the release notes. Protect branches and release tags so no one can attach an unverified zip as a release; store provenance such as commit SHA, run ID and checksums with the artefact.

## References and implementation resources

- [Export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/export-solutions) and [import, update and export solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions) — the manual maker flow.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — in-product source control for makers.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) — stored artefacts and sequential managed promotion.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — provider build and deployment building blocks.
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
