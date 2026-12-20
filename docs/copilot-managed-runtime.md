---
description: "How Copilot Managed Runtime apps fit enterprise ALM: hosted governance, Git-backed projects, deployment targets, approvals, shared connections and CI/CD."
---

# Copilot Managed Runtime apps in ALM

Microsoft Copilot Managed Runtime (CMR) is Microsoft's managed hosting and governance foundation for apps built through Copilot Cowork, Copilot Studio apps, Copilot Code, the CMR SDK and CLI, or third-party builders. It became generally available in November 2026. Unlike a solution deployed into a Power Platform environment you operate, a CMR app runs on Microsoft-managed hosting, inherits Microsoft Entra sign-in and tenant policies, and appears in the Microsoft 365 admin centre inventory.

For ALM, the important shift is that CMR apps are Git-backed software projects with builds, deployment targets, approvals and release history. They aren't Dataverse solutions, although a CMR app can connect to Dataverse and other connectors. Treat them as another application type in your enterprise delivery model, with their own build pipeline, identity, connection bindings and promotion gates.

## What CMR manages and what your team still owns

Microsoft operates the runtime, hosting, scaling, Entra authentication, connector proxy, tenant governance inheritance and central inventory. Your team still owns the repository, branch and review policy, app code and dependencies, data-source and shared-connection choices, project roles, approver assignments, environment settings, testing, release decisions and operational monitoring.

CMR uses two authentication and authorisation layers you must keep separate:

- **Platform administration** uses Microsoft 365 and Power Platform administrator roles, environment groups, policies, connector and MCP server allow lists, sharing rules and content security policy.
- **Project delivery** uses project roles (`Reader`, `Contributor`, `Owner`), app or target sharing, deployment targets, approvers and the pipeline service principal's permissions.

An administrator role doesn't make someone a production approver, and a GitHub reviewer doesn't replace a CMR approval assignment. Plan each role deliberately.

## Projects, targets, builds and approvals

In December 2026 Microsoft introduced preview **projects and ALM capabilities** for CMR through the `ms` CLI. CMR itself remains generally available; projects, deployment targets and approvals are preview and CLI-only at present.

| Concept | What it means for delivery |
| --- | --- |
| **Project** | The container for a repository, project roles, deployment targets, approvers, deployments and release history. A project currently holds one app at the repository root. |
| **App** | The runnable application inside the project. Existing single apps gain project features after `ms config upgrade`, which splits `ms.config.json` into `ms.project.config.json` and `ms.app.config.json` and moves GUIDs to project service metadata. |
| **Target** | A deployment endpoint. Every project has `prod` and can add a named testing target with `ms project add target --name test`. A test target has a play URL ending `/target/test` and can override data-source bindings. |
| **Build** | A runnable package produced on demand from a pushed Git commit. A push alone doesn't build; preview, deploy or `ms project build` triggers a build. Builds are addressable by commit. |
| **Deployment** | Promotion of a build to a target. Each attempt has a deployment ID; a submitted or running request isn't a successful deployment. |
| **Approval** | Optional human review for a production deployment. An owner adds users or groups with `ms project add approval`; one approver's decision is sufficient. Review happens in the CMR portal or with `ms deployment approve`/`reject`. |

Deployment targets and production all live within the same Power Platform environment and its governance boundary. A test target gives testers a separate deployed copy and play link; it doesn't create a separate environment, database, schema or data copy. Cross-environment deployment isn't supported in the current preview. External-artefact deployment isn't supported for projects or approvals, and deployment approvals aren't currently supported for apps with Fabric Rayfin dependencies. Projects and approvals aren't supported in sovereign clouds.

Project delivery is CLI-driven — `ms` commands cover config upgrade, projects, targets, approvals and deployments — but the command catalogue is reference material, not release design: see the [CLI reference](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/ms-cli-command-reference).

## Repository and build options

Every CMR app uses one of three repository modes chosen at creation; changing mode requires a new app.

- **Platform-managed Git** is the default. The platform provisions and manages the repository; you clone it and work through Git as normal.
- **Bring your own GitHub repository** uses `--repo <url>` with an organisation-owned repository on GitHub Enterprise Cloud (github.com or a `*.ghe.com` data-residency host) and the Microsoft Copilot Managed Runtime GitHub App installed. The platform still builds, scans and deploys; your GitHub branch policies and reviews apply. Personal repositories, GitHub Enterprise Server, Azure DevOps and other Git providers aren't supported.
- **Bring your own build** uses `--repo none`. You build and upload the artefact yourself. External-artefact deployment is disabled by default, must be enabled through governance settings, and is intended for the app-only workflow, not projects or approvals.

The inner loop is Git-native: commit and push, preview the pushed commit with `ms app play --mode preview --commit <sha>` (or let preview trigger a build), then deploy that exact commit. The CLI is `@microsoft/cmr-cli`, invoked as `ms`, and currently requires Node.js 24.11 or newer, Git 2.27 or newer and Git Credential Manager. End users need Power Apps Premium or Copilot Credits through a per-user spending policy that includes Copilot Managed Runtime; developer tooling doesn't itself grant runtime licensing.

