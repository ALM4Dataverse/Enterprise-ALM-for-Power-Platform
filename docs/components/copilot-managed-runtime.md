---
description: "What Copilot Managed Runtime apps change about a release: repository choices you can't reverse, preview projects and approvals, and target connections."
---

# Copilot Managed Runtime apps

Microsoft Copilot Managed Runtime (CMR) is Microsoft's managed hosting and governance foundation for apps built through Copilot Cowork, Copilot Studio apps, Copilot Code, the CMR SDK and CLI, or third-party builders. It became generally available in November 2026.

Unlike a solution deployed into a Power Platform environment you operate, a CMR app runs on Microsoft-managed hosting, inherits Microsoft Entra sign-in and tenant policies, and appears in the Microsoft 365 admin centre inventory.

For ALM, the important shift is that CMR apps are Git-backed software projects with builds, deployment targets, approvals and release history. They aren't Dataverse solutions, although a CMR app can connect to Dataverse and other connectors. Treat them as another application type in your enterprise delivery model, with their own build pipeline, identity, connection bindings and promotion gates.

## Which release record will you have?

| Repository choice | Who builds? | Where is approval recorded? | What to retain |
| --- | --- | --- | --- |
| Platform-managed Git | CMR | For a project, the production target approval (**PREVIEW**) | Commit, platform build, target and deployment result |
| Organisation GitHub repository | CMR | GitHub review for source; project approval for production where configured | Repository commit and corresponding CMR identifiers |
| External artefact, no repository in CMR | Your build system | Your release gate; app-only, outside project approvals | Source commit, package digest, upload and deployment result |

Choose the app-only route deliberately. An approval in your pipeline doesn't create a CMR project approval.

You choose the repository mode when you create the app. Changing it later means a new app.

- **Platform-managed Git** is the default. The platform provisions and manages the repository; you clone it and work through Git as normal.
- **Bring your own GitHub repository** uses `--repo <url>` with an organisation-owned repository on GitHub Enterprise Cloud (github.com or a `*.ghe.com` data-residency host) and the Microsoft Copilot Managed Runtime GitHub App installed. The platform still builds, scans and deploys; your GitHub branch policies and reviews apply. Personal repositories, GitHub Enterprise Server, Azure DevOps and other Git platforms aren't supported.
- **Bring your own build** uses `--repo none`. You build and upload the artefact yourself. External-artefact deployment is disabled by default, must be enabled through governance settings, and is intended for the app-only workflow, not projects or approvals.

## Projects, targets and approvals

In December 2026 Microsoft introduced preview **projects and ALM capabilities** for CMR through the `ms` CLI. CMR itself remains generally available; projects, deployment targets and approvals are preview and CLI-only at present.

| Concept | What it means for delivery |
| --- | --- |
| **Project** | The container for a repository, project roles, deployment targets, approvers, deployments and release history. A project currently holds one app at the repository root. |
| **App** | The runnable application inside the project. Existing single apps gain project features after `ms config upgrade`, which splits `ms.config.json` into `ms.project.config.json` and `ms.app.config.json` and moves GUIDs to project service metadata. |
| **Target** | A deployment endpoint. Every project has `prod` and can add a named testing target with `ms project add target --name test`. A test target has a play URL ending `/target/test` and can override data-source bindings. |
| **Build** | A runnable package produced on demand from a pushed Git commit. A push alone doesn't build; preview, deploy or `ms project build` triggers a build. Builds are addressable by commit. |
| **Deployment** | Promotion of a build to a target. Each attempt has a deployment ID; a submitted or running request isn't a successful deployment. |
| **Approval** | Optional human review for a production deployment. An owner adds users or groups with `ms project add approval`; one approver's decision is sufficient. Review happens in the CMR portal or with `ms deployment approve`/`reject`. |

Deployment targets and production all live within the same Power Platform environment and its governance boundary. A test target gives testers a separate deployed copy and play link; it doesn't create a separate environment, database, schema or data copy. Cross-environment deployment isn't supported in the current preview.

External-artefact deployment isn't supported for projects or approvals, and deployment approvals aren't currently supported for apps with Fabric Rayfin dependencies. Projects and approvals aren't supported in sovereign clouds.

## Connections and permissions

CMR apps reach more than 1,500 connectors through supported authentication and connector policies. **Per-user connections** use the signed-in user's own permissions. **Shared connections** let everyone use one managed connection through a proxy: the app declares `allowedActions` per table or connector action, and the proxy enforces those actions, not row-level permissions. Sharing the app doesn't share the underlying connection with users.

Target connection IDs differ by environment. In the external-artefact workflow, an app's `ms.config.json` exported from development is the definition of its connector, dataset and authentication metadata; deployments substitute target connection IDs and must already have valid `allowedActions` for shared connections. Connections must exist, be consented and be shared or accessible to the app before deployment. Never copy a development connection ID into production.

Service-principal permissions depend on environment type — Dataverse-enabled environments need an application user with broad roles, sandbox-SKU environments grant `EnvironmentAdmin` differently — and the app-creation and external-artefact governance settings must be enabled in the target. Those prerequisites are per-target provisioning, documented in Microsoft's [GitHub Actions deployment guide](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/deploy-managed-apps-github-actions); prepare them before deployment, not during it.

![Copilot Managed Runtime release flow from reviewed Git commit through build and named target to approval, deployment and verified status, under environment governance](../assets/diagrams/cmr-git-to-target.svg)

*Figure 1. CMR uses a Git-native build and target flow: the commit builds once, the named target deploys within the environment boundary, and deployment status is verified.*

## Before you call it deployed

- Deploy a specific pushed commit to `test`, check its data bindings, then deploy that same commit to `prod`.
- Check `ms deployment status` until it says **Succeeded**. Submitted isn't deployed.
- Record the commit, build and deployment IDs, the target and who approved it.
- Pin the CLI version. Preview commands change.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add a Copilot Managed Runtime app](https://alm4dataverse.github.io/stable/usage/copilot-managed-runtime-apps/). Support is **PREVIEW** and experimental. It doesn't manage projects, targets or approvals, and Environment Analysis doesn't inspect overrides.

## References and implementation resources

- [What is Copilot Managed Runtime?](https://learn.microsoft.com/en-us/copilot/managed-runtime/overview) - entry points, user roles, portal and governance inheritance.
- [Projects and application lifecycle management (preview)](https://learn.microsoft.com/en-us/copilot/managed-runtime/projects/overview) - project terms, roles, targets and preview limitations.
- [CLI reference](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/apps/ms-cli-command-reference) - `ms` command groups.

## Related reading

- [Copilot Studio agents](copilot-studio.md): agents that travel in solutions.
- [Approvals and promotion](../approvals-and-promotion.md): what an approval should prove.
- [Settings, connections and secrets](../settings-and-secrets.md): prepare target connections.
