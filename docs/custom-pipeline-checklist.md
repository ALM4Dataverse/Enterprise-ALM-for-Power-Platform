---
description: "Checklist for custom Power Platform pipelines: pin dependencies, keep secrets out of artefacts, grant least privilege, and handle failure and recovery."
---

# Power Platform custom pipeline security and reliability checklist

Custom pipelines often pass functional review before security review. These details are where most findings turn up. This page collects the checks that separate a demonstration from a production-ready pipeline: what to pin, how to keep secrets out of source and artefacts, which permissions to grant, and how to make every stage safe to repeat when something fails.

It stays provider-neutral, so it applies whether you use Azure Pipelines, GitHub Actions or another orchestrator. For the stage-by-stage map of official building blocks, see the [lifecycle stages reference](lifecycle-stages-reference.md); for the full annotated source list, see [custom-pipeline references](custom-pipeline-references.md).

## Pinning, secrets and permissions checklist

### Pin everything that changes behaviour

For why pinned and floating dependencies behave differently on repeatability and supply-chain security, see [Dependencies and pinning](dependencies-and-pinning.md). Use the table below as the checklist for a custom pipeline.

| Item | What to pin | Why it matters |
| --- | --- | --- |
| **Actions and tasks** | Full-length commit SHA for GitHub actions; explicit task and extension versions in Azure DevOps; review every update | A moving tag or auto-upgraded extension can change what runs between approval and deployment |
| **PAC CLI and tooling** | Explicit PAC CLI version, PowerShell module versions, .NET or Node runtimes, and lock files for project dependencies; record them in the manifest | Defaults and parameters change between releases; a build must stay explainable |
| **Runners and containers** | Specific hosted image labels where possible, image digests for containers, and ephemeral self-hosted runners | Hosted images drift; long-lived runners accumulate credentials and state |
| **Shared pipeline code** | Immutable commit SHA or controlled tag for shared templates, workflows, and scripts | Shared automation is a versioned dependency that should change through review |
| **Artefacts and tags** | Unique build identity per run, immutable storage, no overwrites, retention longer than the approval and recovery window | A mutable latest artefact makes approval meaningless and recovery uncertain |

### Keep secrets out of source and artefacts

- Prefer workload identity federation or OpenID Connect over stored credentials, with per-environment credentials constrained to the intended repository, branch or environment.
- Store remaining secrets only in the provider secret store: Azure DevOps variable group secrets, optionally linked to Azure Key Vault, or GitHub environment or organisation secrets.
- Scope secrets to protected deployment environments so pull-request and fork jobs can't read them; protection features depend on your provider plan.
- Never place credentials, tokens, connection strings, real tenant identifiers or personal data in deployment settings, solution source, repository variables, logs or artefacts. Artefacts can contain executable hooks, so treat them as code.
- Mask logs, enable secure inputs where available, keep secret lifetimes short, rotate on schedule or suspected exposure, and audit access to secret stores.
- Avoid long-lived personal access tokens; when unavoidable, use expiry, least privilege, and a named owner who rotates them.

### Grant only the permissions the pipeline needs

| Area | Grant or configure | Avoid |
| --- | --- | --- |
| **Source repository** | Read for validation and build; write only for the export identity; protected main; code owners for pipeline files | Pipeline identities that can bypass branch policies; broad write tokens in pull-request jobs |
| **Entra and Dataverse** | Separate app registration and application user per environment; only needed roles; federated credentials bound to exact subjects | One privileged identity shared across environments; personal user accounts; System Administrator in production when narrower roles work |
| **Pipeline provider** | Restrict who edits pipelines, service connections, variable groups, and environments; protected environment approvals; no bypass | Secrets available to all stages; approvers who can also change the pipeline definition; unprotected environments |
| **Artefact store** | Read for deployment jobs; closely held write, overwrite, and delete permissions; retention rules | Overwriting a build identity; deleting artefacts still needed for recovery |
| **Runners** | Hosted or ephemeral runners; isolated networks and identities if self-hosted; clean workspaces | Persistent self-hosted runners that can reach production credentials or share workspaces across projects |
| **Admin operations** | Separate admin identity for environment creation, backup, restore, and policy changes; audited and time-bound | Reusing the deployment identity for tenant-wide administration without a clear need |