## Connections, data and identity

CMR apps reach more than 1,500 connectors through supported authentication and connector policies. **Per-user connections** use the signed-in user's own permissions. **Shared connections** let everyone use one managed connection through a proxy: the app declares `allowedActions` per table or connector action, and the proxy enforces those actions, not row-level permissions. Sharing the app doesn't share the underlying connection with users.

Target connection IDs differ by environment. In the external-artefact workflow, an app's `ms.config.json` exported from development is the definition of its connector, dataset and authentication metadata; deployments substitute target connection IDs and must already have valid `allowedActions` for shared connections. Connections must exist, be consented and be shared or accessible to the app before deployment. Never copy a development connection ID into production.

Service-principal permissions depend on environment type — Dataverse-enabled environments need an application user with broad roles, sandbox-SKU environments grant `EnvironmentAdmin` differently — and the app-creation and external-artefact governance settings must be enabled in the target. Those prerequisites are per-target provisioning, documented in Microsoft's [GitHub Actions deployment guide](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/deploy-managed-apps-github-actions); prepare them before deployment, not during it.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse's experimental `cmrApps` automation (v1.41.0 and later) exports each app
by its stable repository key into `cmr-apps/<key>`, records it in the build manifest in
`artifact` or `source` deployment mode, and at DEPLOY reuses or creates the target app,
maps shared connections per environment — missing or unexpected IDs fail — and applies
role assignments plus per-environment overrides, app settings and configuration files
resolved from target values. With `requiresDataverse = $false` the same path runs
without Dataverse against `POWER_PLATFORM_ENVIRONMENT_ID`.

