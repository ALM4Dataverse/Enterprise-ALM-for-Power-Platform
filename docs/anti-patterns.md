---
description: "The ten Power Platform ALM anti-patterns that feel faster under pressure, what each one costs, how to spot and fix it, and how ALM4Dataverse prevents it."
---

# Power Platform ALM anti-patterns

Power Platform projects keep showing the same handful of problems: a zip file on someone's desktop, a production environment only one person dares touch, a pipeline that rebuilds everything per stage. The teams aren't careless; they're busy, and the shortest path today usually wins.

That's what makes an anti-pattern sticky: a reasonable-looking shortcut whose cost lands later in a failed upgrade, an audit question or a Friday night incident.

**ALM4Dataverse** is the primary enterprise route this guide recommends, and its shared export, build, deployment and import flow encodes several fixes below. Custom Azure DevOps pipelines and custom GitHub Actions workflows can reach the same controls, but your team builds and maintains the delivery layer. Use it to diagnose one real change through your process.

## The ten anti-patterns at a glance

| Anti-pattern | Symptom | Main cost and first control |
| --- | --- | --- |
| [Editing production directly](#editing-production-directly) | Fix published in production, unreviewed | Drift; remove write access, add hotfix path |
| [Desktop zip releases](#desktop-zip-releases) | Zips emailed and imported by hand | No record; keep source, promote builds |
| [Unmanaged customisations downstream](#unmanaged-customisations-downstream) | Unmanaged solutions or edits above managed layers | Failed upgrades; deploy managed downstream |
| [Rebuilding for every environment](#rebuilding-for-every-environment) | Each stage exports or packs again | Untested package ships; build once, promote by identity |
| [Target values and secrets in Git](#target-values-and-secrets-in-git) | Connection IDs, URLs or secrets committed | Credential exposure; use environment stores |
| [One giant solution or uncontrolled splitting](#one-giant-solution-or-uncontrolled-splitting) | One huge solution, or many unowned | Coupled releases and cycles; design boundaries |
| [Broad, long-lived pipeline credentials](#broad-long-lived-pipeline-credentials) | One broad, long-lived identity for all | One leak reaches everything; scope per environment |
| [Approval after deployment or automatic approval](#approval-after-deployment-or-automatic-approval) | Approval runs after import or approves itself | Unaccepted risk; put a gate before deployment |
| [Treating a successful import as a working release](#treating-a-successful-import-as-a-working-release) | Pipeline is green, users find a problem | Users become testers; verify and define acceptance |
| [Solutions-only thinking](#solutions-only-thinking) | Clean import leaves the app broken | Missing data or infrastructure; map the whole system |

## Shortcuts that bypass the release path

### Editing production directly

**What it looks like.** A maker or administrator fixes a form, flow or view in production and publishes, leaving source and test behind.

**Why it happens.** A user is blocked, the fix is small and the person has standing System Administrator access; there's no fast hotfix path.

**What it costs.** Production drifts from source, and the next managed import meets an unmanaged layer that shadows the change, fails or misbehaves. There's no review, build identity or known good package to redeploy.

**How to spot and fix it.** Look for standing write access, unmanaged layers above managed ones and no approval record. Remove standing write access, keep break-glass admin access time-bound, and make a controlled hotfix path faster: branch from released source, build one package, check, approve, deploy and merge back. Reconcile production edits through source, remove the unmanaged layer on a copy and deploy managed.

**How ALM4Dataverse prevents it.** EXPORT writes source to a branch, BUILD creates a numbered package and DEPLOY installs managed by default; IMPORT syncs development only. Hotfixes through the same generated workflow and pipeline files keep tags and build identities visible. Preview Environment Analysis can surface drift but may be incomplete; removing standing access and designing the hotfix process stay with you.

### Desktop zip releases

**What it looks like.** A solution is exported to a desktop, sent through Teams or email and imported by hand; soon `CRM_v2_managed_FINAL.zip` sits beside a colleague's copy.

**Why it happens.** Built-in export and import work immediately, whereas a repository, branch policies, build and deployment take thought and help, so the zip route wins by default.

**What it costs.** A packed zip hides structure, so nobody reviews a diff; it can carry unmanaged customisations, the wrong publisher prefix, environment values or a secret default. Nobody knows which zip is in test or production, and imports leave no reliable record.

**How to spot and fix it.** Zips live in chat, email or desktops and last month's package is missing. Stop emailing files: keep source in one repository, released packages in one place with a named owner, and a record of what went where. Then require reviewed pull requests, build a numbered immutable package from the commit, promote it, retain it and record which build reached each environment.

**How ALM4Dataverse prevents it.** EXPORT writes unpacked source to a branch, BUILD packs a numbered package and DEPLOY promotes that exact build identity rather than a hand-supplied zip. On GitHub the archive attaches to a prerelease Release to survive Actions expiry. Treat imports bypassing generated workflow and pipeline files as exceptions to reconcile.

### Unmanaged customisations downstream

**What it looks like.** Someone imports an unmanaged solution or edits a component directly in test or production; development is unmanaged too, so it looks consistent.

**Why it happens.** Upstream unmanaged is the point because makers edit development; downstream it becomes a second source of truth competing with Git. Avoiding managed upgrades trades a testable event for invisible drift.

**What it costs.** All unmanaged customisations share one layer that shadows managed solutions. A managed import conflicts or fails, and someone deletes the unmanaged customisation without realising what else it carried. Drift grows quietly, and removing components can remove data.

**How to spot and fix it.** Look for unmanaged layers downstream and differences no release explains. Make managed the default outside development, reconcile existing changes through source and managed deployment, and remove unmanaged customisations on a copy first. Track exceptions with an owner and expiry, restrict downstream write access, and use managed environments and drift comparison where allowed.

**How ALM4Dataverse prevents it.** DEPLOY installs managed by default, choosing install, update, upgrade or skip from the target's installed state and applying target settings; IMPORT synchronises development. Unmanaged deployment is an explicit per-solution exception. ALM4Dataverse doesn't remove existing layers, manage roles, block manual imports or decide exceptions; plan migrations on a copy with an owner.

## Source, build and boundary integrity

### Rebuilding for every environment

**What it looks like.** The package is built for test on Monday, passes UAT, then packs the same source afresh for production on Thursday; what was tested isn't what shipped.

**Why it happens.** Pipelines often export or pack in every stage; configuration feels like a reason to build differently, hotfixes live on environment branches and tools stay on "latest".

**What it costs.** The production package came from a different commit, runner image, CLI or dependency feed, maybe with different generated assets or hooks. Two packages from different commits can share `1.4.0.7`, so approval was for one identity while another arrived. Recovery becomes rebuilding and hoping.

**How to spot and fix it.** Pack or export sits inside every stage and tested packages aren't retained. Build once from a reviewed commit into a numbered immutable package, promote that exact build, supply target values at deployment, pin dependencies and retain packages beyond your recovery window. Any input change means a new build identity and fresh validation; hotfixes follow the same compressed rule.

**How ALM4Dataverse prevents it.** BUILD records its identity in `build-version.json` and a source tag; DEPLOY promotes that build without repacking, using the selected pipeline artefact on Azure DevOps or an exact Release tag, BUILD name or run ID on GitHub. Name the build explicitly, because a blank selector chooses the latest successful build; tags record identity, not backups.

### Target values and secrets in Git

**What it looks like.** Someone commits the production connection ID or a client secret "just for now"; secrets turn up in config, hook defaults, `.env` files or YAML.

**Why it happens.** Early on there's no obvious home for values; deployment settings are plaintext JSON, a private repository feels safe and it's "only the test tenant".

**What it costs.** Anyone who can read the repository can read the secret, and one shared identity means one leak reaches every environment. Deleting the line doesn't remove it from history, so rotate it; committed values also drift, so connection references break or test URLs reach production.

**How to spot and fix it.** Keep the template and defaults in Git, move target values to environment-scoped stores (GitHub variables and secrets, or Azure DevOps variable groups and service connections), render settings at deployment and validate keys before import. Prefer workload identity federation, rotate remaining secrets with an overlap, enable secret scanning and push protection, and revoke leaks immediately.

**How ALM4Dataverse prevents it.** Guided setup keeps target values out of source; ALM4Dataverse resolves them from environment-scoped stores, binds connection references per target, passes sensitive values only to the stages that need them, and validates values before changing the target. It isn't a secret scanner or key manager; scope, rotation, reviews and cleanup stay with your team.

### One giant solution or uncontrolled splitting

**What it looks like.** Everything lives in one enormous solution, so changing a label redeploys the whole app, or solutions multiply by type or creator until dependencies look like spaghetti.

**Why it happens.** Nobody deliberately decided where boundaries belong. A single solution works for a small app, splitting looks mature, and splitting by component type ignores dependencies.

**What it costs.** A single solution suits a small one-team app, but as it grows imports slow, releases carry every change and one failed import hits everything. Uncontrolled splitting is sharper: circular dependencies can't install into a clean environment in any order, followed by layering conflicts and forgotten components.

**How to spot and fix it.** Boundaries have no owner and fresh-environment imports fail on dependencies. Decide boundaries on purpose: one solution for small and medium one-team apps, or multiple with dedicated development environments when ownership, cadence or compliance differ.

If you split, keep one publisher and prefix per app, keep tables together, never share one unmanaged component across solutions, maintain a dependency-ordered list, build on a managed base and test a fresh-environment install regularly.

**How ALM4Dataverse prevents it.** The dependency-ordered list lives in the `solutions` array of `alm-config.psd1`: BUILD packs and DEPLOY installs in that order as one numbered build, so tags show what went out together. Ordering is a safety net, not a design fix: it doesn't choose publishers, untangle cycles or prevent overlapping unmanaged components.

## Identity and approval controls

### Broad, long-lived pipeline credentials

**What it looks like.** One service principal has System Administrator everywhere, deployment uses a personal account, or a personal access token with a two-year expiry sits in a variable group.

**Why it happens.** One app registration, one secret and broad access get the pipeline working in an afternoon; a long expiry feels safe and tenant admin roles were granted "just in case".

**What it costs.** One compromised runner, careless log line or leaked secret affects every environment. Tenant-wide admin rights are high-value targets automation rarely needs, a shared identity leaves audit logs unable to say who acted, and a personal account breaks on departure.

**How to spot and fix it.** Use a separate identity per environment: an Entra app registration and service principal, a Dataverse application user with only the roles it needs, and a licensed process-owner service account. Prefer workload identity federation bound to an exact subject, give remaining secrets a per-environment owner and expiry, scope secrets to protected stages and test narrower roles against every operation.

**How ALM4Dataverse prevents it.** ALM4Dataverse recommends workload identity federation, creates per-environment application identities during setup, warns on reused identities and validates federated subjects. It supports rotation and declares job-level token permissions in generated GitHub workflows. Standard setup grants System Administrator and System Customizer because imports need broad rights. It doesn't configure Conditional Access, DLP or access reviews.

### Approval after deployment or automatic approval

**What it looks like.** The pipeline deploys to production and then asks for approval, the approval stage auto-approves, or the approver clicks approve on a green tick without reading anything.

**Why it happens.** The gate was added late, and notifying someone is easier than making a stage wait. Azure DevOps has pre- and post-deployment approvals, GitHub needs the right plan, and stages run automatically without protection rules.

**What it costs.** Production changes without an accountable person accepting the risk; an approval recorded afterwards only timestamps the harm. Approvers who see no build identity, changes or tests learn that clicking approve is safe, and approving "the latest build" may not be the build that deploys.

**How to spot and fix it.** Put the gate before deployment on a protected environment holding the deployment credentials, keeping approvers separate from deployers and anyone who can edit workflows, hooks or configuration. Give approvers the build identity, target, changes, test results and recovery plan, and restrict bypass paths.

**How ALM4Dataverse prevents it.** ALM4Dataverse uses native gates: Azure DevOps stages wait for configured approvals and checks with an approvers team per target, and GitHub uses environment protection in environment-approval mode. Where a plan lacks private-repository approvals, setup can generate manual gate-tag mode, dispatching each stage with the same build identity and requiring the previous gate; that records order, not independent approval. It doesn't choose approvers or write reasons.

## What a release actually includes

### Treating a successful import as a working release

**What it looks like.** The pipeline goes green and the release is announced; then a user finds a flow off, a connection pointing at a test SharePoint site or a missing role.

**Why it happens.** Import success is visible and binary; a timed-out client or cancelled runner can leave Dataverse importing during a retry, and import proves the package applied, not that users can work.

**What it costs.** Users become testers and trust drops. You may not know whether an import is still running or a hook changed data before failing, a blind retry can repeat a non-repeatable hook, and the record shows success, not what was verified.

**How to spot and fix it.** Keep three questions separate, each with evidence and an owner: will the package import or upgrade, does the app behave as required, and did automation finish? Define post-deployment checks for versions and layers, connections and values, process ownership, data changes and key journeys. Automate smoke checks, record results against the build identity and make hooks repeat-safe.

**How ALM4Dataverse prevents it.** Deployment success is recorded only after the whole sequence completes. Optional Solution Checker can fail BUILD at a threshold, optional deployment validation imports or upgrades the package with hooks in a validation environment, and **PREVIEW** Environment Analysis reports drift and impact.

None proves user journeys work: Solution Checker is static, validation isn't a reset, Environment Analysis doesn't simulate deployment, and no tests or UAT sign-off are supplied.

### Solutions-only thinking

**What it looks like.** The solution imports cleanly and the app fails: reference rows are missing, a variable holds the development URL, a connection reference is unbound, an Azure Function was never deployed or a role lacks its team assignment.

**Why it happens.** Tooling makes the solution the unit of packaging, and the demo works because development already has the rows, connections, settings and resources the app relies on; nobody owns the whole system as one release.

**What it costs.** A successful import delivers a broken app, trust in automation burns and rushed manual fixes increase drift. Environments become snowflakes needing undocumented reference rows, connection owners, values, security assignments or portal files, and go-live discovers missing consent or an unlicensed owner.

**How to spot and fix it.** Map the whole application, classify each component and decide its mechanism: solutions for what they can carry, reference data with natural keys, deployment settings and identities, assets, hooks and mappings, Azure infrastructure, SharePoint templates, Power Pages and verification. For each item pick an owner, a source of truth, a deployment order and a verification step.

**How ALM4Dataverse prevents it.** Extend the application configuration beyond solutions with data, assets, hooks, modules, sites, templates and assignments. BUILD packages them into one numbered artefact and DEPLOY applies them in sequence around solution import. **PREVIEW** Environment Analysis reports drift and impact across configured data, modules, portals and SharePoint templates; it won't create Azure resources or connections, choose owners or write smoke tests.

## What they have in common

They're missing controls, not missing tools: access instead of approval, a rebuild instead of a retained artefact, a shared secret instead of a scoped identity, a green tick instead of verification. They cluster too, so fixing the weakest high-risk control first tends to unlock the next.

![Comparison of rebuilding and handing off changes by hand versus reviewing source, building once, approving and promoting the same build with recorded evidence](assets/diagrams/principles-comparison.svg)

*Figure 1. Reviewing source, building once, approving and promoting the same build keeps the evidence that manual hand-offs lose.*

## Using this reference as an assessment

Pick an application that matters and trace one recent change from request to production: who could have edited production, which exact build reached production, where connection IDs and secrets live, who approved the change and on what evidence, and what a restore tonight would involve?

Focus on the weakest high-risk control rather than redesigning everything. [Principles and assessment](principles.md) places the process on a maturity scale, [principles and ownership](principles.md) explains the controls, and [approaches compared](approach-comparison.md) compares the routes; the [delivery pipeline](delivery-pipeline.md) leads to the detail behind each fix.

ALM4Dataverse is a framework, not a cure. It doesn't remove production access, design boundaries, clean up unmanaged layers, choose approvers, write tests or guarantee recovery. Branch policies, backups, identity scoping, rotation and retention remain your team's responsibility, as listed in [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/). Custom pipeline routes remain valid alternatives where you need a control ALM4Dataverse doesn't provide.

## References and implementation resources

- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm), [solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm), [solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [move from unmanaged to managed solutions](https://learn.microsoft.com/en-us/power-platform/alm/move-from-unmanaged-managed-alm) — lifecycle, layers and managed migration.
- [Organise your solutions](https://learn.microsoft.com/en-us/power-platform/alm/organize-solutions), [use segmented solutions](https://learn.microsoft.com/en-us/power-platform/alm/segmented-solutions-alm), [block unmanaged customizations](https://learn.microsoft.com/power-platform/alm/block-unmanaged-customizations) and [managed properties](https://learn.microsoft.com/en-us/power-platform/alm/managed-properties-alm) — boundaries, segmentation and downstream controls.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) — validation, progressive exposure and recovery.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview), [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — source capture and platform automation.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — identity, protected resources and gates.
- [Azure Repos branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) and [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) — review and merge controls.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) — scoped identities and permissions.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/), [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) and [deploying](https://alm4dataverse.github.io/stable/usage/deploying/) — limits, build identity and promotion.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [Environment Analysis reference](https://alm4dataverse.github.io/stable/config/pipelines/#environment-analysis) — configuration keys and preview drift reporting.

## Related reading

- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Building releases reproducibly](build-process.md)
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Release supply chain security](release-supply-chain.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Glossary](glossary.md)
