---
description: "Standard ALM4Dataverse setup baseline for enterprise Power Platform delivery, with capability and extension comparisons for custom provider pipelines."
---

# Standard ALM4Dataverse implementation setup

This guide uses **Enterprise ALM for Power Platform: Using ALM4Dataverse**, and
ALM4Dataverse is the primary enterprise route it implements in depth. This page is the
shared baseline that every chapter's **Implementation with ALM4Dataverse** section links
to. It covers the setup, identity, configuration, packaging, approval and evidence
patterns that repeat across the guide. Individual chapters then add only the notes,
configuration, commands and quirks that matter for their topic.

Custom Azure DevOps pipelines and custom GitHub Actions workflows are covered as
alternatives on capability and extension terms. Provider primitives such as YAML
pipelines, environments and actions are real building blocks, but they aren't a complete
Power Platform ALM implementation. The comparison at the bottom of this page summarises
what each provider offers and what you would have to build or extend to match the
ALM4Dataverse baseline. For the wider choice, see [Approaches compared](approach-comparison.md) and, under
[Foundations](foundations.md), [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md).

Use this page when you are starting an ALM4Dataverse application repository, reviewing a
repository someone else built or deciding where a provider control still belongs. It does
not replace the [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/),
the [automated setup guide](https://alm4dataverse.github.io/stable/setup/automated-setup/)
or the [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Shared release contract

ALM4Dataverse implements the same release contract in every application repository:

- Work happens in standard Dataverse solutions with a custom publisher and prefix, kept
  unmanaged in development and built into managed packages for downstream targets.
- One reviewed source commit produces one immutable numbered package. Promotion selects
  that package and never rebuilds it in a deployment stage.
- Connection references and environment variables carry target-specific values.
  Connections are created, consented and shared in the target environment before
  deployment; deployment supplies their IDs.
- Credentials, target connection IDs and environment values stay in the provider's
  environment-scoped configuration, never in source or logs. Deployment settings files are
  rendered from a committed template at deploy time.
- Approval happens before a production deployment runs. Provider logs, deployment history,
  test results and a verified smoke check are retained as evidence.
- Tooling, actions and tasks are pinned where they execute, and deployment jobs run with
  only the permissions and secrets they need.
- Non-solution content that the application depends on, such as configuration data,
  Fabric and Power BI workspaces, Azure modules, SharePoint templates and hooks, travels
  through the same build identity and ordered deployment path.

The rest of the guide expands those rules for each topic: [repository structure](repository-structure.md),
[build process](build-process.md), [release artefact management](artifact-management.md),
[settings and secrets](settings-and-secrets.md),
[connections and connection references](connections-and-connection-references.md),
[deployment identities](deployment-identities.md), [testing and validation](testing-validation.md),
[approvals and promotion](approvals-and-promotion.md) and [recovery](recovery.md).

## ALM4Dataverse baseline

ALM4Dataverse is shared automation for Azure DevOps and GitHub Actions configured from an
application repository. Guided setup or manual setup writes `alm-config.psd1`, generates
the provider callers and imports or references the shared automation repository. The
application repository holds configuration, unpacked solutions, optional data and assets,
hooks and generated callers; the shared repository holds the reusable implementation and
is pinned by `repository` and `ref`. Treat an upgrade of that shared reference as a reviewed
dependency change.

Setup changes the delivery system itself — configuration, generated callers and identities — so it deserves the same discipline as application change: preview the result before applying it, review the diff, and pin the version you actually tested. Guided setup is version-aware: it reads the shared version your configuration names and
offers to keep that fixed version, upgrade and pin to a newer one, or keep following a
moving branch, with preview refusing settings the selected version can't understand. The
`alm4d` CLI exposes the same choices (`--pin-to`, `--upgrade-to`, `--keep-floating`) for
scripted setup; see [dependencies and pinning](dependencies-and-pinning.md). On Windows, the
ALM4Dataverse Setup and Dashboard tool for Power Platform ToolBox and XrmToolBox runs the
same guided setup from a pinned, checksum-verified release, with a preview-before-apply
gate and no automatic rollback if apply fails part-way. That's an onboarding route, not a
deployment mechanism; see [tools and building blocks](tools-and-building-blocks.md).

The configured operations map to the release lifecycle:

- **EXPORT** writes configured solutions and optional data or sites from development into a
  branch, updates changed solution versions and commits source. It owns `solutions/`, so
  don't hand-edit that tree.
- **BUILD** creates a numbered package with managed and unmanaged solutions, assets, data,
  deployment scripts, dependency lock and `build-version.json`. Optional Solution Checker
  and deployment validation run here; deployment never runs BUILD.
- **DEPLOY** selects an exact successful build, resolves target values and identity, and
  installs managed packages by default in dependency order. It applies connections,
  environment values, process ownership, deployment settings, data, hooks, infrastructure,
  security assignments, Fabric workspaces, SharePoint templates and post-deployment
  verification.
- **IMPORT** installs the current branch unmanaged into a development environment for
  seeding or synchronisation; keep it off production paths.
- **COMPARE** runs read-only Environment Analysis as a **PREVIEW** feature whose results
  may be incomplete or incorrect. It doesn't run hooks or change the environment and
  reports areas it cannot compare, such as live Fabric workspace definitions.

Each branch lists its development environment, optional BUILD validation environment and
ordered deployment targets in configuration. Guided setup discovers connection references
and environment variables in selected solutions and accepts values for each target:
non-sensitive values go to provider variables and sensitive values to provider secrets.
Azure DevOps uses `Environment-<name>` variable groups and a Power Platform service
connection; the default `ALM4DataverseSetConnectionVariables@1` task supports workload
identity federation (WIF) and client secret, while Build Tools task mode supports client
secret only. Since v1.41.0, `environmentValueSources` can instead read target values from a
repository file or Azure Key Vault; see [settings and secrets](settings-and-secrets.md#how-alm4dataverse-approaches-this).
GitHub uses environment variables
and explicitly mapped secrets passed through each stage's `secrets-json` input, with OIDC
or an application secret according to the generated workflow.

Provider environment controls still supply approvals and locks. Setup can create an
approvers team for Azure DevOps or GitHub `environment-approval` mode where the plan
supports it; GitHub plans without private-repository approvals can use `manual-gate-tag`
mode, which records stage order rather than independent approval. Keep branch policies or
rulesets in the provider and review generated callers and shared-version updates.
ALM4Dataverse doesn't create environments, choose roles, create or share connections,
configure every tenant policy or guarantee recovery. The
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
page sets out the split.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](#alm4dataverse-baseline) as the starting point for every
chapter. Configure the application in `alm-config.psd1`, discover per-environment values
through guided setup and `alm4d value` commands, and keep shared repository pins and
generated callers under review. Chapters add only the ALM4Dataverse keys, hooks, commands
or limits that differ for their topic, and link to the relevant ALM4Dataverse reference for
the rest.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider
routes are compared here for capability only: what the provider and Microsoft's Power
Platform tooling give you natively, and what you would have to extend or build to reach
the ALM4Dataverse baseline. They are valid options when you need a control that
ALM4Dataverse doesn't provide, but they shift implementation and maintenance onto your
team. See [Tools and building blocks](tools-and-building-blocks.md) for the provider tasks,
actions and community tools involved.

### Custom Azure DevOps pipeline

<span id="custom-azure-devops-pipeline-baseline"></span>

Azure DevOps provides the orchestration platform: Azure Repos and branch policies, YAML
pipelines, pipeline templates, environments with approvals, checks and exclusive locks,
variable groups and Key Vault-backed groups, service connections, pipeline artefacts,
retention policies and deployment history. Microsoft's Power Platform Build Tools tasks
and the Power Platform CLI add solution export, pack, check, import, upgrade, data, portal
and environment operations.

What isn't built in is the Power Platform ALM layer that turns those primitives into a
consistent delivery process. To match the ALM4Dataverse baseline you would have to build
and maintain:

- branch-to-environment mapping, generated caller pipelines and configuration validation;
- build-once package numbering, dependency ordering, artefact manifests and dependency
  locks, without rebuilding during deployment;
- deployment-settings rendering and target-specific connection, environment value,
  process-owner and security-assignment handling;
- ordered handling for configuration data, Fabric and Power BI workspaces, Azure
  infrastructure, SharePoint templates and deployment hooks, including packaging and
  retry safety;
- validation gates, evidence reporting, drift comparison equivalent to Environment
  Analysis and a setup workflow that keeps configuration, callers and shared templates in
  step as capabilities are added.

You can extend Azure DevOps with your own shared YAML templates, scripts and hooks, but
your team owns the implementation, security review and upgrade path.

### Custom GitHub Actions workflow

<span id="custom-github-actions-workflow-baseline"></span>

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and
CODEOWNERS, environments with protection rules and reviewers (depending on plan), secrets
and variables, OpenID Connect federation, artefacts, Releases and run history. Microsoft's
Power Platform Actions and the Power Platform CLI provide the same broad solution, data,
portal, check and backup operations as the Azure DevOps tasks.

What isn't built in is the Power Platform ALM layer. To match the ALM4Dataverse baseline
you would have to build and maintain:

- reusable workflows and composite actions for export, build, deployment and validation,
  including branch and environment mapping and configuration validation;
- immutable build numbering, dependency-ordering logic, manifests, dependency locks and
  proof that deployment jobs never repack source;
- target-settings rendering, connection and environment value handling, process owner and
  security assignment steps, plus ordered Fabric, infrastructure, SharePoint, data and
  hook deployment;
- evidence retention, a drift comparison equivalent to Environment Analysis, and honest
  plan-aware approval gates where GitHub can't enforce required reviewers;
- setup and configuration tooling, plus a maintenance process for pinned actions,
  reusable workflow versions and your own scripts.

GitHub Actions is a strong provider foundation, especially for organisations already on
GitHub, but a custom workflow is an engineering product you own rather than a finished
Power Platform ALM implementation.

## References and implementation resources

- [Application lifecycle management (ALM) with Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - lifecycle, environments and solution concepts.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - configuration, setup and boundaries.
- [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [Build Tools tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) - provider tasks and authentication.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [available GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-available-actions) - provider actions and authentication.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [`pac solution` reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - command-line operations.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops), [Azure Pipelines approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) - Azure DevOps controls.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), [GitHub deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) and [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) - GitHub controls and federation.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools used as building blocks across the guide.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md)
- [Approaches compared](approach-comparison.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Tools and building blocks](tools-and-building-blocks.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Deployment identities, authentication and credential lifecycle](deployment-identities.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](recovery.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Glossary](glossary.md)
