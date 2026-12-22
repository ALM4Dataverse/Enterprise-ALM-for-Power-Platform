---
description: "How to version, validate, deploy and recover Azure infrastructure with Bicep or Terraform safely alongside Dataverse solution releases in enterprise ALM."
---

# Azure infrastructure in ALM

Azure resources that an application depends on aren't Dataverse solution components. Bicep and Terraform carry their own source, state, parameter values and deployment permissions. They need to be ordered relative to solution imports, and a failed deployment doesn't automatically roll them back. If your solution expects an Azure resource to exist, somebody has to make sure it's there first.

## Why infrastructure needs its own deployment contract

Infrastructure changes can outlive a failed release because Azure deployment isn't transactional with solution import. Typical problems include:

- Terraform state or plan files end up in source control or a build artefact, exposing sensitive values or causing concurrent runs to corrupt state.
- Environment-specific subscription IDs, location, parameters or secrets are written into shared files.
- A pipeline uses a broad credential instead of a least-privilege identity.
- A module changes before a dependent solution is ready, or runs after import when the solution expected it first.

## Which changes must precede import?

**Keep modules in version control and state remote.** Store Bicep files or Terraform root modules in Git, pin Terraform plugin and CLI versions, and use a protected remote state backend with locking and separate state for each target. Never package Terraform state, plans, variable files or credentials as deployment assets. State files aren't release artefacts, and they've got no business in a package.

**Pass target values from CI configuration.** Reference environment variable names in configuration and supply their values from Azure DevOps variable groups or GitHub environment settings. Keep subscription IDs, resource group names, locations and secrets out of the shared repository config. The same module should work everywhere; only the values should change.

**Validate before deploying.** Run Bicep lint or validation and Terraform format, init and validate against pinned tool versions during the build. Review plans for production before applying. Use a disposable non-production target for integration checks. A plan you haven't read isn't validation.

**Use least-privilege federated or managed identities.** Grant the pipeline identity only the roles and scope needed for the configured modules. Keep state storage and recovery ownership explicit, and record which module version and parameter set reached each environment.

**Order infrastructure relative to solutions.** Deploy prerequisites before solution import; run dependent Azure or DNS changes after as appropriate. Test reruns and partial failures, because Azure changes may already have applied when a later step fails. A failed pipeline doesn't mean Azure quietly undid everything for you.

![Release order showing infrastructure deployed and verified before the Dataverse solution import, with separate non-transactional failure and recovery paths](../assets/diagrams/infrastructure-and-solution-order.svg)

*Figure 1. Deploy and verify Azure infrastructure before solution import; the two layers have separate state, tooling and recovery paths.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse brings Azure infrastructure into the same release as your Power Apps. It validates Bicep modules with `az bicep` or runs Terraform init and validate at BUILD, then applies modules before solution imports at DEPLOY, so infrastructure is promoted with the build that needs it.

To configure this, add each module in guided setup's infrastructure-modules step (or under top-level `modules` in `alm-config.psd1`) with its `type`, repository `path` and `scope`, and list local dependencies in `assets`. Parameters name CI environment variables rather than holding values. Deployments are non-transactional, so review partial changes before retrying; state and credential files are filtered from assets. For more information see [adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Publish the reviewed Bicep or Terraform module with the build. Generate a separate plan for each target using its protected parameters and remote state. For Terraform, store the saved plan in restricted, short-lived storage. It can contain secrets. Give reviewers a sanitised change summary tied to the plan digest, build, target and state.

In Azure DevOps, gate the apply stage with checks on the deployment environment. In GitHub Actions, use a separate job with required reviewers on its environment where supported. Configure the check after planning. Starting a workflow manually cannot approve a plan it hasn't produced yet.

Verify the plan identity, then apply that saved plan under the backend lock. If state or relevant live resources have changed, stop, regenerate and seek a new decision. For Bicep, check the target and review the proposed changes again if inputs drift. A failed solution import doesn't undo infrastructure writes.

## References and implementation resources

- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Bicep CLI deployment guide](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-cli) and [Bicep file structure](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/file) - Bicep authoring and deployment.
- [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview) and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) - Terraform workflow and remote state.
- [Azure CLI authentication](https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli) and [Azure role-based access control](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview) - deploying with least-privilege identities.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - avoiding long-lived cloud credentials in CI.
- [Integrate Bicep with Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) and [Deploy Bicep files with GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) - platform pipeline examples.
- [GitHub Actions for Azure](https://learn.microsoft.com/en-us/azure/developer/github/github-actions) - GitHub-based Azure deployment options.

## Related reading

- [Dependencies and pinning in Power Platform ALM](../dependencies-and-pinning.md)
- [Promoting one build through ordered environments in Power Platform](../approvals-and-promotion.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
