---
description: "Why one broad, long-lived pipeline identity or personal credential puts every environment at risk, and how scoped identities reduce that risk."
---

# Broad, long-lived pipeline credentials

One service principal created during a rushed setup has System Administrator in every environment. Or the deployment uses a personal account because it already had access. Or a personal access token with a two-year expiry sits in a variable group. It works for every pipeline, so nobody changes it.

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

Where a client secret or certificate is unavoidable, give each environment its own, record an owner and expiry, and rotate with an overlap: create the new credential, update the secret, verify, remove the old one. Scope secrets to protected environments and the jobs that need them, and protect the workflows, hooks and configuration that run with them. If a credential leaks, revoke it immediately and review audit logs. Keep break-glass admin access separate. The [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline) is this book's primary enterprise route and creates separate identities per environment; any custom route must preserve the same separation of identities and owners. See [security and governance](../security-governance.md) and [deployment settings](../deployment-settings.md).

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse recommends workload identity federation over client secrets, creates per-environment application identities during setup, and warns when identities or service accounts are reused. It validates federated credential subjects, supports rotating credentials, and declares job-level token permissions in generated GitHub workflows. GitHub secrets are mapped per environment and only selected secrets reach composite actions.

Standard setup grants the application user System Administrator and System Customizer because imports need broad rights; narrower roles must be tested. It doesn't configure Conditional Access, DLP, tenant admin roles or access reviews, and can't stop a team reusing one identity everywhere. Those choices stay with you; see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise implementation route in this book. The custom routes below are compared on their providers' native capabilities and on what you would have to build and maintain to match ALM4Dataverse, not as full peer implementations; the [tools and building blocks catalogue](../tools-and-building-blocks.md) lists the provider primitives involved.

### Custom Azure DevOps pipeline

Azure DevOps service connections support workload identity federation, and variable groups and pipeline permissions scope which jobs can reach credentials; Microsoft Power Platform Build Tools tasks deploy using the connection you authorise. To match ALM4Dataverse, you would have to design and maintain per-environment app registrations, service connections and Dataverse application users, check that federated credential subjects are correct, detect and warn about reused identities or service accounts, build credential rotation and retirement procedures, keep tenant administrator operations on a separate identity, and audit service connection use. The pipeline primitives provide the mechanism, but identity lifecycle and separation of duties remain work you own.

### Custom GitHub Actions workflow

GitHub Actions supports OpenID Connect workload identity federation, environment-scoped secrets and variables, and job-level token permissions; GitHub Actions for Microsoft Power Platform supplies deployment actions that run with those credentials. To match ALM4Dataverse, you would have to generate and maintain per-environment application identities and federated credentials, map secrets per environment so only selected secrets reach reusable actions, restrict and audit environment secret access, validate credential subjects, detect reused identities, and support rotation and cleanup of unused applications and environments. You would also need to keep job permissions least-privilege in every generated workflow rather than relying on repository defaults.

## References and implementation resources

- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) — federating external workloads without stored secrets.
- [Manage application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) and [system and application users](https://learn.microsoft.com/power-platform/admin/system-application-users) — how automation identities work in Dataverse.
- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) — scoping Dataverse permissions.
- [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints) — pipeline identity and authorisation in Azure DevOps.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) — token scope and federation in GitHub.
- [Rotate credentials and review access](https://alm4dataverse.github.io/stable/usage/updating/#rotate-credentials-and-review-access) — planned rotation and review.

## Related reading

- [Target values and secrets in Git](target-values-and-secrets-in-git.md)
- [Editing production directly](editing-production-directly.md)
- [Approval after deployment or automatic approval](approval-after-deployment.md)
- [Unmanaged customisations downstream](unmanaged-customizations-downstream.md)
- [Power Platform ALM principles](../principles.md)
- [Power Platform ALM security, governance, and operations](../security-governance.md)