Limits matter more than the mode list: ALM4Dataverse does not manage CMR projects,
deployment targets or approval assignments, and Environment Analysis does not inspect
per-environment overrides. In the public cloud a service principal cannot yet create
an externally provided artefact target app (HTTP 502) — pre-create it and grant the
pipeline identity Contributor. The full contract is in
[Copilot Managed Runtime apps](https://alm4dataverse.github.io/stable/usage/copilot-managed-runtime-apps/) and
[guided setup](https://alm4dataverse.github.io/stable/setup/cmr/); responsibilities stay as
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) sets out.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match ALM4Dataverse's experimental `cmrApps` automation.
Microsoft's CMR CLI (`ms`), API, platform-managed Git, external-artefact packs and preview
projects give custom routes real building blocks, but they don't provide the configured
export, manifest, dual-mode deployment, connection mapping and role-assignment contract that
ALM4Dataverse adds. See [Tools and building blocks](tools-and-building-blocks.md) for the
provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure Pipelines provides hosted jobs, templates, environments with approvals and checks,
variable groups and Key Vault-backed groups, service connections, pipeline artefacts and
retention. Microsoft supplies the `@microsoft/cmr-cli` (`ms`), a CMR API, service-principal
authentication environment variables for the CLI and documented prerequisites for
Dataverse-enabled and sandbox-SKU environments. CMR itself adds platform-managed and
bring-your-own GitHub Enterprise Cloud repository modes, build-on-demand from pushed
commits, deployment targets, approvals and preview projects, with roles, targets, approvals,
portal review and target play links. Azure DevOps isn't a supported bring-your-own repository
provider, external-artefact deployment must be enabled through governance settings and is
disabled by default, projects and approvals don't accept external artefacts, approvals aren't
supported for Fabric Rayfin dependencies and projects and approvals aren't supported in
sovereign clouds. Matching the ALM4Dataverse `cmrApps` automation would mean building and
maintaining stable repository keys, source-name matching, display-name templates and desired
state role assignments; cloning platform-managed repositories into a keyed application folder
without nested Git metadata; recording the cloud, display name, deployment mode and
connection metadata in a build manifest; packing with pinned Node.js 24.11+ and CLI versions
for `artifact` mode; pushing source and waiting for the remote build in `source` mode;
validating one non-sensitive per-environment connection-mapping variable per app key so
missing or unexpected connection IDs fail deployment; handling `POWER_PLATFORM_ENVIRONMENT_ID`
when Dataverse isn't required; resolving per-environment connection overrides, app settings
and configuration files from provider variables or secrets; and managing the breaking
configuration changes and CLI version requirements across upgrades. You would also own
pre-creating an externally provided artefact target app and granting the pipeline identity
Contributor while service-principal creation returns HTTP 502 in the public cloud, assigning
System Administrator and System Customizer where required, and the project, target, approval
and portal release steps that ALM4Dataverse doesn't manage.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and
CODEOWNERS, environments with protection rules and reviewers depending on plan, secrets and
variables, OpenID Connect federation, hosted runners, workflow artifacts, Releases and run
history. Microsoft supports two CMR routes natively: GitHub Enterprise Cloud repositories
with platform-managed builds through the Microsoft Copilot Managed Runtime GitHub App, and an
app-only external-artefact workflow using the actions in `microsoft/Copilot-Managed-Runtime`
(`github-actions/install-ms-cli`, `github-actions/ms-app-pack` and
`github-actions/ms-app-deploy`) that install `ms`, pack the app and deploy it with
service-principal secrets. The `ms` CLI and CMR API also support service-principal
authentication for commands and workload identity patterns, and CMR projects add roles,
targets and production approvals that are separate from GitHub repository access and reviews.
The external-artefact actions don't provide project deployments or approvals, and bringing
your own GitHub repository isn't supported for Azure DevOps or GitHub Enterprise Server.
Matching the ALM4Dataverse `cmrApps` automation would mean building and maintaining the same
repository-key export and clones, build manifest metadata, dual `artifact` and `source`
deployment modes, per-app target connection mapping validation, desired-state role
assignments, per-environment connection overrides, app settings and configuration files,
pinned CLI and Node versions, identity role prerequisites, redacted deployment evidence and
upgrade handling across CLI and configuration changes. Plan-aware approval gates and separate
handling of projects, deployment targets, CMR approval assignments and portal steps would
remain yours, because ALM4Dataverse doesn't manage them and the preview doesn't support
external-artefact deployment for projects or approvals.

## Limits and release checklist

1. Decide whether the app is **project-backed** (Git repo, platform builds, targets and approvals) or **external-artefact** (build outside CMR with `repoType: none`). Don't mix them or expect project features in external-artefact mode.
2. Choose the repository mode at app creation; it can't be changed later. Confirm GitHub Enterprise Cloud organisation ownership and GitHub App installation if bringing your own GitHub repository.
3. Update the CLI: project features need `@microsoft/cmr-cli` 1.2.0 or later (run `ms -v`). Run `ms config upgrade` to split config files and move GUIDs before using project commands.
4. Configure governance policies, connector/MCP allow lists, sharing and content security policy in the environment group, and enable app creation or external-artefact settings only where required.
5. Prepare target connections, shared-connection `allowedActions`, app sharing and service-principal permissions before deployment. Connection IDs are environment-specific; test targets don't create separate data stores unless you override bindings.
6. Keep test and production clean: deploy a specific pushed commit to `test`, share the `/target/test` play link with selected testers, validate data bindings, then deploy that exact commit to `prod`. Production approvals protect `prod` only; one approver decides.
7. Record the commit, build and deployment IDs, target, approver decision and verification result. Check `ms deployment status` and the portal until the deployment is **Succeeded**, not merely submitted or awaiting approval.
8. Re-check preview limits: one app per project, no external artefacts for projects/approvals, no cross-environment deployments, no approvals for Fabric Rayfin dependencies and no project/approval support in sovereign clouds.

## References and implementation resources

- [What is Copilot Managed Runtime?](https://learn.microsoft.com/en-us/copilot/managed-runtime/overview) - entry points, user roles, portal and governance inheritance.
- [Develop apps with the Copilot Managed Runtime SDK](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/) - CLI, SDK, repository modes, licensing limitations and prerequisites.
- [Projects and application lifecycle management (preview)](https://learn.microsoft.com/en-us/copilot/managed-runtime/projects/overview) - project terms, roles, targets and preview limitations.
- [Create and manage projects](https://learn.microsoft.com/en-us/copilot/managed-runtime/projects/create-manage-projects), [Deploy projects](https://learn.microsoft.com/en-us/copilot/managed-runtime/projects/deploy-projects) and [Configure and review deployment approvals](https://learn.microsoft.com/en-us/copilot/managed-runtime/projects/deployment-approvals) - CLI commands, targets, approvals and evidence.
- [CLI reference](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/ms-cli-command-reference) - `ms` command groups.
- [Integrate with GitHub](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/github-integration) and [Deploy from GitHub Actions](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/deploy-managed-apps-github-actions) - GitHub App setup, platform builds, external-artefact actions and permissions.
- [Configure shared connections](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/shared-connections) - shared connection proxy, `allowedActions` and deployment checks.
- [Introducing ALM deployment targets, approvals, and projects](https://techcommunity.microsoft.com/blog/copilot-managed-runtime-blog/introducing-alm-deployment-targets-approvals-and-projects/4582420) and [Copilot Managed Runtime is now generally available](https://techcommunity.microsoft.com/blog/copilot-managed-runtime-blog/copilot-managed-runtime-is-now-generally-available-with-additional-new-preview-f/4571846) - Microsoft's announcements.
- [Develop Copilot Studio agents with the CLI](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/agents/cli/) - preview `msagent` CLI for local agent definitions, source control and named deployment targets.
- [ALM4Dataverse CMR app configuration](https://alm4dataverse.github.io/stable/config/alm-config/#copilot-managed-runtime-apps), [CMR setup](https://alm4dataverse.github.io/stable/setup/cmr/) and [environment values for Dataverse and CMR](https://alm4dataverse.github.io/stable/setup/dataverse-runtime-values/) - released v1.41.0 configuration and prerequisites.
- [ALM4Dataverse v1.41.0 upgrade notes](https://alm4dataverse.github.io/stable/usage/upgrade-notes/) - CMR key and connection-variable breaking changes.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Deployment identities and authentication](deployment-identities.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Power Apps canvas apps in ALM](power-apps-canvas.md)
- [Glossary](glossary.md)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
