---
description: "Standard setup baselines for ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub Actions workflows across the Power Platform Enterprise ALM Bible."
---

# Standard implementation setup by approach

Every chapter in this book has **Implementation by approach** tabs for ALM4Dataverse, a custom Azure DevOps pipeline and a custom GitHub Actions workflow. This page is the shared baseline those tabs link to. It covers the setup, identity, configuration, packaging, approval and evidence patterns that repeat across the book. Individual chapter tabs then add only the notes, commands and quirks that matter for that topic.

Use this page when you are starting a route, reviewing a pipeline someone else built or deciding where to put a provider control. It does not replace the [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), Microsoft's [Power Platform Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) or [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions).

## Shared release contract

All three routes should provide the same basic contract before a chapter's specific quirks matter:

- Work happens in standard Dataverse solutions with a custom publisher and prefix, kept unmanaged in development and built into managed packages for downstream targets.
- One reviewed source commit produces one immutable numbered package. Promotion selects that package and never rebuilds it in a deployment stage.
- Connection references and environment variables carry target-specific values. Connections are created, consented and shared in the target environment before deployment; deployment supplies their IDs.
- Credentials, target connection IDs and environment values stay in the provider's environment-scoped configuration, never in source or logs. Deployment settings files are rendered from a committed template at deploy time.
- Approval happens before a production deployment runs. Provider logs, deployment history, test results and a verified smoke check are retained as evidence.
- Tooling, actions and tasks are pinned where they execute, and deployment jobs run with only the permissions and secrets they need.

The baselines below expand those rules for each route. More detail lives in the chapters that own each concern: [source control](source-control.md), [builds and artefacts](build-and-artifacts.md), [deployment settings](deployment-settings.md), [connections and connection references](connections-and-connection-references.md), [deployment identities](deployment-identities.md), [testing and validation](testing-validation.md) and [approvals and recovery](approvals-recovery.md).

## Standard route baselines

### ALM4Dataverse baseline

ALM4Dataverse is shared automation for Azure DevOps and GitHub Actions configured from an application repository. Guided setup or manual setup writes `alm-config.psd1`, generates the provider callers and imports or references the shared automation repository. The application repository holds configuration, unpacked solutions, optional data and assets, hooks and generated callers; the shared repository holds the reusable implementation and is pinned by `repository` and `ref`. Treat an upgrade of that shared reference as a reviewed dependency change.

The configured operations map to the release lifecycle:

- **EXPORT** writes configured solutions and optional data or sites from development into a branch, updates changed solution versions and commits source. It owns `solutions/`, so don't hand-edit that tree.
- **BUILD** creates a numbered package with managed and unmanaged solutions, assets, data, deployment scripts, dependency lock and `build-version.json`. Optional Solution Checker and deployment validation run here; deployment never runs BUILD.
- **DEPLOY** selects an exact successful build, resolves target values and identity, and installs managed packages by default in dependency order. It applies connections, environment values, process ownership, deployment settings, data, hooks, infrastructure, security assignments and post-deployment verification.
- **IMPORT** installs the current branch unmanaged into a development environment for seeding or synchronisation; keep it off production paths.
- **COMPARE** runs read-only Environment Analysis as a **PREVIEW** feature whose results may be incomplete or incorrect. It doesn't run hooks or change the environment.

Each branch lists its development environment, optional BUILD validation environment and ordered deployment targets in configuration. Guided setup discovers connection references and environment variables in selected solutions and accepts values for each target: non-sensitive values go to provider variables and sensitive values to provider secrets. Azure DevOps uses `Environment-<name>` variable groups and a Power Platform service connection; the extension supports workload identity federation (WIF) and client secret, while Build Tools task mode supports client secret only. GitHub uses environment variables and explicitly mapped secrets passed through each stage's `secrets-json` input, with OIDC or an application secret according to the generated workflow.

Provider environment controls still supply approvals and locks. Setup can create an approvers team for Azure DevOps or GitHub `environment-approval` mode where the plan supports it; GitHub plans without private-repository approvals can use `manual-gate-tag` mode, which records stage order rather than independent approval. Keep branch policies or rulesets in the provider and review generated callers and shared-version updates. ALM4Dataverse doesn't create environments, choose roles, create or share connections, configure every tenant policy or guarantee recovery.

### Custom Azure DevOps pipeline baseline

A custom Azure DevOps pipeline is ordinary Azure Pipelines YAML in a protected repository. Use branch policies and required reviewers on the main branch, and store pipeline templates under review like application code.

