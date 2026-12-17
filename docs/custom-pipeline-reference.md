---
description: "Map every stage of a Power Platform custom pipeline to official tools, PAC CLI commands, APIs, tasks and actions, plus checklists and pitfalls."
---

# Power Platform ALM reference map for custom pipelines

A custom Power Platform pipeline is not a single product. It is a chain of decisions and platform calls assembled by your team: exporting solutions from a development environment, reviewing source changes, packing an artifact, validating it, resolving environment-specific settings, importing it under an approval gate, and proving what happened afterward. The platform supplies capable primitives for each step, but it deliberately leaves the end-to-end workflow, evidence, and failure handling to you.

This page is the reference hub for that work. It maps each lifecycle stage to the official Microsoft, Azure DevOps, GitHub, and identity references, explains what your scripts and pipeline definitions must supply, and collects checklists that separate a demonstration from a production-ready pipeline. Examples stay provider-neutral and apply to Azure Pipelines, GitHub Actions, or any orchestrator that can run command-line tools and call HTTP APIs. Each stage table links to the chapter that discusses trade-offs in depth.

## What a custom pipeline must own

Microsoft provides the building blocks: the Power Platform CLI (PAC CLI) for solution and environment operations, Dataverse Web API messages, the checker service, admin APIs and PowerShell, and first-party Azure DevOps tasks and GitHub actions. They do not provide a complete operating model: which solutions belong together, how a build is identified, who approves production, which secrets reach which job, or how you recover after a destructive migration.

A custom pipeline therefore has to own four things at every stage:

- **A defined input and output.** A source commit becomes a versioned package; that package becomes a recorded deployment in one environment.
- **A control point.** Branch policies, validation gates, protected environments, least-privilege identities, and environment locks are controls you configure, not automatic pipeline features.
- **Evidence.** Record the build identity, source commit, target environment, settings version, approver, and verification result.
- **A failure path.** Exports conflict, imports time out, and data scripts run twice. Design each stage to repeat safely and be investigated later.

The map below is a decision aid, not a required product sequence: a small team may combine stages into one workflow, while a larger organization may split build and release across repositories or projects.

![Reference map of a custom Power Platform pipeline showing lifecycle stages from shaping and reviewing source through build, check, settings, approval, deployment, data and assets, and recovery, with typical official building blocks at each stage](assets/diagrams/custom-pipeline-map.svg)

*Figure 1. The custom pipeline reference map: each lifecycle stage pairs official platform building blocks with evidence and controls your pipeline must add.*

The flow below expands the map: capture and review around source control, build once into an immutable package, promote with environment-specific identity, settings, approvals, and imports, then verify and recover. Most boxes are orchestration you own, not a single platform action.

```mermaid
flowchart LR
    subgraph Capture["Capture and review"]
        A["Developer environment<br/>maker changes"] --> B["Export and unpack<br/>solution source"]
        B --> C["Branch and pull request<br/>review, policies, checks"]
    end
    subgraph Package["Build once"]
        C --> D["Validate<br/>Solution Checker and dependency checks"]
        D --> E["Pack and version<br/>managed and unmanaged packages"]
        E --> F["Store immutable artifact<br/>manifest, checksums, retention"]
    end
    subgraph Release["Promote and operate"]
        F --> G["Approval gate<br/>protected environment and change window"]
        G --> H["Resolve identity and settings<br/>OIDC or WIF, variables, connections"]
        H --> I["Import and upgrade<br/>async job, poll, publish"]
        I --> J["Data, assets and hooks<br/>idempotent post-steps"]
        J --> K["Verify and record evidence<br/>monitor, alert, recover"]
    end
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class A,B,C,D,E,H,I,J,K neutral
    class F core
    class G accent
```

*Figure 2. End-to-end flow of a custom pipeline: capture, build once, then promote with gated, environment-specific deployment and idempotent post-steps.*

## The lifecycle stages and their official building blocks

