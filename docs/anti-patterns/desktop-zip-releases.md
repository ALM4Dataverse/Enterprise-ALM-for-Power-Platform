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

You don't have to fix everything at once. First stop emailing files: keep source in one repository, store released packages in one place with a named owner, and write down what went where. Then automate the build and deployment. The [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's primary enterprise route and turns shared source into numbered builds promoted by exact build identity; [source control and repository structure](../source-control.md) and [builds and artefacts](../build-and-artifacts.md) cover the underlying practices.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. EXPORT writes unpacked source to an application branch, BUILD packs a numbered package, and DEPLOY promotes that exact build identity rather than a hand-supplied zip. Packages and reports stay as provider artefacts, and on GitHub the archive attaches to a prerelease Release so a retained copy survives Actions expiry. Source and deployment tags record what was built and where it went; treat any import that bypasses the generated callers as an exception to reconcile, not a release path.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Azure Pipelines pipeline artefacts store build output and Microsoft Power Platform Build Tools packs and imports solutions; Azure Repos branch policies and environment approvals control who changes the deployment path. To match ALM4Dataverse, you would have to build and maintain generated build and deployment templates that produce a numbered build identity, verify artefact checksums before import, refuse ad hoc zip inputs from chat or desktop, record source and deployment tags that tie a package to an environment, define retention longer than the approval and recovery window, and reconcile any import that bypasses the pipeline against source and a new build. Checksum verification and exception handling are extensions you add; the provider tasks do not define your release contract.

### Custom GitHub Actions workflow

GitHub Actions artefacts store build output, GitHub Releases provide a more durable release asset, and branch protection or rulesets stop unauthorised changes to release tags; GitHub Actions for Microsoft Power Platform supplies packing and import actions. Actions artefacts expire, so to match ALM4Dataverse you would have to build and maintain generated workflows that attach the numbered archive to a prerelease Release, verify checksums and keep the commit SHA, run ID and checksums with the artefact, protect tags and branches so nobody attaches an unverified zip as a release, and handle approved manual-import exceptions by reconciling source and rebuilding. The durable-release and exception workflow is yours to design; the provider only supplies storage and deployment actions.

## References and implementation resources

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
