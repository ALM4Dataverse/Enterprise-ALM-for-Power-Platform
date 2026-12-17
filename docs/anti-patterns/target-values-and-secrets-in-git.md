---
description: "Why committing target values, connection IDs and secrets to Git leaks credentials and breaks deployments, and where those values really belong."
---

# Target values and secrets in Git

Someone needs the production connection ID or a client secret to get the pipeline working, so they commit it "just for now". Or the deployment settings file gets real values checked in because that's what the template looked like. It works, the pipeline goes green, and months later a security review finds credentials in repository history.

I've seen this in careful teams. The pipeline needs a value, the value is in front of you and the repository is right there. Once a secret is committed, deleting the line isn't the end of it.

## Why teams fall into it

Early on, there's no obvious place for environment-specific values. Deployment settings are a plain JSON file with keys and defaults, so it's natural to fill it in and commit it. Copying the working file from development to production seems easier than building an overlay.

A few beliefs keep it going: a private repository feels safe, it's "only the test tenant for now", and moving the value later will take five minutes. Then production values join the same file, one secret serves every environment, and nobody owns rotation.

## What it costs

The security cost comes first. Anyone who can read the repository can read the secret: current staff, contractors, anyone with a fork or clone, and any job or log that prints it. If that identity is shared across environments, one leak reaches all of them. Removing the value in a later commit doesn't remove it from history, and rewriting history is disruptive and doesn't touch existing copies. Treat the credential as compromised: revoke and rotate it.

Operationally, committed values drift from the environment, so a connection reference points at a deleted connection or a test URL ends up in production. Rotating a secret becomes a code change and a rebuild. And a security reviewer who finds credentials in source will fail the review, rightly.

## How to spot it

- Deployment settings files contain real connection IDs, URLs, process owner addresses or client secrets.
- Secrets appear in config files, hook defaults, environment variable defaults, `.env` files or pipeline YAML.
- One secret is used in test and production, with a long expiry and no named owner.
- Secret scanning has blocked a commit, or is alerting on an old one.
- Someone says "we'll move it out of the repo after go-live", or production URLs are hard-coded in scripts and tests.

## How to fix it

Keep the template and defaults in Git so reviewers see what the application expects. Move target values into the CI platform's environment-scoped store: GitHub environment or organisation variables and secrets, or Azure DevOps variable groups and service connections, optionally backed by Key Vault. Render the settings file at deployment from the template, and validate every key and connection before importing.

Use workload identity federation where you can, so there's no stored secret. Where client secrets remain, give each environment its own, record an owner and expiry, and rotate with an overlap. Enable secret scanning and push protection. If a secret leaks, revoke and replace it immediately and review audit logs; deleting the line isn't enough. See [deployment settings](../deployment-settings.md), [security and governance](../security-governance.md) and [source control](../source-control.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Use the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) for shared setup. Map connection references with `DataverseConnRef_*` variables and pass sensitive values through each stage's `secrets-json` input so composite actions receive only the selected secrets; deployment validates resolved values before changing the target. ALM4Dataverse doesn't configure Key Vault, Conditional Access or DLP, set expiry policy, decide who reads each environment's secrets or act as a secret scanner. Its build checks are guard rails, so review hook output and configuration data like code, and keep secret scope, rotation, access reviews and history cleanup as your responsibility; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Use the [custom Azure DevOps baseline](../implementation-setup.md#custom-azure-devops-pipeline-baseline) for shared setup. Keep only the deployment settings template and key names in Git. Add secret scanning and a pull-request check that rejects populated connection IDs, tokens, passwords or client secrets, and avoid echoing the rendered settings file. If a secret has ever been committed, rotate it: deleting the line or rewriting history doesn't make the exposed credential safe.

=== "Custom GitHub Actions workflow"

    Use the [custom GitHub Actions baseline](../implementation-setup.md#custom-github-actions-workflow-baseline) for shared setup. Enable secret scanning and push protection, add a validation step that rejects accidentally committed connection IDs or populated settings files, and never print or upload the rendered settings as a workflow artefact. Keep only non-sensitive configuration defaults in repository variables. If a secret is exposed, rotate it, review access and remove it from history according to your incident process.

## References and implementation resources

- [Pre-populate connection references and environment variables](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — the deployment settings file format.
- [Environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [connection references](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) — what the solution defines versus what the target supplies.
- [Azure Pipelines variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups) and [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — target configuration and credentials in Azure DevOps.
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) and [variables](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables) — scoped configuration in GitHub.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — short-lived credentials without stored secrets.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — task and action inputs that consume deployment settings.
- [About secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) and [push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection) — catching committed secrets early.
- [GitHub secrets](https://alm4dataverse.github.io/stable/config/github-secrets/) and [Azure DevOps environment variable group](https://alm4dataverse.github.io/stable/config/azdo-environment-variable-group/) — ALM4Dataverse target configuration.
- [Rotate credentials and review access](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — rotation guidance.

## Related reading

- [Editing production directly](editing-production-directly.md)
- [Broad, long-lived pipeline credentials](broad-long-lived-credentials.md)
- [Rebuilding for every environment](rebuilding-for-every-environment.md)
- [Desktop zip releases](desktop-zip-releases.md)
- [Power Platform ALM principles](../principles.md)
- [Dataverse deployment settings, connections, and identities](../deployment-settings.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
- [Power Platform source control and repository structure](../source-control.md)
- [Power Platform deployment approvals, promotion, and recovery](../approvals-recovery.md)
