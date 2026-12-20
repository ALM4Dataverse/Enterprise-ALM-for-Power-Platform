---
description: "How to version, validate, deploy and recover Azure infrastructure with Bicep or Terraform safely alongside Dataverse solution releases in enterprise ALM."
---

# Azure infrastructure in ALM

Azure resources that an application depends on aren't Dataverse solution components.
Bicep and Terraform carry their own source, state, parameter values and deployment
permissions. They need to be ordered relative to solution imports, and a failed deployment
doesn't automatically roll them back. If your solution expects an Azure resource to exist,
somebody has to make sure it's there first.

## Why infrastructure needs its own deployment contract

Infrastructure changes can outlive a failed release because Azure deployment isn't
transactional with solution import. Typical problems include:

- Terraform state or plan files end up in source control or a build artefact, exposing
  sensitive values or causing concurrent runs to corrupt state.
- Environment-specific subscription IDs, location, parameters or secrets are written into
  shared files.
- A pipeline uses a broad credential instead of a least-privilege identity.
- A module changes before a dependent solution is ready, or runs after import when the
  solution expected it first.

## Techniques that work across tools

**Keep modules in version control and state remote.** Store Bicep files or Terraform root
modules in Git, pin provider and CLI versions, and use a protected remote state backend
with locking and separate state for each target. Never package Terraform state, plans,
variable files or credentials as deployment assets. State files aren't release artefacts,
and they've got no business in a package.

**Pass target values from CI configuration.** Reference environment variable names in
configuration and supply their values from the provider's variable groups or environment
settings. Keep subscription IDs, resource group names, locations and secrets out of the
shared repository config. The same module should work everywhere; only the values should
change.

**Validate before deploying.** Run Bicep lint or validation and Terraform format, init and
validate against pinned tool versions during the build. Review plans for production before
applying. Use a disposable non-production target for integration checks. A plan you haven't
read isn't validation.

**Use least-privilege federated or managed identities.** Grant the pipeline identity only
the roles and scope needed for the configured modules. Keep state storage and recovery
ownership explicit, and record which module version and parameter set reached each
environment.

**Order infrastructure relative to solutions.** Deploy prerequisites before solution
import; run dependent Azure or DNS changes after as appropriate. Test reruns and partial
failures, because Azure changes may already have applied when a later step fails. A failed
pipeline doesn't mean Azure quietly undid everything for you.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

Declare infrastructure in top-level `modules` entries with explicit type, path, scope and
parameters. Parameters name CI environment variables rather than storing values in
`alm-config.psd1`; optional parameters with declared defaults can be omitted when the
variable is absent. Supply subscription, resource group and location values from the target
environment, and list local module dependencies in `assets` so they are staged into the
artefact.

BUILD validates Bicep and runs Terraform init and validate, then records resolved tool
versions in the artefact's dependency lock. DEPLOY runs configured modules before solution
imports using Azure CLI or Terraform. Deployment isn't transactional, so failed runs can
leave partial resource changes that need review before retrying. Environment Analysis
performs plan-only infrastructure assessment, and files such as Terraform state, variable
files and credential patterns are filtered from assets.

See [Adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/),
[Configure Bicep and Terraform modules in guided setup](https://alm4dataverse.github.io/stable/setup/infrastructure-modules/),
[Bicep and Terraform modules reference](https://alm4dataverse.github.io/stable/config/alm-config/#bicep-and-terraform-modules) and
[Script dependencies](https://alm4dataverse.github.io/stable/config/alm-config/#script-dependencies).

## Capability and extension comparison

ALM4Dataverse is the primary route this guide implements for Azure infrastructure releases.
The custom routes are compared here on the provider primitives they already provide and
what you would have to build and maintain to match ALM4Dataverse's configuration-driven
module validation, build-once packaging, pinned tool records, target value mapping,
ordering relative to solution import, plan-only assessment, approvals, evidence and
verification.

### Custom Azure DevOps pipeline

Azure Pipelines provides numbered artefacts, ordered stages, environments with approvals
and checks, exclusive locks, variable groups, Key Vault-backed secret groups, federated
service connections and task pinning. Matching ALM4Dataverse requires building and
maintaining shared templates that validate Bicep and Terraform modules during BUILD and
record resolved tool versions in the artefact, package local module dependencies, deploy
prerequisite infrastructure before the solution import and dependent changes after it
using the reviewed module from the release artefact, keep Terraform state in a protected
Azure Storage backend with locked access, map subscription, resource group, location and
other target values from environment-scoped configuration, provide plan-only assessment
and review steps where required, and record deployment outputs and evidence so
infrastructure changes never run from a developer workstation against production.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, composite actions, protected environments with required
reviewers, environment-scoped variables and secrets, OIDC federation, rulesets and run
artefacts or Releases. Matching ALM4Dataverse requires building and maintaining reusable
workflows that validate and package modules in the release artefact, sign in to Azure with
short-lived OIDC credentials, deploy prerequisite infrastructure in a dedicated job before
solution import and dependent changes after it using the reviewed artefact, keep Terraform
state in a remote backend with locking and separate plan and apply jobs so the reviewed
plan is the one applied, map target values from environment variables, pin every action to
a full commit SHA, and retain deployment outputs, assessment and evidence as run
artefacts.

## References and implementation resources

- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Bicep CLI deployment guide](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-cli) and [Bicep file structure](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/file) - Bicep authoring and deployment.
- [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview) and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) - Terraform workflow and remote state.
- [Azure CLI authentication](https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli) and [Azure role-based access control](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview) - deploying with least-privilege identities.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - avoiding long-lived cloud credentials in CI.
- [Integrate Bicep with Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) and [Deploy Bicep files with GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) - provider pipeline examples.
- [GitHub Actions for Azure](https://learn.microsoft.com/en-us/azure/developer/github/github-actions) - GitHub-based Azure deployment options.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Components and platforms](../components-and-platforms.md)
- [Delivery pipeline](../delivery-pipeline.md)
- [Data, assets and hooks](../data-assets-hooks.md)
- [Solutions and packages in ALM](../artifacts/solutions-and-packages.md)
- [SharePoint templates and site artefacts in ALM](sharepoint-templates.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Deployment hooks and scripts](../artifacts/deployment-hooks-scripts.md)
- [Approvals and promotion](../approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
- [Securing the release supply chain](../release-supply-chain.md)
- [Operations and security](../operations.md)
