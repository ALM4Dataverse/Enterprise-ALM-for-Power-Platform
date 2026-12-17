---
description: "Why one broad, long-lived pipeline identity or personal credential puts every environment at risk, and how scoped identities reduce that risk."
---

# Broad, long-lived pipeline credentials

One service principal created during a rushed setup has System Administrator in every environment. Or the deployment uses a maker's personal account because it already had access. Or a personal access token with a two-year expiry sits in a variable group. It works for every pipeline, so nobody changes it.

That convenience is the problem. A credential that can change everything is one whose theft or accident can change everything, and a credential that never expires is one nobody remembers to review.

## Why teams fall into it

Setup is the usual culprit. One app registration, one secret and broad access gets the pipeline working in an afternoon. Doing it properly per environment takes longer and raises questions about app registrations and consent.

Other reasons are familiar:

- A personal account already has access, avoiding the app registration conversation.
- A long expiry feels safe: nobody wants the pipeline to break on holiday.
- Imports need broad Dataverse roles, so the team assumes tenant admin roles are needed too.
- In a small team, one person sets up the pipeline, approves releases, deploys and rotates credentials.
- One credential across every repository avoids duplicating configuration.

## What it costs

The first cost is blast radius. If one token can change every environment, one compromised runner, careless log line or leaked secret affects every environment. A broad personal access token can reach source control. Rotation is miserable: when the secret expires or leaks, you update every environment and repository at once.

Broad permissions make it worse. Global Administrator, Power Platform Administrator and blanket System Administrator rights are high-value targets that automation rarely needs. A service principal with tenant-wide admin can change environments or security settings, which no deployment pipeline should do.

Then accountability. A shared identity leaves audit logs unable to say which person or pipeline acted. A personal account breaks when that person changes role, enables stronger authentication or leaves. And when the same identity can deploy and alter approvals, hooks or workflows, separation of duties is a story.

## How to spot it

- The same app registration, service connection or service principal is used for development, test and production.
- One application user has System Administrator in every environment.
- A pipeline signs in with a person's account or a personal access token.
- Secrets expire years away, or have no known expiry or owner.
- The rotation plan is "we'll deal with it when it breaks", and admin roles were granted "just in case".

## How to fix it

Use a separate identity per environment: an Entra app registration and service principal, a Dataverse application user with only the roles it needs, and a licensed process-owner service account. Test narrower roles against every enabled operation. Prefer workload identity federation, with one credential per environment bound to an exact subject.

Where a client secret or certificate is unavoidable, give each environment its own, record an owner and expiry, and rotate with an overlap: create the new credential, update the secret, verify, remove the old one. Scope secrets to protected environments and the jobs that need them, and protect the workflows, hooks and configuration that run with them. If a credential leaks, revoke it immediately and review audit logs. Keep break-glass admin access separate. See [security and governance](../security-governance.md) and [deployment settings](../deployment-settings.md).

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse recommends workload identity federation over client secrets, creates per-environment application identities during setup, and warns when identities or service accounts are reused. It validates federated credential subjects, supports rotating credentials, and declares job-level token permissions in generated GitHub workflows. GitHub secrets are mapped per environment and only selected secrets reach composite actions; Azure DevOps uses per-environment service connections and variable groups authorised for specific pipelines.

    The limits matter. Standard setup grants the application user System Administrator and System Customizer because imports need broad rights; narrower roles must be tested. It doesn't configure Conditional Access, DLP, tenant admin roles or access reviews, and can't stop a team reusing one identity everywhere. Those choices stay with you; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

=== "Custom Azure DevOps pipeline"

    Create a dedicated Entra application and Dataverse application user per environment, with only the security roles and environment role needed for deployment. Bind it to a Power Platform service connection, prefer workload identity federation where the connection type supports it, and otherwise store the client secret in Key Vault with a short expiry and named rotation owner. Authorise the service connection only for the pipelines and environments that need it.

    Don't use a personal account, a tenant-wide administrator or one shared application across environments. Keep tenant admin operations on a separate identity, audit service connection usage, and remove credentials when a pipeline or environment is retired.

=== "Custom GitHub Actions workflow"

    Use a dedicated Entra application and application user per target, with least-privilege roles. Store credentials only in the protected GitHub environment (not repository-wide secrets), prefer GitHub OIDC with a federated Entra credential scoped to the repository, branch and environment, and use `pac` CLI steps where Power Platform Actions' client-secret authentication doesn't provide federation.

    Grant `id-token: write` only to the deployment job, keep top-level `permissions:` read-only, and don't use personal access tokens or a personal maker account. Set secret expiry, record an owner for rotation, audit environment secret access and remove unused applications and environments.

## References and implementation resources

- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — federating external workloads without stored secrets.
- [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) and [system and application users](https://learn.microsoft.com/power-platform/admin/system-application-users) — how automation identities work in Dataverse.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) — scoping Dataverse permissions.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — pipeline identity and authorisation in Azure DevOps.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) — token scope and federation in GitHub.
- [Deploy pipelines as a service principal or pipeline owner](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup) — delegated deployment identities in Power Platform Pipelines.
- [Rotate credentials and review access](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — planned rotation and review.

## Related reading

- [Target values and secrets in Git](target-values-and-secrets-in-git.md)
- [Editing production directly](editing-production-directly.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
