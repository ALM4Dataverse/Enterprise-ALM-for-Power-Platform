---
description: "How to version, validate, deploy and recover Azure infrastructure with Bicep or Terraform safely alongside Dataverse solution releases in ALM."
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

## Implementation by approach

=== "ALM4Dataverse"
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

=== "Custom Azure DevOps pipeline"

    Start with the [custom Azure DevOps pipeline baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline).

    Deploy prerequisite infrastructure before the solution import and dependent changes after it, using ordered stages in the deployment pipeline or a separate dependent pipeline. Run `az deployment group create` or Bicep/Terraform tasks with the reviewed module from the release artefact, store Terraform state in an Azure Storage backend with locked access, and record the deployment outputs. Don't run infrastructure changes from a developer workstation against production.

    ```yaml
    - task: AzureCLI@2
      inputs:
        azureSubscription: contoso-test-azure
        scriptType: bash
        scriptLocation: inlineScript
        inlineScript: az deployment group create --resource-group $(RESOURCE_GROUP) --template-file release/infra/main.bicep --parameters environment=$(ENVIRONMENT)
    ```

=== "Custom GitHub Actions workflow"

    Start with the [custom GitHub Actions workflow baseline](../implementation-setup.md#custom-github-actions-workflow-baseline).

    Deploy prerequisite infrastructure in a dedicated job before solution import and dependent changes after it, or in a separate workflow. Sign in to Azure with short-lived OIDC credentials and run `az deployment group create`, Bicep or Terraform from the reviewed release artefact:

    ```yaml
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: actions/download-artifact@<commit-sha>
        with:
          name: release-${{ github.sha }}
      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      - run: az deployment group create --resource-group "${{ vars.RESOURCE_GROUP }}" --template-file release/infra/main.bicep --parameters environment="${{ vars.ENVIRONMENT }}"
    ```

    Use a remote Terraform backend with state locking, and put `plan` and `apply` in separate jobs so the reviewed plan is the one applied.

## References and implementation resources

- [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Bicep CLI deployment guide](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-cli) and [Bicep file structure](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/file) - Bicep authoring and deployment.
- [Terraform on Azure overview](https://learn.microsoft.com/en-us/azure/developer/terraform/overview) and [Terraform backends](https://developer.hashicorp.com/terraform/language/backend) - Terraform workflow and remote state.
- [Azure CLI authentication](https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli) and [Azure role-based access control](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview) - deploying with least-privilege identities.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - avoiding long-lived cloud credentials in CI.
- [Integrate Bicep with Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) and [Deploy Bicep files with GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) - provider pipeline examples.
- [GitHub Actions for Azure](https://learn.microsoft.com/en-us/azure/developer/github/github-actions) - GitHub-based Azure deployment options.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [SharePoint templates and site artefacts in ALM](sharepoint-templates.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Approvals, promotion and recovery](../approvals-recovery.md)
- [Security, governance and operations](../security-governance.md)
