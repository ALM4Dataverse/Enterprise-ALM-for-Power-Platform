---
description: "Decide what belongs in Git, choose one authoritative source for each Power Platform component, and protect the branches and files that reach production."
---

# Source control and reviews

Git records what you meant to build. It doesn't validate a package, resolve a production connection, enforce an approval or prove that anything was deployed. Three ways to be caught out:

- **Unreviewed changes.** A maker edits a shared environment after the release build. Git keeps the earlier commit while the environment moves on.
- **Mutable or unattached packages.** A team replaces a zip under the same name and version, or commits to a branch no pipeline watches.
- **Environment values in Git.** Connection IDs, URLs or test credentials are committed temporarily, then persist in history or reach the wrong environment.

## What belongs in Git

| Item | Store in Git? | Where it belongs and why |
| --- | --- | --- |
| Unpacked solution source, publisher, and metadata | Yes | Primary source for managed packages; review customisations, publisher, versions, and dependencies. |
| Source code for plug-ins, PCF controls, web resources, code apps | Yes | Commit source and dependency locks; keep compiled output out. |
| `alm-config.psd1` or equivalent pipeline configuration | Yes | Non-secret intent: solutions, branches, assets, hooks, build behaviour. See [ALM configuration](https://alm4dataverse.github.io/stable/config/alm-config/). |
| Configuration data definitions and filtered exports | Yes, deliberately | Small app-owned rows with natural keys and reviewable diffs; never customer data or broad dumps. |
| Hooks, templates, Bicep/Terraform modules, portal and SharePoint assets | Yes | Executable release content. Exclude Terraform state, plans, and site-specific values. |
| Shared automation, docs, CODEOWNERS, policy files | Yes | Reusable templates/actions and ownership rules; reference shared code by a reviewed version. |
| Tool versions and dependency locks | Yes | Pin Power Platform CLI (PAC CLI), modules, runtime, and packages for repeatable builds. |
| Secrets, certificates, tokens, passwords | No | Store in the CI platform's secret store or a managed vault, scoped to environments. |
| Connection IDs, target URLs, environment-specific values | Usually no | Definitions belong in source; target values are supplied at deployment. Review formats that serialise values before committing. |
| Build artefacts, `bin/`, `obj/`, `node_modules/`, logs, reports | No | Keep packages in the artefact store or release system; add `.gitignore` for generated output. |
| Terraform state, backups, deployment history, customer data | No | Use approved remote backends and platform backups. Git tags record identity, not recoverable data. |

Test each file with two questions: would a reviewer need the diff to approve the release, and is it safe for every target? If not, keep it in protected CI configuration or an environment. The [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/#what-never-goes-in-the-repository) applies this rule in ALM4Dataverse.

> [!WARNING]
> **Exported data is repository content.** Treat configuration data and asset exports as
> code: filter deliberately, review diffs, and never commit customer data, credentials or
> environment-specific values.

### Review the supplier app's tree

Here's what a reviewer sees for the [payment terms change](release-story.md):

| Path relative to the repository root | Who changes it? | Review decision |
| --- | --- | --- |
| `solutions/ContosoSuppliers/` | Maker through an export | Expect the new table, lookup and form change. Question unrelated forms. |
| `data/contoso_paymentterm/` | Finance data owner, through an export | Check the list is complete and each row has a stable key. |
| `migration/payment-terms.csv` | Developer, agreed with finance | Check how each old text value maps to a term. |
| `src/SupplierPlugin/` | Developer | Review the project, source and lockfile together. |
| `tests/SupplierPlugin/` | Change author and reviewer | Check that approving a supplier without a term is still refused. |
| `out/ContosoSuppliers.zip` | Build job | Retain as an artefact. Reject a checked-in replacement. |

## Unpacked source and packed solutions

A Dataverse solution is distributed as a compressed `.zip` file. Dataverse imports the zip, but it is poor for review because structure is buried in XML or archive entries. **Unpacking** decomposes the package into Git-tracked files; **packing** rebuilds it. Managed and unmanaged packaging determines whether the result is editable in a target.

| Layout | Typical files | Strengths and limits |
| --- | --- | --- |
| Classic XML layout | `Other/Solution.xml`, `Other/Customizations.xml`, component folders | Long established and common in existing repositories, including ALM4Dataverse's documented `solutions/<unique-name>/` layout. Diffs are verbose; canvas apps and modern flows are not represented as YAML. |
| YAML solution source format | `solutions/<UniqueName>/solution.yml` plus manifests, `publishers/<Publisher>/publisher.yml`, shared component folders | Used by native Dataverse Git integration and current CLI packing. Cleaner diffs, multiple solutions per root, canvas app `.msapp` files, and modern flows. Microsoft currently recommends it for new projects. |

Native Git integration always writes YAML and stores canvas app `.pa.yaml` source under the app's `Src` folder. See the [YAML format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format), the [SolutionPackager documentation](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool), and the [format comparison](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files). ALM4Dataverse's documented layout uses `Other/Solution.xml`; confirm format compatibility before pairing it with a YAML repository.

- **Treat `solutions/` as generated output.** In ALM4Dataverse, EXPORT recreates `solutions/` from development, so hand edits are lost on the next export. Review pull-request diffs, but customise in Dataverse or through build mappings.
- **Do not commit both managed and unmanaged packages.** Build managed packages from one source. Committing both invites drift and obscures what deployed. [Builds and release artefacts](build-process.md) covers packaging.
- **Increment solution versions deliberately.** Changed content needs a new version. EXPORT increments versions and BUILD guards content collisions; see [version increments](https://alm4dataverse.github.io/stable/usage/exporting-changes/#version-increments) and [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).
- **Handle binaries and canvas apps consciously.** Build assemblies and bundles from source where possible. Azure DevOps has an effective single-file Git limit around 17 MB, so large canvas apps or assemblies can fail; split components. With Git integration, publish canvas apps before committing and avoid hand-editing `.pa.yaml` when code components exist.

## One authoritative source per component

Several authoring tools are fine. Two independent copies of the same component aren't. For each component, ask:

1. **Where is this component authored?** If the maker portal is the productive authoring surface, that can be fine, provided changes reach the authoritative repository through a controlled export or pull request.
2. **Which copy is the source that the build reads?** Name it explicitly. A local agent-definition file, a solution source folder, a code project or a portal export is the candidate; the others are views, working drafts or generated output.
3. **What is generated, and from what?** Mark generated files and build output as machine-managed so reviewers know not to hand-edit them. Keep target values and secrets out of the authoritative source and supply them at deployment.
4. **Who reviews changes, and what route do they take to production?** One source and one release route. A parallel manual route is an exception with an owner and an exit, not a silent second path.

![Decision path for choosing one authoritative source per component, from authoring surface through generated output to reviewed source and one deployment route](assets/diagrams/source-authority-decision.svg)

*Figure 1. Pick one authoritative source per component. Generated files are machine-managed, target values live with the environment, and reviewed changes travel through one release route.*

### When two people change the same thing

A common failure is easy to picture. A maker changes a shared flow or form directly in a development portal. In parallel, a coding agent opens a pull request that changes the same component in Git. The pull request passes review because its diff looks reasonable. Then export or import runs, and one change overwrites or conflicts with the other. Nobody knows which version is in source, and the next environment gets whichever one won.

![Sequence showing a maker editing a portal, an agent opening a change in Git, the two versions conflicting or drifting, and the team resolving into one reviewed source and deployment path](assets/diagrams/source-conflict-sequence.svg)

*Figure 2. A maker edit and an agent pull request touching the same component create two candidate truths. Resolve the conflict in source and rebuild rather than choosing a winner in production.*

If both edits have happened, the component owner calls a pause. Save the maker's export and the agent's branch separately. Compare each with their last common version, agree the intended behaviour and reapply both changes in the chosen editor. Review the result, refresh development from the agreed source and ask the maker to reopen the form. A second export should show no unexplained difference.

## Repository layout

Repository structure determines who reviews a change, how independently an application releases, and how much automation is duplicated. Three patterns cover most Power Platform organisations.

**One repository per application.** Each app has its own repository for solution source, configuration, data, hooks and a few pipeline files; reusable logic lives in templates, actions or a shared repository. Reviews and permissions stay scoped and each app pins its automation version, but setup multiplies and cross-app changes need coordination.

**A monorepo containing several applications.** One repository holds multiple apps or solutions, often with path-filtered pipelines and shared policies. Discovery and atomic related changes improve, but branch state, pipelines and access control are coupled; a hotfix inherits every other app's branch state. Use path filters, path-scoped checks and clear ownership. A monorepo suits one team owning related solutions, not independent teams.

**A shared automation repository alongside app repositories.** The application repository holds app intent; the shared repository holds reusable templates, scripts, actions and pinned tooling, as in GitHub reusable workflows, Azure DevOps templates and ALM4Dataverse. Applications pin a branch, tag or commit, and shared changes need compatibility testing. Forks and imported copies are separate long-lived repositories; decide how to track upstream, review local changes and archive retired repositories.

![Repository topology showing versioned application and shared automation repositories connected to a CI platform, protected values, an artefact store, and Dataverse environments](assets/diagrams/repository-topology.svg)

*Figure 3. Repository topology separates application intent and shared automation from CI platform secrets, build artefacts, and runtime environment bindings.*

## Protect the path to production

Release branches need configured controls. Decide which branches may trigger deployment and who may merge into them. A common model uses feature branches for isolated work and a protected integration or production branch whose commits are reviewed and built.

| Control | GitHub | Azure DevOps |
| --- | --- | --- |
| Protect release branches | Rulesets or protected branches with required reviews and status checks | Branch policies for reviewers, linked work items, comment resolution, build validation |
| Require specialist review | CODEOWNERS with "Require review from Code Owners" | Automatic reviewers with path filters or required reviewer groups |
| Gate merges on validation | Required status checks; merge queue | Build validation and external status checks |
| Protect deployment credentials | Environment rules, reviewers where supported, branch/tag policies | Environment approvals and checks, exclusive locks, variable-group permissions |
| Restrict privileged automation | Rulesets, CODEOWNERS on workflows, explicit workflow permissions | Branch policies and path-scoped reviewers for pipelines and templates |
| Restrict tags and releases | Tag rulesets or protection where supported | Repository tag and pipeline permissions |

Workflow files and templates are privileged code because they execute hooks and use deployment identities. Require review for `.github/workflows`, shared actions, `pipelines/`, hooks and `alm-config.psd1` as strictly as for app code. Confirm who can approve deployments: approvals and required reviewers are plan-dependent. On private GitHub repositories, plans below Enterprise Cloud may provide environments without required-reviewer approvals; ALM4Dataverse's manual gate-tag mode records order, not independent approval. See [GitHub plan limitations](https://alm4dataverse.github.io/stable/setup/github-manual-setup/#github-licence-limitations).

![Release protection path from feature branch through pull-request checks and reviewers, protected branch, build once, then environment gate and deployment](assets/diagrams/review-and-protection-gates.svg)

*Figure 4. Source review protects merges; environment approvals and protection rules separately gate deployment. Privileged files need specialist review.*

### Who reviews the check itself?

A pull request changes both the notification plug-in and the workflow that tests it. The build is green. Did the tests pass, or did the change stop running them?

Have the platform team review the workflow diff, including filters, permissions and shared template references. Ask the application reviewer to confirm the expected test actually ran against this commit. Require fresh review after substantive changes. Keep the production credentials and the rules for using them outside the proposed workflow's control.

## Keep secrets out

- **Prefer workload identity federation or OIDC.** Federated credentials remove stored client secrets; where a secret is required, scope and rotate it on a schedule.
- **Separate identities by environment.** Use distinct application identities and users for production and non-production; don't reuse maker credentials in automation.
- **Treat fork pull requests as untrusted.** Don't expose secrets or deployment identities to workflows an untrusted PR can modify. Review environment reachability and service-connection authorisation.
- **Use platform safeguards.** Enable secret scanning and push protection, restrict who can change workflows, pipelines and tags, and pin third-party actions or tasks to reviewed versions.
- **Inspect exported content and plan for leaks.** Exported data, logs, hook output and Terraform plans can contain sensitive values. If a secret is committed, revoke or rotate it, remove it from use, and assess whether history rewriting is needed.

## Before you create a repository

1. **What is the unit of release?** One solution, several dependent solutions, or an app with data and infrastructure assets? Match repository boundaries to independent release and ownership.
2. **Who edits what, and where?** Do makers work in shared or isolated environments? Will source be committed by Git integration, pipeline EXPORT, or developer pull requests? These choices drive branch design.
3. **Which unpacked format will be used?** XML or YAML, and does every tool support it? Record the decision so solutions don't mix layouts accidentally.
4. **What must never be committed?** Secrets, environment values, build output, Terraform state, customer data and generated reports; add ignore rules and review habits.
5. **Who reviews privileged changes?** Name owners for solution source, pipeline configuration, workflow or pipeline files, hooks and shared automation.
6. **Which platform controls exist on the current plan?** Check branch protection, required reviewers, environments, runner minutes, storage retention and private repository limits.
7. **How will the repository survive a tooling change?** Keep standard Git history, documented identities and exportable packages so the team can change platforms or approaches without losing source.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[See the standard layout](https://alm4dataverse.github.io/stable/concepts/application-repository/). EXPORT recreates everything under `solutions/`, so keep hand-written projects elsewhere and [map their output in](https://alm4dataverse.github.io/stable/setup/component-mappings/).

[Export maker changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/) before you [import source into development](https://alm4dataverse.github.io/stable/usage/importing-changes/). Importing first can overwrite work nobody has captured.

[Generate the workflow and pipeline files, then protect their branches](https://alm4dataverse.github.io/stable/usage/branching-strategies/). Setup doesn't replace branch policies, rulesets or environment protection. Check them on the platform.

## References and implementation resources

- [Solution YAML source control format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) - folder structure and manifest files for Git integration and current packing tools.
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) - branch protection, required reviews, and status checks.
- [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) - reviewers, build validation, status checks, and merge policies.

## Related reading

- [Branching and promotion](branching-and-promotion-models.md): choose the branches these rules protect.
- [Builds and release artefacts](build-process.md): turn reviewed source into a package.
- [Many repositories](scaling-across-repositories.md): stop copying the pipeline.