## Idempotency, failure handling and recovery

Pipeline hosts retry jobs, people rerun failed stages, and platform operations can outlast a job timeout. Every stage should be safe to repeat and leave evidence of what it did. Record intent before acting, make the effect observable, and reconcile state on the next attempt.

| Stage | How to make repetition safe | Evidence to retain |
| --- | --- | --- |
| **Export and commit** | Compare exported source with the previous commit and skip the commit when nothing changed; reserve solution versions so two runs cannot claim the same version | Commit diff, source tag, export log |
| **Pack** | Build from an immutable commit and record the manifest and checksums; verify package contents rather than assuming byte-for-byte determinism | Commit SHA, build identifier, tool versions, checksums |
| **Import** | Select one artefact, lock the environment, start staged or async import once, store the job identifier, poll, and check for a pending upgrade before starting another | Operation identifier, import log, solution history, final version per solution |
| **Data, assets, hooks** | Use natural keys and create-or-update operations, check for completed work, and keep cleanup explicit; hooks may run again on validation, retry, or redeploy | Record counts or hashes, hook logs, idempotency checklist |
| **Approval and verification** | Revalidate artefact identity, environment policy, and required checks when deployment starts; record approval and verification results together | Approver, artefact identity, target environment, smoke-check result |

Recovery deserves the same design effort as deployment. Re-importing an older package isn't a reliable undo: solution layering, managed upgrades, deleted components, app packages, and data migrations can leave effects an earlier package doesn't reverse. An import timeout might mean the server-side operation is still running. A backup restore is a whole-environment operation whose scope and side effects must be understood in advance.

When something goes wrong, stop concurrent work, identify the exact artefact and deployment state, and choose deliberately between fixing forward, restoring a copy for diagnosis, or restoring production under the change process. Rehearse recovery on a non-production environment, record how long it takes and what it doesn't cover, and update the runbook. The [approvals and recovery chapter](approvals-recovery.md) examines those trade-offs in detail.

## How common approaches handle these checks

None of these problems is unique to custom pipelines, but custom pipelines leave more of the answers to you. Here's how the alternatives compare on pinning, secrets, permissions and repeatability.

### Manual export and import

People handle files and credentials directly. Pinning, secret scoping and least privilege depend on individual discipline, and there's no enforced gate or repeatable retry behaviour. It fits isolated environments and exceptional changes, not regular delivery.

### Built-in Git integration

Source governance improves through branches and pull requests, but deployment credentials, secret handling and environment permissions still belong to whoever imports the solution. It doesn't add a deployment supply chain or approval gate.

### Power Platform Pipelines

The platform handles deployment identity, approvals, host administration and run history inside its own governance model, including managed environments and environment groups. You still configure delegated deployment, review extension flows and connections, and manage any provider controls that Pipelines doesn't cover. It isn't designed for multi-solution, unmanaged target or cross-tenant delivery.

### Custom Azure DevOps and GitHub pipelines

You get deep control over token permissions, federation, secret scoping, action or task pinning, artefact retention and retry logic. You also expose the most surface to misconfiguration, so the checklist on this page is the price of that control.

### Maintained frameworks and accelerators

A framework such as ALM4Dataverse encodes a permission set, pinned dependencies and retry guidance, which reduces bespoke work. You still review its defaults against your own policy and keep ownership of provider settings, identities, secrets and recovery.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse isn't a substitute for doing these checks, but it builds many of them into the generated workflows and shared scripts. Review the defaults against your own policy rather than assuming they're right for every environment.