The tables below split the workflow into ten stages. Each row names the official building blocks you assemble, what your pipeline code and process must implement, and common failure modes. The stage links lead to the chapter covering that area; the [references section](#references-and-custom-pipeline-building-blocks) at the end annotates every source.

### Source, review, build and validation

| Stage and guide | Official building blocks | What you implement | Common pitfalls |
| --- | --- | --- | --- |
| **Source and export**<br/>[Source control and repository structure](source-control.md), [Builds and artifacts](build-and-artifacts.md) | [pac solution export, clone, unpack, pack and version](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [pac auth](https://learn.microsoft.com/power-platform/developer/cli/reference/auth); [Export solutions](https://learn.microsoft.com/power-apps/maker/data-platform/export-solutions); [Work with solutions using the Dataverse SDK](https://learn.microsoft.com/power-platform/alm/solution-api); [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool); [Source control with solution files](https://learn.microsoft.com/power-platform/alm/use-source-control-solution-files) | Export identity, solution ordering, unpacked layout, version policy, commit or pull-request path, exclusion rules, and a change manifest | Exporting every uncommitted maker change; concurrent makers overwriting each other; packed and unpacked sources diverging; colliding solution versions; environment-specific values committed to Git |
| **Branch and pull request**<br/>[Source control and repository structure](source-control.md), [Principles and best practices](principles.md) | [Azure Repos branch policies](https://learn.microsoft.com/azure/devops/repos/git/branch-policies); [Azure Repos branch permissions](https://learn.microsoft.com/azure/devops/repos/git/branch-permissions); [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches); [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets); [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows); [Azure Pipelines conditions](https://learn.microsoft.com/azure/devops/pipelines/process/conditions) | Branch-to-environment mapping, reviewers and code owners, pull-request validation versus post-merge build, merge strategy for generated source, export conflict handling, and documented bypass for automation and hotfixes | Pipeline identities bypassing branch policies; checks validating a stale base; workflow-token pushes not triggering downstream workflows; noisy generated-file conflicts; no emergency path for locked branches |
| **Build and pack**<br/>[Builds and artifacts](build-and-artifacts.md) | [pac solution pack and unpack](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Power Platform Build Tools](https://learn.microsoft.com/power-platform/alm/devops-build-tools) and [tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [GitHub Actions for Power Platform](https://learn.microsoft.com/power-platform/alm/devops-github-actions) and [available actions](https://learn.microsoft.com/power-platform/alm/devops-github-available-actions); [Azure Pipelines artifacts](https://learn.microsoft.com/azure/devops/pipelines/artifacts/pipeline-artifacts); [GitHub Actions artifacts API](https://docs.github.com/en/rest/actions/artifacts); [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool) | Build identity separate from solution versions, managed and unmanaged outputs, deterministic packing where possible, dependency locks, a manifest with commit, run, tool versions and checksums, and retention rules | Rebuilding separately for each environment; mutable tags or latest-only artifacts; artifacts expiring before approval; hosted runner image drift; packaging uncommitted files or secrets |
| **Validate and check**<br/>[Testing and validation](testing-validation.md) | [Solution checker](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker); [pac solution check](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Power Apps checker web API](https://learn.microsoft.com/power-platform/alm/checker-api/overview); [Solution checker enforcement in managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-solution-checker); [Check for component dependencies](https://learn.microsoft.com/power-platform/alm/check-solution-dependencies); [Playwright samples for Power Platform](https://learn.microsoft.com/power-platform/developer/playwright-samples/overview) | Rule set and failure threshold, validation environment lifecycle, managed-import or upgrade test, smoke tests, evidence retention, and reviewed suppressions | Static analysis treated as proof of function; shared validation environments drifting or holding destructive leftovers; checker permission failures; never testing the managed package; deferring warnings until production |
| **Settings and identity**<br/>[Deployment settings, connections and identities](deployment-settings.md), [Security, governance and operations](security-governance.md) | [Deployment settings file](https://learn.microsoft.com/power-platform/alm/conn-ref-env-variables-build-tools); [Environment variables](https://learn.microsoft.com/power-apps/maker/data-platform/environmentvariables); [Connection references](https://learn.microsoft.com/power-apps/maker/data-platform/create-connection-reference); [pac solution create-settings and import options](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [Manage application users](https://learn.microsoft.com/power-platform/admin/manage-application-users); [Workload identity federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation); [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure); [Azure DevOps service connections](https://learn.microsoft.com/azure/devops/pipelines/library/service-endpoints) | Per-environment identity and settings template, connection ownership, secret mapping, a pre-import check that every value resolves, and documented manual steps such as connection consent | One identity shared across environments; secrets in files, logs, or artifacts; connection references bound to the wrong connection; newly added variables missing from settings; unlicensed process owners; token lifetimes shorter than a long import |
| **Deploy and import**<br/>[Approvals, promotion and recovery](approvals-recovery.md), [Builds and artifacts](build-and-artifacts.md) | [pac solution import, upgrade and publish](https://learn.microsoft.com/power-platform/developer/cli/reference/solution); [ImportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolution); [StageSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/stagesolution); [ImportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolutionasync); [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async); [Power Platform Build Tools tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [How managed solutions are merged](https://learn.microsoft.com/power-platform/alm/how-managed-solutions-merged); [Block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) | Exact-artifact selection, async polling with bounded timeout, upgrade application, publishing, an environment lock, a deployment record, and post-import checks | Treating a timed-out client as a stopped import; simultaneous imports into one environment; misreading same-version skips; managed layer collisions or unmanaged customizations; missing dependencies; reporting success before flows and processes activate |
| **Data and assets**<br/>[Data, assets and hooks](data-assets-hooks.md) | [Configuration Migration tool](https://learn.microsoft.com/power-platform/alm/configure-and-deploy-tools) and [move configuration data](https://learn.microsoft.com/power-platform/admin/manage-configuration-data); [pac data export and import](https://learn.microsoft.com/power-platform/developer/cli/reference/data); [Export and Import Dataverse Data tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks); [Package Deployer](https://learn.microsoft.com/power-platform/alm/package-deployer-tool); [Power Pages ALM overview](https://learn.microsoft.com/power-platform/alm/power-pages/portals-alm); [PnP PowerShell](https://pnp.github.io/powershell/); [Bicep overview](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview) | Ordering after schema changes, natural keys and upserts, rerun safety, cleanup, deliberate declarative versus imperative choices, privacy review of data in Git, and idempotent asset deployment | Duplicates from non-idempotent scripts; orphaned lookups from hard-coded identifiers; data migrations before schema deployment; destructive scripts that fail on the second run; sensitive configuration data committed to Git; asset deployment assumed to be covered by solution import |
| **Approvals and promotion**<br/>[Approvals, promotion and recovery](approvals-recovery.md) | [Azure Pipelines approvals and checks](https://learn.microsoft.com/azure/devops/pipelines/process/approvals) and [environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments); [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments); [Pipelines in Power Platform](https://learn.microsoft.com/power-platform/alm/pipelines) and [delegated deployments](https://learn.microsoft.com/power-platform/alm/delegated-deployments-setup); [Redeploy past solution versions](https://learn.microsoft.com/power-platform/alm/redeploy-past-solution-versions) | Approver groups separate from deployers, environment restrictions, change windows, approval bound to one artifact, a hotfix path, and an audit trail | Approving latest instead of a specific artifact; self-approval or bypass permissions; approval reused after a new build; secrets exposed to pre-approval jobs; relying on environment protection that your plan does not include |
| **Monitoring and recovery**<br/>[Approvals, promotion and recovery](approvals-recovery.md), [Security, governance and operations](security-governance.md) | [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments); [Business continuity and disaster recovery](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery); [pac admin backup and restore](https://learn.microsoft.com/power-platform/developer/cli/reference/admin); [Reset environment](https://learn.microsoft.com/power-platform/admin/reset-environment); [Copy environment](https://learn.microsoft.com/power-platform/admin/copy-environment); [Monitoring overview](https://learn.microsoft.com/power-platform/admin/monitoring/monitoring-overview); [Dataverse auditing](https://learn.microsoft.com/power-platform/admin/manage-dataverse-auditing); [GitHub workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs) | Run and deployment history, failure alerts, artifact and tag retention, pre-change backups, restore rehearsals, forward-fix and recovery runbooks, locks, and cleanup | Assuming an older package is a rollback; an asynchronous import continuing after a timeout; backups never restored in rehearsal; logs expiring before investigation; deployment records that omit target settings |
| **Governance and security**<br/>[Security, governance and operations](security-governance.md), [Principles and best practices](principles.md) | [Managed environments overview](https://learn.microsoft.com/power-platform/admin/managed-environment-overview); [Environment groups](https://learn.microsoft.com/power-platform/admin/environment-groups) and [rules](https://learn.microsoft.com/power-platform/admin/environment-groups-rules); [Data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) and [prevent data loss](https://learn.microsoft.com/power-platform/admin/prevent-data-loss); [Power Platform admin programmability](https://learn.microsoft.com/power-platform/admin/programmability-extensibility-overview); [Power Platform REST API](https://learn.microsoft.com/rest/api/power-platform); [Azure DevOps security](https://learn.microsoft.com/azure/devops/organizations/security/about-security-identity); [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Ownership of shared automation, environment provisioning and access reviews, DLP alignment, least-privilege roles, audit retention, runner trust, third-party pinning, cost guardrails, and documented exceptions | Pipeline identities holding System Administrator everywhere; personal access tokens; unpinned third-party actions or tasks; persistent self-hosted runners; unowned scripts; environment sprawl; a connector blocked by policy that is discovered during deployment |

## A minimum-viable custom pipeline blueprint

Designing all ten stages at once is risky. Start with the smallest loop that captures maker changes in source control, produces one immutable package per build, and deploys that package through a gated, environment-specific release with enough evidence to recover. The flow below helps choose between building that loop, using built-in pipelines, or adopting a framework.

```mermaid
flowchart TB
    Start["Need ALM automation beyond manual export and import"] --> Q1{"Do built-in Power Platform Pipelines<br/>and Git integration cover scope,<br/>approvals and configuration data?"}
    Q1 -- "Yes" --> PP["Start with built-in Pipelines<br/>and add custom steps only where needed"]
    Q1 -- "No" --> Q2{"Do you need multi-solution, data,<br/>assets, hooks or custom gates?"}
    Q2 -- "No" --> MVP["Build the minimum viable pipeline<br/>one PR gate, one artifact, one approval"]
    Q2 -- "Yes" --> Q3{"Can your team own scripts,<br/>security and upgrades long term?"}
    Q3 -- "No" --> FW["Adopt a maintained framework<br/>or extend a host pipeline"]
    Q3 -- "Yes" --> EXT["Extend the MVP stage by stage<br/>starting with validation and settings"]
    MVP --> Q4{"Recovery, testing and secret<br/>rotation proven in rehearsal?"}
    EXT --> Q4
    Q4 -- "No" --> Harden["Harden before production<br/>add gates, evidence and a restore drill"]
    Q4 -- "Yes" --> Prod["Operate and review"]
    classDef core fill:#e8f5ef,stroke:#0f7252,color:#102a23
    classDef accent fill:#fff4df,stroke:#b7791f,color:#3d2a0b
    classDef neutral fill:#f4f7f6,stroke:#78918a,color:#102a23
    class Start,Q1,Q2,Q3,Q4 accent
    class MVP,EXT core
    class PP,FW,Harden,Prod neutral
```

*Figure 3. Decision flow for a minimum-viable custom pipeline: confirm the built-in option does not fit, start with one loop, then extend only as far as your team can secure and operate.*

The blueprint assumes one application repository, a protected main branch, a development environment, and at least one downstream environment. Each provider implements the same stages differently.

| Blueprint stage | Provider-neutral action | Azure DevOps building blocks | GitHub Actions building blocks |
| --- | --- | --- | --- |
| **Trigger and review** | Require review before main; validate pull requests | Branch policies, pull-request triggers, pipeline templates, conditions | Rulesets or protected branches, `pull_request` events, reusable workflows |
| **Identity** | One federated identity per target; no stored client secret where possible | Pipeline-scoped service connections with workload identity federation, variable groups, environment stages | GitHub environments with OpenID Connect, `id-token: write`, and a separate Entra federated credential per environment |
| **Export** | Export configured solutions from development, unpack, and commit or open a pull request | Export Solution and Unpack Solution tasks, script step to commit | `export-solution` and `unpack-solution` actions, script step to commit |
| **Build** | Pack from the exact commit, compute a build identity, write a manifest, store the artifact | Pack Solution task, Publish Pipeline Artifacts, tags, artifact as pipeline resource | `pack-solution` action, `actions/upload-artifact` or release assets, tags, artifact retention settings |
| **Validate** | Run static and dependency checks; block merge on agreed failures | Power Platform Checker task, WhoAmI task, script or test tasks | `check-solution` action, `whoAmI` action, test steps in a reusable workflow |
| **Release** | Select one artifact, approve, resolve identity and settings, import asynchronously, upgrade, publish | Deployment job with environment approvals, Import Solution, Apply Solution Upgrade, Publish Customizations tasks | Environment with required reviewers, `import-solution` action with deployment settings and asynchronous wait, `upgrade-solution` action |
| **Record and recover** | Record build, target, settings version and approver; alert on failure; back up before production | Run and stage logs, Backup Environment task, work item or release notes | Run summary and artifacts, deployments API, `backup-environment` action, issue or release notes |

A workable minimum contract looks like this:

- **One package per commit.** Build records the source commit, build identifier, tool versions, and checksums. Releases select that artifact; they never re-pack source per environment.
- **One approval per environment transition.** The protected environment gates secrets, and approval references the artifact under review.
- **Settings are data, not code forks.** Each environment's deployment settings file is generated from a committed template; connections and users are created and validated beforehand.
- **Imports fail closed.** Start the import, capture the job identifier, poll to a bounded timeout, and lock the environment against concurrent imports. A timeout is an unknown state, not a success.
- **Verify after import.** Publish customizations, confirm solution presence and version, run a small smoke check, and record the result next to the deployment.
- **Know the recovery move.** Back up before destructive production changes, retain artifacts longer than the approval and recovery window, and rehearse restoring a copy. Decide in advance when to fix forward.

Defer multi-solution orchestration, data migrations, hooks, Power Pages or code apps, custom approval tooling, and environment provisioning until this loop runs reliably.

## Pinning, secrets and permissions checklist

Custom pipelines often pass functional review before security review; these details are where most findings arise.

### Pin everything that changes behavior

| Item | What to pin | Why it matters |
| --- | --- | --- |
| **Actions and tasks** | Full-length commit SHA for GitHub actions; explicit task and extension versions in Azure DevOps; review every update | A moving tag or auto-upgraded extension can change what runs between approval and deployment |
| **PAC CLI and tooling** | Explicit PAC CLI version, PowerShell module versions, .NET or Node runtimes, and lock files for project dependencies; record them in the manifest | Defaults and parameters change between releases; a build must stay explainable |
| **Runners and containers** | Specific hosted image labels where possible, image digests for containers, and ephemeral self-hosted runners | Hosted images drift; long-lived runners accumulate credentials and state |
| **Shared pipeline code** | Immutable commit SHA or controlled tag for shared templates, workflows, and scripts | Shared automation is a versioned dependency that should change through review |
| **Artifacts and tags** | Unique build identity per run, immutable storage, no overwrites, retention longer than the approval and recovery window | A mutable latest artifact makes approval meaningless and recovery uncertain |

### Keep secrets out of source and artifacts

- Prefer workload identity federation or OpenID Connect over stored credentials, with per-environment credentials constrained to the intended repository, branch, or environment.
- Store remaining secrets only in the provider secret store: Azure DevOps variable group secrets, optionally linked to Azure Key Vault, or GitHub environment or organization secrets.
- Scope secrets to protected deployment environments so pull-request and fork jobs cannot read them; protection features depend on your provider plan.
- Never place credentials, tokens, connection strings, real tenant identifiers, or personal data in deployment settings, solution source, repository variables, logs, or artifacts. Artifacts can contain executable hooks, so treat them as code.
- Mask logs, enable secure inputs where available, keep secret lifetimes short, rotate on schedule or suspected exposure, and audit access to secret stores.
- Avoid long-lived personal access tokens; when unavoidable, use expiry, least privilege, and a named owner who rotates them.

### Grant only the permissions the pipeline needs

| Area | Grant or configure | Avoid |
| --- | --- | --- |
| **Source repository** | Read for validation and build; write only for the export identity; protected main; code owners for pipeline files | Pipeline identities that can bypass branch policies; broad write tokens in pull-request jobs |
| **Entra and Dataverse** | Separate app registration and application user per environment; only needed roles; federated credentials bound to exact subjects | One privileged identity shared across environments; personal user accounts; System Administrator in production when narrower roles work |
| **Pipeline provider** | Restrict who edits pipelines, service connections, variable groups, and environments; protected environment approvals; no bypass | Secrets available to all stages; approvers who can also change the pipeline definition; unprotected environments |
| **Artifact store** | Read for deployment jobs; closely held write, overwrite, and delete permissions; retention rules | Overwriting a build identity; deleting artifacts still needed for recovery |
| **Runners** | Hosted or ephemeral runners; isolated networks and identities if self-hosted; clean workspaces | Persistent self-hosted runners that can reach production credentials or share workspaces across projects |
| **Admin operations** | Separate admin identity for environment creation, backup, restore, and policy changes; audited and time-bound | Reusing the deployment identity for tenant-wide administration without a clear need |

## Idempotency, failure handling and recovery

Pipeline hosts retry jobs, people rerun failed stages, and platform operations can outlast a job timeout. Every stage should be safe to repeat and leave evidence of what it did. Record intent before acting, make the effect observable, and reconcile state on the next attempt.

| Stage | How to make repetition safe | Evidence to retain |
| --- | --- | --- |
| **Export and commit** | Compare exported source with the previous commit and skip the commit when nothing changed; reserve solution versions so two runs cannot claim the same version | Commit diff, source tag, export log |
| **Pack** | Build from an immutable commit and record the manifest and checksums; verify package contents rather than assuming byte-for-byte determinism | Commit SHA, build identifier, tool versions, checksums |
| **Import** | Select one artifact, lock the environment, start staged or async import once, store the job identifier, poll, and check for a pending upgrade before starting another | Operation identifier, import log, solution history, final version per solution |
| **Data, assets, hooks** | Use natural keys and create-or-update operations, check for completed work, and keep cleanup explicit; hooks may run again on validation, retry, or redeploy | Record counts or hashes, hook logs, idempotency checklist |
| **Approval and verification** | Revalidate artifact identity, environment policy, and required checks when deployment starts; record approval and verification results together | Approver, artifact identity, target environment, smoke-check result |

Recovery deserves the same design effort as deployment. Re-importing an older package is not a reliable undo: solution layering, managed upgrades, deleted components, app packages, and data migrations can leave effects an earlier package does not reverse. An import timeout may mean the server-side operation is still running. A backup restore is a whole-environment operation whose scope and side effects must be understood in advance.

When something goes wrong, stop concurrent work, identify the exact artifact and deployment state, and choose deliberately between fixing forward, restoring a copy for diagnosis, or restoring production under the change process. Rehearse recovery on a non-production environment, record how long it takes and what it does not cover, and update the runbook. The [approvals and recovery chapter](approvals-recovery.md) examines those trade-offs in detail.

## Common pitfalls that span every stage

Most custom pipeline failures are organizational rather than syntactic:

- **Tooling before ownership.** Without named owners for scripts, shared templates, secrets, and access, a pipeline decays after its author leaves.
- **Configuration in two places.** Environment values duplicated in pipeline YAML and deployment settings drift; keep one source per environment.
- **Build and release identities mixed.** One privileged identity for export, build, and production hides which stage needed which permission.
- **Green runs without verification.** A successful import can leave processes inactive, connections invalid, or data missing. Add a post-deployment check that matters.
- **A shared validation environment treated as clean.** Leftover solutions, data, and customizations make results ambiguous.
- **Approval treated as a formality.** If the approved run rebuilds source or accepts a different artifact, the gate is documentation.
- **Recovery left as an assumption.** Teams discover during an incident that artifacts expired, backups were never restored, or the old package cannot be re-imported cleanly.

## Fit boundaries for custom pipelines

A custom pipeline fits when the organization needs control the built-in options do not provide: multiple solutions with dependency ordering, configuration data and non-solution assets, provider-native code review and approvals, cross-project or cross-tenant promotion, or integration with existing engineering standards. It also suits teams with Azure DevOps or GitHub expertise that can treat pipeline code as a product with owners, tests, and an upgrade path.

It is a poor fit when the team wants deployment capability without owning that product. Every stage becomes your code, security review, and maintenance. The table below compares the alternatives.

| Approach | Strengths | Limits and costs | Reasonable fit |
| --- | --- | --- | --- |
| **Built-in Power Platform Pipelines and Git integration** | Low setup effort, maker-facing experience, platform approvals and deployment history, Microsoft-managed runtime | Solution-centric scope; environment and licensing prerequisites; less freedom for custom assets, arbitrary gates, or provider-native workflows | Teams that want governed deployments without owning pipeline infrastructure, especially when solutions are the main deliverable |
| **Custom Azure DevOps or GitHub pipeline** | Maximum control over stages, artifacts, validation, data, hooks, approvals, and integration with existing engineering practice | You own scripts, identities, security, upgrades, observability, and recovery; requires ongoing engineering capacity | Organizations with provider expertise and requirements that built-in pipelines do not cover |
| **Maintained framework or accelerator (for example ALM4Dataverse)** | Packaged stages, conventions, data and asset handling, generated provider pipelines, documented responsibilities | You adopt its conventions and shared automation lifecycle; you still own environments, identities, approvals, credentials, and recovery; setup and updates add a dependency | Teams that want custom-pipeline breadth with less bespoke code to maintain |
| **Manual export and import** | No pipeline investment; useful for learning, prototypes, or isolated emergency changes | Poor repeatability, weak evidence, high risk of missed settings or data, and no enforceable gate | Early exploration or genuinely exceptional changes only |

ALM Accelerator for Power Platform is another historical accelerator; Microsoft has deprecated it in favor of Power Platform Pipelines, source-control integration, and extended pipelines, so treat it as a migration source rather than a new design choice. The [approaches comparison](approaches.md) and [frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) cover these trade-offs in more depth.

## How ALM4Dataverse approaches this

ALM4Dataverse is one implementation of the reference map, distributed as shared automation templates and scripts with generated application pipelines or workflows. It wraps PAC CLI, Dataverse and Power Platform admin operations, and provider features in conventions so each application does not rebuild every stage from scratch. Configuration lives in `alm-config.psd1`, and guided setup generates provider files and the shared repository structure.

| Reference-map stage | ALM4Dataverse mechanism | Where to read more |
| --- | --- | --- |
| **Source and export** | `EXPORT` runs pre-export hooks, exports configured solutions to unpacked source, compares changes, reserves and updates solution versions, exports configured data, runs post-export hooks, then commits and pushes | [Exporting changes](https://alm4dataverse.github.io/stable/usage/exporting-changes/), [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/) |
| **Branch and pull request** | Branch-to-development-environment conventions, configurable branch strategies, and optional pull-request validation using `BUILD` | [Branching strategies](https://alm4dataverse.github.io/stable/usage/branching-strategies/), [Configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) |
| **Build and pack** | `BUILD` creates a numbered package with managed and unmanaged solutions, assets, data, packaged deployment scripts, dependency locks, and `build-version.json`; GitHub also publishes release assets | [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Git tags](https://alm4dataverse.github.io/stable/config/git-tags/) |
| **Validate and check** | Optional PAC Solution Checker and Dataverse deployment validation during `BUILD`; `COMPARE` provides a read-only environment analysis report | [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/), [Solution checker setup](https://alm4dataverse.github.io/stable/setup/solutions-and-solution-checker/), [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/) |
| **Settings and identity** | Per-environment variable groups or GitHub environments, service connections or OIDC, deployment settings, service-account process ownership, and plug-in managed identities | [Authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), [GitHub variables](https://alm4dataverse.github.io/stable/setup/github-variables/), [Azure DevOps variable group](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/), [Managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/) |
| **Deploy and import** | `DEPLOY` selects a successful build and applies it without rebuilding, using target settings, hooks, ownership activation, and deployment history; `IMPORT` synchronizes a development environment with unmanaged solutions | [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Importing changes](https://alm4dataverse.github.io/stable/usage/importing-changes/) |
| **Data and assets** | Declarative `data` entries, lifecycle hooks, Bicep and Terraform infrastructure modules, classic Power Pages, SharePoint PnP templates, and Code Apps packaging | [Configuration data](https://alm4dataverse.github.io/stable/usage/versioning-configuration-data/), [Writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/), [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/), [Infrastructure modules](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/), [Classic Power Pages](https://alm4dataverse.github.io/stable/setup/classic-power-pages/), [SharePoint PnP](https://alm4dataverse.github.io/stable/setup/sharepoint-pnp/) |
| **Approvals and recovery** | Provider environment approvals and gates, deployment tags and history, retry and redeploy guidance, and `COMPARE` environment analysis (a preview feature whose results can be incomplete) | [Deploying](https://alm4dataverse.github.io/stable/usage/deploying/), [Pipeline reference](https://alm4dataverse.github.io/stable/config/pipelines/) |
| **Governance and operations** | Shared repository treated as a versioned dependency with pinned refs and optional upstream release tracking; explicit split of platform and customer responsibilities | [Updating and customizing](https://alm4dataverse.github.io/stable/usage/updating/), [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) |

Its fit boundaries matter as much as its features. ALM4Dataverse does not create environments, prove an application works, or guarantee rollback; those remain yours. It expects environment conventions and provider configuration, and its shared automation is a dependency to update and review. If built-in pipeline capabilities suffice, Power Platform Pipelines may be a smaller commitment; if you need control over every stage, the custom blueprint is the more direct route.

## References and custom-pipeline building blocks

### Power Platform ALM concepts and Microsoft guidance

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/overview-alm) — entry point to Microsoft's ALM concepts, scenarios, and tooling guidance.
- [Solution concepts](https://learn.microsoft.com/power-platform/alm/solution-concepts-alm) — managed versus unmanaged solutions, publishers, and layering fundamentals.
- [Solution layers](https://learn.microsoft.com/power-platform/alm/solution-layers-alm) — how unmanaged and managed layers combine and what overrides what.
- [How managed solutions are merged](https://learn.microsoft.com/power-platform/alm/how-managed-solutions-merged) — merge behavior to understand before planning upgrades and rollback.
- [Use source control with solution files](https://learn.microsoft.com/power-platform/alm/use-source-control-solution-files) — unpacked solution source and the Solution Packager workflow.
- [Solution YAML source control format](https://learn.microsoft.com/power-platform/alm/solution-source-control-yaml-format) — YAML-based solution representation for source control scenarios.
- [Organize solutions](https://learn.microsoft.com/power-platform/alm/organize-solutions) — guidance on segmenting solutions by lifecycle and dependency.
- [Environment strategy](https://learn.microsoft.com/power-platform/alm/environment-strategy-alm) — recommended environment roles and promotion paths.
- [Use DevOps for automated ALM](https://learn.microsoft.com/power-platform/alm/use-devops-automated-alm) — Microsoft's scenario for automated pipelines with solutions.
- [Source control integration overview](https://learn.microsoft.com/power-platform/alm/git-integration/overview) — built-in Git integration as an alternative or complement to custom export.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/power-platform/alm/pipelines) — built-in pipelines, prerequisites, approvals, and extension points.
- [Solution checker rules and usage](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker) — running static analysis from the maker portal or PowerShell.
- [ALM Accelerator for Power Platform (deprecated)](https://learn.microsoft.com/power-platform/guidance/alm-accelerator/overview) — historical accelerator reference for migration planning.
- [Power Pages ALM white paper](https://learn.microsoft.com/power-pages/guidance/white-papers/application-lifecycle-management) — deeper lifecycle guidance for Power Pages sites.

### Power Platform CLI, packaging and checker APIs

- [Microsoft Power Platform CLI introduction](https://learn.microsoft.com/power-platform/developer/cli/introduction) — installation, authentication, and command execution basics.
- [PAC CLI command groups](https://learn.microsoft.com/power-platform/developer/cli/reference/) — index of all command reference groups.
- [pac solution](https://learn.microsoft.com/power-platform/developer/cli/reference/solution) — export, import, pack, unpack, clone, check, create-settings, upgrade, publish, and version commands.
- [pac auth](https://learn.microsoft.com/power-platform/developer/cli/reference/auth) — authentication profiles for interactive and pipeline use.
- [pac admin](https://learn.microsoft.com/power-platform/developer/cli/reference/admin) — environment, backup, restore, application user, and service principal administration.
- [pac env](https://learn.microsoft.com/power-platform/developer/cli/reference/env) — environment listing, settings, selection, and diagnostics.
- [pac data](https://learn.microsoft.com/power-platform/developer/cli/reference/data) — configuration data export and import commands.
- [pac package](https://learn.microsoft.com/power-platform/developer/cli/reference/package) — package creation, compilation, and deployment commands.
- [pac test](https://learn.microsoft.com/power-platform/developer/cli/reference/test) — test runner command group.
- [pac tool](https://learn.microsoft.com/power-platform/developer/cli/reference/tool) — launches bundled tools such as Configuration Migration, Package Deployer, and plug-in registration.
- [pac pages](https://learn.microsoft.com/power-platform/developer/cli/reference/pages) — Power Pages site download, upload, clone, and code-site commands.
- [Solution Packager](https://learn.microsoft.com/power-platform/alm/solution-packager-tool) — unpacking and packing solution zip files.
- [Package Deployer](https://learn.microsoft.com/power-platform/alm/package-deployer-tool) — deploying packages that combine solutions and custom code.
- [Configuration Migration tool](https://learn.microsoft.com/power-platform/alm/configure-and-deploy-tools) — capturing and moving configuration data with schemas.
- [Manage solutions using PowerShell](https://learn.microsoft.com/power-platform/alm/powershell-api) — administration, deployment, and checker PowerShell modules.
- [Power Apps checker web API overview](https://learn.microsoft.com/power-platform/alm/checker-api/overview) — authentication, rulesets, and report format for automated analysis.
- [Checker API: invoke analysis](https://learn.microsoft.com/power-platform/alm/checker-api/analyze) — submitting a solution for checker analysis.
- [Checker API: check status](https://learn.microsoft.com/power-platform/alm/checker-api/check-status) — polling analysis progress and retrieving results.
- [Checker API: upload file](https://learn.microsoft.com/power-platform/alm/checker-api/upload-file) — uploading solution content for analysis.
- [Checker API: retrieve rulesets](https://learn.microsoft.com/power-platform/alm/checker-api/retrieve-rulesets) — listing available rulesets for policy choices.

### Build Tools, GitHub Actions and provider automation

- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/power-platform/alm/devops-build-tools) — Azure DevOps extension overview, prerequisites, and permissions.
- [Microsoft Power Platform Build Tools tasks](https://learn.microsoft.com/power-platform/alm/devops-build-tool-tasks) — task reference for export, import, pack, checker, environment, data, and portal tasks.
- [Power Platform Build Tools on Marketplace](https://marketplace.visualstudio.com/items?itemName=microsoft-IsvExpTools.PowerPlatform-BuildTools) — extension installation and version information.
- [Pre-populate connection references and environment variables](https://learn.microsoft.com/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings file workflow for automated imports.
- [Use GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/power-platform/alm/devops-github-actions) — getting started with Microsoft's Power Platform actions.
- [Available GitHub Actions for development](https://learn.microsoft.com/power-platform/alm/devops-github-available-actions) — solution, package, portal, and catalog action reference.
- [Available GitHub Actions for administration](https://learn.microsoft.com/power-platform/alm/devops-github-available-administrative-actions) — environment creation, backup, restore, reset, and deletion actions.
- [microsoft/powerplatform-actions repository](https://github.com/microsoft/powerplatform-actions) — action sources, releases, and usage examples.
- [OIDC and federated identity credentials with GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-oidc-fic) — Microsoft tutorial for secretless authentication from GitHub Actions.
- [Automate deployment using GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-deploy) — end-to-end deployment tutorial.
- [Tutorial: build an app for GitHub Actions](https://learn.microsoft.com/power-platform/alm/tutorials/github-actions-build) — build workflow tutorial.
- [GitHub-hosted runners image repository](https://github.com/actions/runner-images) — pinned runner images, installed tools, and image release notes.

### Dataverse solution APIs, data and assets

- [Use the Dataverse Web API](https://learn.microsoft.com/power-apps/developer/data-platform/webapi/overview) — OData endpoint, authentication, and request patterns.
- [Web API reference](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/about) — message and action reference for Dataverse web services.
- [ExportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/exportsolution), [ImportSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolution), and [StageSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/stagesolution) — synchronous solution export, import, and staging messages.
- [ExportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/exportsolutionasync), [ImportSolutionAsync](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/importsolutionasync), and [DownloadSolutionExportData](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/downloadsolutionexportdata) — asynchronous solution transfer messages for long-running operations.
- [CloneAsSolution](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/cloneassolution) and [PublishXml](https://learn.microsoft.com/dynamics365/customer-engagement/web-api/publishxml) — cloning solutions and publishing customizations through the Web API.
- [Work with solutions using the Dataverse SDK](https://learn.microsoft.com/power-platform/alm/solution-api) — SDK requests for creating, exporting, importing, and inspecting solutions.
- [Solution staging with asynchronous import and export](https://learn.microsoft.com/power-platform/alm/solution-async) — staging and async patterns for solution operations.
- [Use the SDK for .NET](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/overview) — organization service overview for Dataverse development.
- [Work with solutions sample](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/samples/work-solutions) — SDK sample for solution operations.
- [Stage and import solution sample](https://learn.microsoft.com/power-apps/developer/data-platform/org-service/samples/solution-stage-and-import) — SDK sample for staged asynchronous import.
- [Move configuration data with the Configuration Migration tool](https://learn.microsoft.com/power-platform/admin/manage-configuration-data) — schema-based export and import of configuration data.
- [Create a schema to export configuration data](https://learn.microsoft.com/power-platform/admin/create-schema-export-configuration-data) — defining entities, fields, and uniqueness for data export.
- [Import configuration data](https://learn.microsoft.com/power-platform/admin/import-configuration-data) — importing exported configuration data packages.
- [Modify a configuration data schema](https://learn.microsoft.com/power-platform/admin/modify-configuration-data-schema) — evolving a schema as tables change.
- [Power Pages ALM overview](https://learn.microsoft.com/power-platform/alm/power-pages/portals-alm) — how Power Pages sites fit solution-based lifecycle management.
- [Plan ALM for Power Pages](https://learn.microsoft.com/power-platform/alm/power-pages/plan-alm) — planning environments and deployment for Power Pages.
- [Power Pages solutions](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-solutions) — adding sites to solutions.
- [Power Pages source control](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-source-control) and [developer tools overview](https://learn.microsoft.com/power-platform/alm/power-pages/developer-tools-overview) — source control and CLI workflows for Power Pages.
- [Power Pages Build Tools](https://learn.microsoft.com/power-platform/alm/power-pages/build-tools) and [GitHub Actions](https://learn.microsoft.com/power-platform/alm/power-pages/github-actions) — provider automation for Power Pages deployments.
- [Power Pages environment-specific values](https://learn.microsoft.com/power-platform/alm/power-pages/environment-specific-values) — managing settings that differ per environment.
- [Roll back and hotfix Power Pages releases](https://learn.microsoft.com/power-platform/alm/power-pages/rollback-hotfix) — recovery considerations specific to Power Pages.
- [SPA ALM for Power Pages](https://learn.microsoft.com/power-platform/alm/power-pages/power-pages-spa-alm) and [CI/CD for single-page applications](https://learn.microsoft.com/power-platform/alm/power-pages/spa-developer-tools) — lifecycle guidance for code-based sites.
- [PnP PowerShell](https://pnp.github.io/powershell/) — SharePoint provisioning and template automation.
- [Azure Bicep overview](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview) — declarative infrastructure as code for Azure resources.

### Identity, admin APIs, governance and recovery

- [Microsoft Entra client credentials flow](https://learn.microsoft.com/entra/identity-platform/v2-oauth2-client-creds-grant-flow) — app-only token acquisition used by pipeline identities.
- [Workload identity federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation) — federating external workload identities without stored secrets.
- [Connect from Azure to GitHub using OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) — Azure-side OIDC configuration for GitHub workflows.
- [Manage application users](https://learn.microsoft.com/power-platform/admin/manage-application-users) — creating and managing application users for automation.
- [Create a Dataverse application user](https://learn.microsoft.com/power-platform/admin/create-dataverseapplicationuser) — API and admin guidance for application users.
- [System and application users](https://learn.microsoft.com/power-platform/admin/system-application-users) — how application users differ from interactive users.
- [Managed identity overview](https://learn.microsoft.com/power-platform/admin/managed-identity-overview) and [set up managed identity](https://learn.microsoft.com/power-platform/admin/set-up-managed-identity) — using managed identities for plug-ins and Azure calls.
- [Authenticate to Power Platform services](https://learn.microsoft.com/power-platform/admin/security/authenticate-services) — supported authentication approaches for admin and automation scenarios.
- [Power Platform admin programmability overview](https://learn.microsoft.com/power-platform/admin/programmability-extensibility-overview) — admin API, PowerShell, and connector options.
- [Power Platform API authentication](https://learn.microsoft.com/power-platform/admin/programmability-authentication-v2) and [permission reference](https://learn.microsoft.com/power-platform/admin/programmability-permission-reference) — authenticating admin API calls and required permissions.
- [Power Platform REST API](https://learn.microsoft.com/rest/api/power-platform) — REST endpoints for environment and tenant management.
- [List environments](https://learn.microsoft.com/power-platform/admin/list-environments) — sample admin API request for discovering environments.
- [Microsoft.PowerApps.Administration.PowerShell](https://learn.microsoft.com/powershell/module/microsoft.powerapps.administration.powershell) — cmdlet reference for admin automation.
- [Power Platform admin PowerShell getting started](https://learn.microsoft.com/power-platform/admin/powershell-getting-started) — installing and authenticating admin PowerShell.
- [Create a service principal for admin PowerShell](https://learn.microsoft.com/power-platform/admin/powershell-create-service-principal) — preparing an automation identity for admin cmdlets.
- [Power Platform API getting started](https://learn.microsoft.com/power-platform/admin/powerplatform-api-getting-started) — enabling and calling the Power Platform API.
- [Create a service principal for Power Platform API](https://learn.microsoft.com/power-platform/admin/powerplatform-api-create-service-principal) — app registration for API access.
- [Managed environments overview](https://learn.microsoft.com/power-platform/admin/managed-environment-overview), [enable managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-enable), and [licensing](https://learn.microsoft.com/power-platform/admin/managed-environment-licensing) — features, prerequisites, and licensing.
- [Solution checker enforcement in managed environments](https://learn.microsoft.com/power-platform/admin/managed-environment-solution-checker) — requiring checker results before import.
- [Environment groups](https://learn.microsoft.com/power-platform/admin/environment-groups) and [environment group rules](https://learn.microsoft.com/power-platform/admin/environment-groups-rules) — applying consistent rules and deployment defaults across environments.
- [Data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention), [prevent data loss](https://learn.microsoft.com/power-platform/admin/prevent-data-loss), and [policy scopes](https://learn.microsoft.com/power-platform/admin/dlp-policy-scope) — connector policies that can block deployments.
- [Security overview](https://learn.microsoft.com/power-platform/admin/security/security-overview), [identity and access management](https://learn.microsoft.com/power-platform/admin/security/identity-access-management), and [security roles and privileges](https://learn.microsoft.com/power-platform/admin/security-roles-privileges) — roles and access model for Dataverse and Power Platform.
- [Assign security roles](https://learn.microsoft.com/power-platform/admin/assign-security-roles) and [control environment access](https://learn.microsoft.com/power-platform/admin/control-user-access) — least-privilege assignment and environment security groups.
- [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments) — backups, retention, restore behavior, and limitations.
- [Business continuity and disaster recovery](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery) — planning recovery beyond single-environment restore.
- [Reset environment](https://learn.microsoft.com/power-platform/admin/reset-environment), [copy environment](https://learn.microsoft.com/power-platform/admin/copy-environment), and [recover environment](https://learn.microsoft.com/power-platform/admin/recover-environment) — environment lifecycle operations relevant to validation and recovery.
- [Monitoring overview](https://learn.microsoft.com/power-platform/admin/monitoring/monitoring-overview), [alerts](https://learn.microsoft.com/power-platform/admin/monitoring/alerts), and [monitor data export](https://learn.microsoft.com/power-platform/admin/monitoring/monitor-data-export) — operational observability for environments and pipelines.
- [Manage Dataverse auditing](https://learn.microsoft.com/power-platform/admin/manage-dataverse-auditing) and [activity logs overview](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-overview) — audit evidence and activity logging.
- [API request limits and allocations](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations) — service protection limits that affect long or bulk pipeline operations.

### Testing, validation and migration references

- [Solution checker](https://learn.microsoft.com/power-apps/maker/data-platform/use-powerapps-checker) — static analysis rules and how to run them from PowerShell.
- [Microsoft.PowerApps.Checker.PowerShell](https://learn.microsoft.com/powershell/module/microsoft.powerapps.checker.powershell) — checker PowerShell module reference.
- [Power Apps checker web API](https://learn.microsoft.com/power-platform/alm/checker-api/overview) — API alternative for automated checker runs.
- [Playwright samples for Power Platform](https://learn.microsoft.com/power-platform/developer/playwright-samples/overview) — UI test samples for canvas apps, model-driven apps, and custom pages.
- [Playwright CI/CD integration](https://learn.microsoft.com/power-platform/developer/playwright-samples/cicd) — running UI tests in pipelines.
- [Playwright authentication guide](https://learn.microsoft.com/power-platform/developer/playwright-samples/authentication-guide) — authentication patterns for automated UI tests.
- [Microsoft.Xrm.Tooling.PackageDeployment](https://learn.microsoft.com/powershell/module/microsoft.xrm.tooling.packagedeployment) — Package Deployer PowerShell module reference.
- [Power Platform deployment hub (preview)](https://learn.microsoft.com/power-platform/alm/admin-deployment-hub) — viewing solution deployments across pipelines and environments.
- [Pipelines table reference](https://learn.microsoft.com/power-platform/developer/pipelines/table-reference) — Dataverse tables behind pipelines for custom reporting and automation.

### Azure DevOps, GitHub and standards references

- [Azure Pipelines service connections](https://learn.microsoft.com/azure/devops/pipelines/library/service-endpoints) and [connect to Azure](https://learn.microsoft.com/azure/devops/pipelines/library/connect-to-azure) — authenticated connections and workload identity federation.
- [Azure Pipelines variable groups](https://learn.microsoft.com/azure/devops/pipelines/library/variable-groups) — shared variables and secret storage for stages.
- [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments) and [approvals and checks](https://learn.microsoft.com/azure/devops/pipelines/process/approvals) — deployment targets, approvals, and exclusive locks.
- [Azure Pipelines secrets](https://learn.microsoft.com/azure/devops/pipelines/security/secrets) and [secure inputs](https://learn.microsoft.com/azure/devops/pipelines/security/inputs) — preventing secret leakage in logs and task inputs.
- [Azure Pipelines hosted agents](https://learn.microsoft.com/azure/devops/pipelines/agents/hosted) and [agents overview](https://learn.microsoft.com/azure/devops/pipelines/agents/agents) — runner choices and trust boundaries.
- [Azure Pipelines templates](https://learn.microsoft.com/azure/devops/pipelines/process/templates), [expressions](https://learn.microsoft.com/azure/devops/pipelines/process/expressions), [conditions](https://learn.microsoft.com/azure/devops/pipelines/process/conditions), and [run numbers](https://learn.microsoft.com/azure/devops/pipelines/process/run-number) — reusable pipeline structure, conditional stages, and build identity.
- [Azure Pipelines artifacts](https://learn.microsoft.com/azure/devops/pipelines/artifacts/pipeline-artifacts) — publishing and consuming pipeline artifacts.
- [Azure Repos branch policies](https://learn.microsoft.com/azure/devops/repos/git/branch-policies) and [branch permissions](https://learn.microsoft.com/azure/devops/repos/git/branch-permissions) — review requirements and branch protection.
- [Azure DevOps security overview](https://learn.microsoft.com/azure/devops/organizations/security/about-security-identity) — identity, scopes, and least-privilege concepts.
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) — hardening guidance for workflows, scripts, and third-party actions.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) — secret scoping and usage.
- [GitHub OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) and [configuring OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — short-lived federated credentials for deployments.
- [GitHub environments and deployments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) — protection rules, reviewers, and environment secrets.
- [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) and [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, jobs, permissions, and concurrency.
- [Reusing workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) — shared workflow patterns across repositories.
- [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — review and merge controls.
- [GitHub Actions artifacts REST API](https://docs.github.com/en/rest/actions/artifacts) and [workflow runs REST API](https://docs.github.com/en/rest/actions/workflow-runs) — querying and managing runs and artifacts.
- [Microsoft architecture: scalable ALM with Package Deployer](https://learn.microsoft.com/power-platform/architecture/reference-architectures/implement-alm-approach) — reference architecture combining Package Deployer, Git, Azure DevOps, and PAC CLI.

## Related reading

- [Power Platform and Dynamics 365 ALM guide](overview.md) — hub page and route through the full guide.
- [Power Platform ALM principles and best practices](principles.md) — control points, ownership, and anti-patterns behind this reference map.
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md) — environment topology, solution segmentation, and branch promotion.
- [Power Platform source control and repository structure](source-control.md) — what belongs in Git and how repository layout supports pipelines.
- [Power Platform ALM approaches compared](approaches.md) — neutral comparison of manual, built-in, custom, framework, and accelerator options.
- [Power Platform builds, packages, and release artifacts](build-and-artifacts.md) — build identity, packaging, artifact storage, and validation.
- [Dataverse deployment settings, connections, and identities](deployment-settings.md) — settings files, connection references, and secretless authentication.
- [Dataverse configuration data, assets, and hooks in ALM](data-assets-hooks.md) — non-solution deployment concerns and idempotency.
- [Power Platform ALM testing and validation](testing-validation.md) — quality gates, environment validation, and test evidence.
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md) — gates, asynchronous imports, and recovery choices.
- [Power Platform ALM security, governance, and operations](security-governance.md) — pipeline supply chain, identity, policy, and operating model.
- [Configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) — ALM4Dataverse settings that drive generated pipelines and workflows.
- [Pipeline, action, and script reference](https://alm4dataverse.github.io/stable/config/pipelines/) — generated provider files, environment analysis, and direct PowerShell usage.
- [GitHub secrets and variables](https://alm4dataverse.github.io/stable/config/github-secrets/) and [GitHub variables](https://alm4dataverse.github.io/stable/setup/github-variables/) — per-environment configuration for ALM4Dataverse on GitHub.
- [Azure DevOps environment variable group](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) and [service connection](https://alm4dataverse.github.io/stable/config/azdo-environment-service-connection/) — per-environment configuration on Azure DevOps.
- [Git tags](https://alm4dataverse.github.io/stable/config/git-tags/) — build, solution, and release tag conventions used by ALM4Dataverse.
- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/), [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/), and [provider limitations](https://alm4dataverse.github.io/stable/setup/provider-limitations/) — how generated pipelines are created and what providers restrict.
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [glossary](https://alm4dataverse.github.io/stable/concepts/glossary/), [troubleshooting](https://alm4dataverse.github.io/stable/usage/troubleshooting/), and [frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) — operating boundaries, terminology, and recovery guidance.
