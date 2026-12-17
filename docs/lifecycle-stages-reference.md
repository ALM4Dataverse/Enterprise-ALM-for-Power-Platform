---
description: "Map every stage of a custom Power Platform pipeline to official Microsoft tools, PAC CLI commands, APIs, provider tasks, actions and common pitfalls."
---

# Power Platform custom pipeline lifecycle stages reference

Running a custom pipeline means assembling the lifecycle yourself, stage by stage. This page splits that work into ten stages. For each one you'll find the official building blocks you can assemble, what your pipeline code and process must implement, and the common ways teams trip up. The stage links lead to the chapter covering that area in depth; the full annotated [references list](custom-pipeline-references.md) explains every source.

Before you dive in, one caveat: this table is a reference map, not a starting scope. Each stage links to a guide that explains the trade-offs. Use it to choose official building blocks and identify what your own pipeline code has to implement, then start with the smallest loop in the [minimum-viable blueprint](custom-pipeline-reference.md#a-minimum-viable-custom-pipeline-blueprint).

## The lifecycle stages and their official building blocks

> [!NOTE]
> **The table is a reference map, not a starting scope.** Each stage links to a guide that
> explains the trade-offs; use the map to choose official building blocks and identify what
> your own pipeline code must implement.

### Source, review, build and validation

| Stage and guide | Official building blocks | What you implement | Common pitfalls |
| --- | --- | --- | --- |
| **Source and export**<br/>[Source control and repository structure](source-control.md), [Builds and artefacts](build-and-artifacts.md) | [pac solution export, clone, unpack, pack and version](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [pac auth](https://learn.microsoft.com/power-platform/developer/cli/reference/auth); [Export solutions](https://learn.microsoft.com/power-apps/maker/data-platform/export-solutions); [Work with solutions using the Dataverse SDK](https://learn.microsoft.com/power-platform/alm/solution-api); [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool); [Source control with solution files](https://learn.microsoft.com/power-platform/alm/use-source-control-solution-files) | Export identity, solution ordering, unpacked layout, version policy, commit or pull-request path, exclusion rules, and a change manifest | Exporting every uncommitted maker change; concurrent makers overwriting each other; packed and unpacked sources diverging; colliding solution versions; environment-specific values committed to Git |
| **Branch and pull request**<br/>[Source control and repository structure](source-control.md), [Principles and best practices](principles.md) | [Azure Repos branch policies](https://learn.microsoft.com/azure/devops/repos/git/branch-policies); [Azure Repos branch permissions](https://learn.microsoft.com/azure/devops/repos/git/branch-permissions); [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches); [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets); [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows); [Azure Pipelines conditions](https://learn.microsoft.com/azure/devops/pipelines/process/conditions) | Branch-to-environment mapping, reviewers and code owners, pull-request validation versus post-merge build, merge strategy for generated source, export conflict handling, and documented bypass for automation and hotfixes | Pipeline identities bypassing branch policies; checks validating a stale base; workflow-token pushes not triggering downstream workflows; noisy generated-file conflicts; no emergency path for locked branches |
| **Build and pack**<br/>[Builds and artefacts](build-and-artifacts.md) | [pac solution pack and unpack](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Power Platform Build Tools](https://learn.microsoft.com/power-platform/alm/devops-build-tools) and [tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [GitHub Actions for Power Platform](https://learn.microsoft.com/power-platform/alm/devops-github-actions) and [available actions](https://learn.microsoft.com/power-platform/alm/devops-github-available-actions); [Azure Pipelines artifacts](https://learn.microsoft.com/azure/devops/pipelines/artifacts/pipeline-artifacts); [GitHub Actions artifacts API](https://docs.github.com/en/rest/actions/artifacts); [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool) | Build identity separate from solution versions, managed and unmanaged outputs, deterministic packing where possible, dependency locks, a manifest with commit, run, tool versions and checksums, and retention rules | Rebuilding separately for each environment; mutable tags or latest-only artefacts; artefacts expiring before approval; hosted runner image drift; packaging uncommitted files or secrets |
| **Validate and check**<br/>[Testing and validation](testing-validation.md) | [Solution checker](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker); [pac solution check](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Power Apps checker web API](https://learn.microsoft.com/power-platform/alm/checker-api/overview); [Solution checker enforcement in managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-solution-checker); [Check for component dependencies](https://learn.microsoft.com/power-platform/alm/check-solution-dependencies); [Playwright samples for Power Platform](https://learn.microsoft.com/power-platform/developer/playwright-samples/overview) | Rule set and failure threshold, validation environment lifecycle, managed-import or upgrade test, smoke tests, evidence retention, and reviewed suppressions | Static analysis treated as proof of function; shared validation environments drifting or holding destructive leftovers; checker permission failures; never testing the managed package; deferring warnings until production |
| **Settings and identity**<br/>[Deployment settings, connections and identities](deployment-settings.md), [Security, governance and operations](security-governance.md) | [Deployment settings file](https://learn.microsoft.com/power-platform/alm/conn-ref-env-variables-build-tools); [Environment variables](https://learn.microsoft.com/power-apps/maker/data-platform/environmentvariables); [Connection references](https://learn.microsoft.com/power-apps/maker/data-platform/create-connection-reference); [pac solution create-settings and import options](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Manage application users](https://learn.microsoft.com/power-platform/admin/manage-application-users); [Workload identity federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation); [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure); [Azure DevOps service connections](https://learn.microsoft.com/azure/devops/pipelines/library/service-endpoints) | Per-environment identity and settings template, connection ownership, secret mapping, a pre-import check that every value resolves, and documented manual steps such as connection consent | One identity shared across environments; secrets in files, logs, or artefacts; connection references bound to the wrong connection; newly added variables missing from settings; unlicensed process owners; token lifetimes shorter than a long import |
| **Deploy and import**<br/>[Approvals, promotion and recovery](approvals-recovery.md), [Builds and artefacts](build-and-artifacts.md) | [pac solution import, upgrade and publish](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [ImportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolution); [StageSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/stagesolution); [ImportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolutionasync); [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async); [Power Platform Build Tools tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [How managed solutions are merged](https://learn.microsoft.com/power-platform/alm/how-managed-solutions-merged); [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) | Exact-artefact selection, async polling with bounded timeout, upgrade application, publishing, an environment lock, a deployment record, and post-import checks | Treating a timed-out client as a stopped import; simultaneous imports into one environment; misreading same-version skips; managed layer collisions or unmanaged customisations; missing dependencies; reporting success before flows and processes activate |
| **Data and assets**<br/>[Data, assets and hooks](data-assets-hooks.md) | [Configuration Migration tool](https://learn.microsoft.com/power-platform/alm/configure-and-deploy-tools) and [move configuration data](https://learn.microsoft.com/power-platform/admin/manage-configuration-data); [pac data export and import](https://learn.microsoft.com/power-platform/developer/cli/reference/data); [Export and Import Dataverse Data tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [Package Deployer](https://learn.microsoft.com/power-platform/alm/package-deployer-tool); [Power Pages ALM overview](https://learn.microsoft.com/power-platform/alm/power-pages/portals-alm); [PnP PowerShell](https://pnp.github.io/powershell/); [Bicep overview](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview) | Ordering after schema changes, natural keys and upserts, rerun safety, cleanup, deliberate declarative versus imperative choices, privacy review of data in Git, and idempotent asset deployment | Duplicates from non-idempotent scripts; orphaned lookups from hard-coded identifiers; data migrations before schema deployment; destructive scripts that fail on the second run; sensitive configuration data committed to Git; asset deployment assumed to be covered by solution import |
| **Approvals and promotion**<br/>[Approvals, promotion and recovery](approvals-recovery.md) | [Azure Pipelines approvals and checks](https://learn.microsoft.com/azure/devops/pipelines/process/approvals) and [environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments); [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments); [Pipelines in Power Platform](https://learn.microsoft.com/power-platform/alm/pipelines) and [delegated deployments](https://learn.microsoft.com/power-platform/alm/delegated-deployments-setup); [Redeploy past solution versions](https://learn.microsoft.com/power-platform/alm/redeploy-past-solution-versions) | Approver groups separate from deployers, environment restrictions, change windows, approval bound to one artefact, a hotfix path, and an audit trail | Approving latest instead of a specific artefact; self-approval or bypass permissions; approval reused after a new build; secrets exposed to pre-approval jobs; relying on environment protection that your plan does not include |
| **Monitoring and recovery**<br/>[Approvals, promotion and recovery](approvals-recovery.md), [Security, governance and operations](security-governance.md) | [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments); [Business continuity and disaster recovery](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery); [pac admin backup and restore](https://learn.microsoft.com/power-platform/developer/cli/reference/admin); [Reset environment](https://learn.microsoft.com/power-platform/admin/reset-environment); [Copy environment](https://learn.microsoft.com/power-platform/admin/copy-environment); [Monitoring overview](https://learn.microsoft.com/power-platform/admin/monitoring/monitoring-overview); [Dataverse auditing](https://learn.microsoft.com/power-platform/admin/manage-dataverse-auditing); [GitHub workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs) | Run and deployment history, failure alerts, artefact and tag retention, pre-change backups, restore rehearsals, forward-fix and recovery runbooks, locks, and cleanup | Assuming an older package is a rollback; an asynchronous import continuing after a timeout; backups never restored in rehearsal; logs expiring before investigation; deployment records that omit target settings |
| **Governance and security**<br/>[Security, governance and operations](security-governance.md), [Principles and best practices](principles.md) | [Managed environments overview](https://learn.microsoft.com/power-platform/admin/managed-environment-overview); [Environment groups](https://learn.microsoft.com/power-platform/admin/environment-groups) and [rules](https://learn.microsoft.com/power-platform/admin/environment-groups-rules); [Data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) and [prevent data loss](https://learn.microsoft.com/power-platform/admin/prevent-data-loss); [Power Platform admin programmability](https://learn.microsoft.com/power-platform/admin/programmability-extensibility-overview); [Power Platform REST API](https://learn.microsoft.com/rest/api/power-platform); [Azure DevOps security](https://learn.microsoft.com/azure/devops/organizations/security/about-security-identity); [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Ownership of shared automation, environment provisioning and access reviews, DLP alignment, least-privilege roles, audit retention, runner trust, third-party pinning, cost guardrails, and documented exceptions | Pipeline identities holding System Administrator everywhere; personal access tokens; unpinned third-party actions or tasks; persistent self-hosted runners; unowned scripts; environment sprawl; a connector blocked by policy that is discovered during deployment |

## Common pitfalls that span every stage

Most custom pipeline failures are organisational rather than syntactic:

- **Tooling before ownership.** Without named owners for scripts, shared templates, secrets, and access, a pipeline decays after its author leaves.
- **Configuration in two places.** Environment values duplicated in pipeline YAML and deployment settings drift; keep one source per environment.
- **Build and release identities mixed.** One privileged identity for export, build, and production hides which stage needed which permission.
- **Green runs without verification.** A successful import can leave processes inactive, connections invalid, or data missing. Add a post-deployment check that matters.
- **A shared validation environment treated as clean.** Leftover solutions, data, and customisations make results ambiguous.
- **Approval treated as a formality.** If the approved run rebuilds source or accepts a different artefact, the gate is documentation.
- **Recovery left as an assumption.** Teams discover during an incident that artefacts expired, backups were never restored, or the old package cannot be re-imported cleanly.

> [!WARNING]
> **Ownership outlives the first implementation.** Name owners for scripts, shared
> templates, secrets, runner images and artefact retention; without them the pipeline
> decays when its author moves on.

## How approaches differ across the stages

The lifecycle stages don't change much between approaches; what changes is who builds and maintains each one.

### Manual export and import

Manual delivery can cover any single stage, but people carry the process in their heads. There's no enforced ordering, evidence is thin, and repeatability depends on the operator. It fits learning, prototypes and genuinely exceptional changes, not regular multi-environment delivery.

### Built-in Git integration and Power Platform Pipelines

Git integration handles source history and review, while Pipelines in Power Platform handles promotion through stages with approvals, delegated deployments and built-in validation. Both stay solution-centric, so arbitrary assets, data migrations and custom gates need extra work or a separate pipeline. They suit teams that want governed deployment without owning pipeline infrastructure.

### Custom Azure DevOps and GitHub pipelines

Custom pipelines give you full control over stages, artefacts, validation, data, hooks, approvals and integration with existing engineering practice. You also own scripts, identities, security, upgrades, observability and recovery. They need ongoing engineering capacity and a maintenance owner.

### Maintained frameworks and accelerators

A maintained framework, such as ALM4Dataverse, packages stages, conventions, data and asset handling and generated provider pipelines. You adopt its conventions and shared automation lifecycle, and you still own environments, identities, approvals, credentials and recovery. Setup and updates add a dependency.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse is one maintained implementation of this map. It wraps PAC CLI, Dataverse and Power Platform admin operations, and provider features in shared automation templates and scripts, so each application doesn't have to rebuild every stage from scratch. Configuration lives in `alm-config.psd1`, and guided setup generates provider files and the shared repository structure. The [reference map hub](custom-pipeline-reference.md#how-alm4dataverse-approaches-this) maps each stage to the ALM4Dataverse mechanism and the documentation that covers it; the [checklist](custom-pipeline-checklist.md#how-alm4dataverse-approaches-this) covers the permissions, secret handling and recovery defaults built into the generated files.

Its fit boundaries matter just as much. ALM4Dataverse does not create environments, prove an application works, or guarantee rollback; those remain yours. It expects environment conventions and provider configuration, and its shared automation is a dependency to update and review.

</aside>

## References and custom-pipeline building blocks

The full annotated list is in [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md). These are core starting points for the stages above:

### Power Platform ALM concepts and Microsoft guidance

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/overview-alm) — entry point to Microsoft's ALM concepts, scenarios, and tooling guidance.
- [Solution concepts](https://learn.microsoft.com/power-platform/alm/solution-concepts-alm) — managed versus unmanaged solutions, publishers, and layering fundamentals.
- [Organise solutions](https://learn.microsoft.com/power-platform/alm/organize-solutions) — guidance on segmenting solutions by lifecycle and dependency.
- [Environment strategy](https://learn.microsoft.com/power-platform/alm/environment-strategy-alm) — recommended environment roles and promotion paths.
- [Use DevOps for automated ALM](https://learn.microsoft.com/power-platform/alm/use-devops-automated-alm) — Microsoft's scenario for automated pipelines with solutions.

### Stage tooling starting points

- [Microsoft Power Platform CLI introduction](https://learn.microsoft.com/power-platform/developer/cli/introduction) — installation, authentication, and command execution basics.
- [Microsoft Power Platform Build Tools tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks) — task reference for export, import, pack, checker, environment, data, and portal tasks.
- [Available GitHub Actions for development](https://learn.microsoft.com/power-platform/alm/devops-github-available-actions) — solution, package, portal, and action catalogue reference.
- [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments) — backups, retention, restore behaviour, and limitations.
- [Power Platform deployment hub (preview)](https://learn.microsoft.com/power-platform/alm/admin-deployment-hub) — viewing solution deployments across pipelines and environments.

## Related reading

- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Power Platform custom pipeline security and reliability checklist](custom-pipeline-checklist.md)
- [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md)
- [Power Platform ALM principles and best practices](principles.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