- **Declared permissions.** Generated GitHub workflows declare job-level token permissions: BUILD and EXPORT use `contents: write`, `actions: write`, and `id-token: write`; DEPLOY uses `contents: write`, `actions: read`, and `id-token: write`; IMPORT uses `contents: read` and `id-token: write`; COMPARE uses read access plus `id-token: write`. Azure DevOps templates use service connections and variable groups authorised per pipeline and target. Review these permissions against organisation policy.
- **Federated identities and scoped secrets.** Setup recommends WIF over client secrets, creates per-environment application identities, warns on reused identities or service accounts, and validates federated credential subjects. Target values and credentials live in GitHub environment variables and explicitly mapped secrets, or Azure DevOps variable groups and `secretVariables` lists. Composite actions receive only selected secrets, never an enumeration of the secret context. Setup can rotate credentials and warns about expiring or shared secrets; rotation is a planned action.
- **Pinned automation and packaged scripts.** Shared workflows pin third-party actions to reviewed commits, setup and runtime dependencies are pinned in configuration, and deployment packages snapshot shared scripts and the dependency lock. `BUILD` creates a numbered package with managed and unmanaged solutions, assets, data, packaged deployment scripts, dependency locks, and `build-version.json`, and `DEPLOY` selects a successful build and applies it without rebuilding. Upstream release tracking opens pull requests instead of updating shared code silently; audit fork differences and changed permissions before merging.
- **Repeatable deployment and recovery guidance.** Provider environment approvals and gates still govern promotion, and `DEPLOY` uses target settings, hooks, ownership activation and deployment history. `COMPARE` provides a read-only environment analysis report as a preview feature whose results can be incomplete. Retry and redeploy guidance is documented, and provider environment tags, history and deployment records give you evidence to work from.

Its limits matter here too. ALM4Dataverse does not create environments, prove an application works, or guarantee rollback; those remain yours. It expects environment conventions and provider configuration, and its shared automation is a dependency to update and review. See [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) for the split of responsibilities.

</aside>

## References and custom-pipeline building blocks

The full annotated list is in [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md). These provider references back the checklist above:

### Provider security, secrets and identity references

- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) — hardening guidance for workflows, scripts, and third-party actions.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) — secret scoping and usage.
- [GitHub OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) and [configuring OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) — short-lived federated credentials for deployments.
- [Azure Pipelines secrets](https://learn.microsoft.com/azure/devops/pipelines/security/secrets) and [secure inputs](https://learn.microsoft.com/azure/devops/pipelines/security/inputs) — preventing secret leakage in logs and task inputs.
- [Azure Pipelines service connections](https://learn.microsoft.com/azure/devops/pipelines/library/service-endpoints) and [connect to Azure](https://learn.microsoft.com/azure/devops/pipelines/library/connect-to-azure) — authenticated connections and workload identity federation.
- [Azure Pipelines variable groups](https://learn.microsoft.com/azure/devops/pipelines/library/variable-groups) — shared variables and secret storage for stages.
- [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments) and [approvals and checks](https://learn.microsoft.com/azure/devops/pipelines/process/approvals) — deployment targets, approvals, and exclusive locks.
- [Workload identity federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation) — federating external workload identities without stored secrets.

### Recovery and environment lifecycle references

- [Back up and restore environments](https://learn.microsoft.com/power-platform/admin/backup-restore-environments) — backups, retention, restore behaviour, and limitations.
- [Reset environment](https://learn.microsoft.com/power-platform/admin/reset-environment), [copy environment](https://learn.microsoft.com/power-platform/admin/copy-environment), and [recover environment](https://learn.microsoft.com/power-platform/admin/recover-environment) — environment lifecycle operations relevant to validation and recovery.
- [Pipelines table reference](https://learn.microsoft.com/power-platform/developer/pipelines/table-reference) — Dataverse tables behind pipelines for custom reporting and automation.

## Related reading

- [Power Platform ALM reference map for custom pipelines](custom-pipeline-reference.md)
- [Power Platform custom pipeline lifecycle stages reference](lifecycle-stages-reference.md)
- [Power Platform ALM references and custom-pipeline building blocks](custom-pipeline-references.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Power Platform ALM approaches compared](approaches.md)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
- [Updating and customizing ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/updating/)
