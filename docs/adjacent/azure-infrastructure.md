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

Declare modules in `alm-config.psd1` under top-level `modules` entries (guided
setup's infrastructure-modules step): explicit `type`, repository `path`, and
`scope`, with parameters naming CI environment variables rather than storing
values in configuration — parameters with declared defaults may be omitted when
the variable is absent. List local module dependencies in `assets` so they stage
into the artefact. BUILD validates (Bicep validate; Terraform init/validate) and
records tool versions; DEPLOY runs modules before solution imports,
non-transactionally, so review partial changes before retrying. Comparison plans
only; state and credential files are filtered from assets. See
[adding Azure resources](https://alm4dataverse.github.io/stable/usage/adding-azure-resources/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Infrastructure as pipeline steps is the most conventional part of this guide — the complexity is ordering and partial failure, not syntax.

```yaml
# Azure DevOps — validate in build, deploy before solutions, expect partial failure
- script: az bicep build --file ./infra/main.bicep
  displayName: Validate Bicep
- script: az deployment group create --resource-group $(ResourceGroup) --template-file ./infra/main.bicep --parameters @./infra/params/prod.json
  displayName: Deploy infrastructure (not transactional with solution import)
```

```yaml
# GitHub Actions — Terraform: init/validate/plan in build, apply in deploy (review the plan)
- run: terraform init -input=false && terraform validate && terraform plan -out=tfplan
  working-directory: ./infra
- run: terraform apply -auto-approve tfplan
  working-directory: ./infra
  if: github.event_name == 'workflow_dispatch'   # apply is a deliberate human-triggered step in most teams
```

Key points: parameters name CI variables, values never live in config files; state lives in a protected remote backend with locking (never packaged, never in the artifact); Bicep/Terraform versions pinned like every other tool. And the admission: infrastructure-before-import ordering plus partial-failure review on retry is runbook discipline no task absorbs.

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
