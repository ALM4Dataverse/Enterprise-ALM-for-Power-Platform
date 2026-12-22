---
description: "How to ship Dataverse security role definitions and apply environment-specific role, team, column security profile and membership assignments in ALM."
---

# Security roles, teams and assignments in ALM

Solution packages can carry security role definitions and column security profiles, but they can't carry the users, teams and business-unit-specific principals that exist only in each target environment. Those assignments are environment configuration. Applying them explicitly after deployment closes the gap between shipped definitions and usable access. Without that step, you've shipped the roles but nobody can use them.

## Why security assignments need an explicit step

Security configuration combines components that move with separate things that don't:

- Role and column security profile definitions can ship as solution components, while
  role assignments depend on principals that differ by environment.
- User and team IDs differ across environments, and team names are unique only within a
  business unit.
- Default teams are tied to business units and are system-managed; assigning broad roles
  to deployment identities or modifying default teams can create governance and support
  problems.
- Assignments are additive in many paths, so rerunning or layering them can grant more
  access than intended.

That mix is why security so often ends up as a manual step after a release. It works,
until somebody forgets a role in production or a new team never gets its membership. Then
you're debugging access at the worst possible moment.

## Who should gain or lose access?

**Ship definitions in the solution; apply assignments in a controlled step.** Keep role
and profile definitions managed inside the solution. Apply target-specific field security
or role assignments and owner-team memberships through an explicit, repeatable deployment
step after the solution exists. You want definitions to travel and assignments to be
deliberate.

**Prefer group-based membership.** Use Microsoft Entra security groups or group teams for
stable membership where supported, so user changes happen in Entra ID rather than in each
Dataverse environment. Use business units deliberately for business-unit-specific roles.

**Check effective access.** A supervisor has Reader and Case Reviewer directly in one business unit. Adding Dispatcher leaves both in place. Replacing the direct set with Dispatcher removes both within that scope. Team membership might still grant read access. Check that the supervisor can assign a case but can't read another team's restricted notes.

Keep runtime access separate from broad setup permissions. Test [narrower deployment roles](../deployment-identities.md#least-privilege-and-per-environment-isolation) rather than copying administrative roles to application users who only process cases.

**Make assignments idempotent and ordered.** Support add versus replace semantics where
needed, leave unmanaged roles alone unless a rule explicitly manages them, and remember
that assignments run after data and post-deployment hooks that may create required teams.
Never create or delete system-managed default teams through data tooling.

**Verify after deployment.** Check effective permissions, column security profiles, team
memberships and process-owner access in the target environment. Record what was assigned
without exposing personal data in broad logs. A role assigned in a pipeline log isn't the
same thing as a permission that works.

![Security role and profile definitions travel in the solution, while principals, direct roles, profile assignments and owner-team membership are applied per target after deployment](../assets/diagrams/role-definition-vs-assignment.svg)

*Figure 1. Solution packages carry security definitions; target environments receive principal assignments, profiles and owner-team membership after deployment.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse makes security assignments repeatable across environments. At DEPLOY it applies roles, column security profiles and owner-team membership per target after data and hooks; role and profile definitions still travel inside solutions. ALM4Dataverse creates no principals, so prefer Entra group teams.

To configure this, add each rule in guided setup's **Configure security assignments** step (or under `securityAssignments` in `alm-config.psd1`).

Rules set explicit per-target actions: add a role, replace direct roles in one business unit, remove listed roles, assign column security profiles, or add users to owner teams. Use `excludeEnvironments` wildcards such as `TEST-*` where a rule must not apply. Preview comparison reports assignment differences while marking inherited membership unassessed. For more information see [security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Run a reviewed assignment script after prerequisites in an Azure DevOps deployment job or a protected GitHub Actions job. Resolve the target business unit, team and roles before writing. Abort on missing or ambiguous matches. Show proposed removals separately and require approval for broad replacements.

Compare effective access before and after the change, including inherited roles. Run the same rules twice: the second pass should make no changes. Keep membership of Microsoft Entra groups outside the release script.

## References and implementation resources

- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Column security](https://learn.microsoft.com/en-us/power-platform/admin/field-level-security) - Dataverse security model.
- [Business units](https://learn.microsoft.com/en-us/power-platform/admin/create-edit-business-units) and [Teams](https://learn.microsoft.com/en-us/power-platform/admin/manage-teams) - business-unit scope and team types.
- [Microsoft Entra groups and group membership](https://learn.microsoft.com/en-us/entra/fundamentals/concept-learn-about-groups) and [Group teams](https://learn.microsoft.com/en-us/power-platform/admin/manage-teams) - stable membership managed outside Dataverse.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) - programmatic assignment operations.
- [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/) - PowerShell record and association operations.
- [Power Platform release supply chain security](../release-supply-chain.md) - supply-chain and permission review practices.

## Related reading

- [Deployment identities, authentication, and credential lifecycle](../deployment-identities.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
- [Power Platform ALM governance and operations](../governance-and-operations.md)