- **Identity and configuration.** Create one Power Platform service connection per target environment, bound to a dedicated Entra application and Dataverse application user with least-privilege roles. Prefer workload identity federation where the connection and tenant support it; otherwise keep the client secret in a Key Vault-backed variable group. Keep a separate development connection for export and validation. Store non-sensitive target values in a variable group per environment, authorise each connection and variable group only for the pipelines that need it, and separate build, export and deployment identities.
- **Build once.** Export or sync source in a controlled job, pack managed and unmanaged zips with Power Platform Build Tools tasks or `pac` CLI from the reviewed commit, compute checksums and publish a release artefact with `PublishPipelineArtifact` or a release pipeline resource. Record commit, build ID, solution and tool versions in a manifest. Deployments download that exact artefact and never export or pack.
- **Validate.** Run `PowerPlatformChecker@2` or `pac solution check`, then optionally deploy the package to a disposable or serialised BUILD validation environment. Publish checker logs and test results as artefacts and make the validation job a required branch policy check when it must block merges.
- **Promote.** Use Azure Pipelines **environments** on deployment jobs with approvals, checks and exclusive locks. Approve a specific run and artefact, render `DeploymentSettings.json` from the environment's variables and secrets in the job, and import with `PowerPlatformImportSolution@2`, `UseDeploymentSettingsFile: true` and `DeploymentSettingsFile`. Run `PowerPlatformPublishCustomizations@2` afterwards, set `PublishWorkflows: true` when imported processes should be activated, and use `HoldingSolution: true` with `PowerPlatformApplySolutionUpgrade@2` for staged upgrades.
- **Pin and protect.** Pin Build Tools tasks to the intended major version, record the installed extension version, control extension auto-updates where possible, pin the PAC CLI, PowerShell modules, NuGet packages, Node and build tools, and use reviewed container or agent images. Mask secrets, pass them as environment variables rather than command-line arguments where possible, and avoid storing populated settings files or logs with secrets.
- **Verify and retain.** Add smoke tests after import and upload results. Retain artefacts, run logs, environment deployment history, backup labels and verification results longer than the approval and recovery window. Use a separate admin identity for environment backup, restore, copy or reset and tenant administration.

### Custom GitHub Actions workflow baseline

A custom GitHub workflow lives under `.github/workflows` and uses either Microsoft's Power Platform Actions, direct `pac` CLI steps or both. Protect the default branch with rulesets or branch protection, require pull requests and status checks, and use CODEOWNERS for workflow, template and hook paths.

- **Identity and configuration.** Give each target its own Entra application and Dataverse application user, stored in a GitHub **environment**. Put non-sensitive target URLs and values in environment variables and credentials in environment secrets. Microsoft's Power Platform Actions currently authenticate with `app-id`, `client-secret` and `tenant-id`; use a per-environment application user and rotate its secret. Where you need federation instead of a stored secret, run `pac` CLI steps authenticated with GitHub OpenID Connect (`id-token: write`) and a federated Entra credential. Keep repository-wide secrets out of pull-request jobs and grant only jobs that need federation the `id-token: write` permission.
- **Permissions and supply chain.** Set top-level `permissions:` read-only and grant `contents`, `actions`, `id-token` or `packages` per job only as needed. Pin every action, including Microsoft's and GitHub's, to a full commit SHA and review updates by pull request or dependency automation. Use hosted or ephemeral runners; if you use self-hosted runners, isolate them by trust level and treat their images as part of the release supply chain.
- **Build once.** Check out an explicit commit with `actions/checkout`. Install pinned PAC tooling with `actions-install@v1` or `pac` installation, pack managed and unmanaged packages with `pack-solution@v1` or `pac solution pack`, run `check-solution@v1` or `pac solution check` where gating, and upload a release artefact with `actions/upload-artifact` or attach a durable package to a GitHub Release. Record the commit, run ID, tool versions, checksums and reports in a manifest. Deployment jobs download that exact artefact and never pack source.
- **Validate and promote.** Use a dedicated validation environment or job for disposable deployment validation and test steps. Put `environment:` on deployment jobs so protection rules, reviewers and environment-scoped values apply; use a deployment branch policy and a `concurrency` group per target so releases can't overlap. Render the deployment settings file in the job from environment variables and secrets, then import with `import-solution@v1` using `use-deployment-settings-file: true` and `deployment-settings-file`. Use `upgrade-solution@v1` for staged upgrades and `publish-solution@v1` after import when needed. Required reviewers depend on your GitHub plan; without them, use a separate approval gate or recorded deployment tag and be honest about the separation of duties.
- **Verify and retain.** Run a smoke test with representative user roles and retain workflow logs, environment deployment history, artefacts, checksums, verification output and backup labels. Never upload rendered settings files or log secrets. Keep tenant administrator credentials off deployment workflows and manage environment lifecycle operations with a separate admin identity.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](#alm4dataverse-baseline) as the starting point for every chapter's ALM4Dataverse tab. Configure the application in `alm-config.psd1`, discover per-environment values through guided setup and keep shared repository pins and generated callers under review. Chapter tabs only add the ALM4Dataverse keys, hooks or limits that differ for that topic.

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](#custom-azure-devops-pipeline-baseline) for the service connection, variable group, environment, artefact and approval setup that repeats across pages. Each chapter's Azure DevOps tab adds only the tasks, inputs, ordering rules and quirks for its topic.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](#custom-github-actions-workflow-baseline) for environments, secrets, OIDC, permissions, pinned actions, artefacts and deployment protection that repeats across pages. Each chapter's GitHub Actions tab adds only the actions, inputs, ordering rules and quirks for its topic.

## References and implementation resources

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - lifecycle, environments and solution concepts.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - service connections, pins, task inputs and authentication.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [available GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-available-actions) - action inputs and authentication.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [`pac solution` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - command-line operations for both custom routes.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment settings templates and rendering.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Azure Pipelines approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) - Azure DevOps controls.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), [GitHub deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) - GitHub controls and federation.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - ALM4Dataverse configuration and boundaries.

## Related reading

- [Power Platform Enterprise ALM Bible](overview.md)
- [Power Platform source control and repository structure](source-control.md)
- [Power Platform builds, packages, and release artefacts](build-and-artifacts.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Power Platform deployment approvals, promotion, and recovery](approvals-recovery.md)
- [Power Platform ALM security, governance, and operations](security-governance.md)
- [Power Platform ALM approaches](approaches.md)
- [Glossary](glossary.md)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
