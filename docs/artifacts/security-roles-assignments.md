---
description: "How to ship Dataverse security role definitions and apply environment-specific role, team, column security profile and membership assignments in ALM."
---

# Security roles, teams and assignments in ALM

Solution packages can carry security role definitions and column security profiles, but
they can't carry the users, teams and business-unit-specific principals that exist only in
each target environment. Those assignments are environment configuration. Applying them
explicitly after deployment closes the gap between shipped definitions and usable access.
Without that step, you've shipped the roles but nobody can use them.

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

## Techniques that work across tools

**Ship definitions in the solution; apply assignments in a controlled step.** Keep role
and profile definitions managed inside the solution. Apply target-specific field security
or role assignments and owner-team memberships through an explicit, repeatable deployment
step after the solution exists. You want definitions to travel and assignments to be
deliberate.

**Prefer group-based membership.** Use Microsoft Entra security groups or group teams for
stable membership where supported, so user changes happen in Entra ID rather than in each
Dataverse environment. Use business units deliberately for business-unit-specific roles.

**Follow least privilege.** Avoid granting System Administrator to deployment or
application identities. Grant only the roles and scope needed for the application and
process owners, then review effective permissions and inherited access. A deployment
identity with too much access is a security incident waiting to happen.

**Make assignments idempotent and ordered.** Support add versus replace semantics where
needed, leave unmanaged roles alone unless a rule explicitly manages them, and remember
that assignments run after data and post-deployment hooks that may create required teams.
Never create or delete system-managed default teams through data tooling.

**Verify after deployment.** Check effective permissions, column security profiles, team
memberships and process-owner access in the target environment. Record what was assigned
without exposing personal data in broad logs. A role assigned in a pipeline log isn't the
same thing as a permission that works.

## How common approaches handle security assignments

| Approach | What it covers | Main boundary |
| --- | --- | --- |
| Manual environment administration | Administrators assign roles, profiles and team membership | Error-prone repetition, weak audit and environment drift |
| Built-in solution deployment | Ships role and profile definitions inside solutions | Does not assign environment-specific principals automatically |
| Custom scripts or hooks | Automate assignments with Dataverse APIs or PowerShell | Team owns idempotency, ordering, permission checks and error handling |
| ALM4Dataverse | Declarative `securityAssignments` applied after deployment | Does not create users, roles, profiles or connections; those remain administration |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse supports optional `securityAssignments` in `alm-config.psd1`. Assignments
apply environment-specific Dataverse security after configured data and the `postDeploy`
hook, so teams created by data or a hook can exist before assignment rules run. That
ordering matters — assigning a team before it exists is never going to work.

The configuration supports adding roles, replacing direct roles in one business unit,
removing listed roles, assigning column security profiles and adding users to owner teams.
It doesn't create users, teams, roles, column security profiles or connections, and it
doesn't remove a team, role or profile. Those remain environment administration, and
pretending otherwise just moves the problem.

Prefer Entra group teams for stable membership; their membership is managed outside this
configuration. Default/system-managed teams are rejected rather than modified, and
deployment roles should avoid broad grants such as System Administrator. Guided setup
includes a **Configure security assignments** editor, and Environment Analysis reports
direct role, column security profile and owner-team differences while marking inherited
membership as unassessed.

See [Security assignments](https://alm4dataverse.github.io/stable/usage/security-assignments/),
[Configure security assignments in guided setup](https://alm4dataverse.github.io/stable/setup/security-assignments/) and
[`securityAssignments` reference](https://alm4dataverse.github.io/stable/config/alm-config/#security-assignments).

</aside>

## References and custom-pipeline building blocks

- [Security roles and privileges](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) and [Column security](https://learn.microsoft.com/en-us/power-platform/admin/field-level-security) - Dataverse security model.
- [Business units](https://learn.microsoft.com/en-us/power-platform/admin/create-edit-business-units) and [Teams](https://learn.microsoft.com/en-us/power-platform/admin/manage-teams) - business-unit scope and team types.
- [Microsoft Entra groups and group membership](https://learn.microsoft.com/en-us/entra/fundamentals/concept-learn-about-groups) and [Group teams](https://learn.microsoft.com/en-us/power-platform/admin/manage-teams) - stable membership managed outside Dataverse.
- [Dataverse Web API overview](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview) - programmatic assignment operations.
- [Rnwood.Dataverse.Data.PowerShell](https://github.com/rnwood/Dataverse.Data.PowerShell) - PowerShell record and association operations.
- [Security, governance and operations](../security-governance.md) - supply-chain and permission review practices.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Configuration and reference data](configuration-reference-data.md)
- [Deployment hooks and scripts](deployment-hooks-scripts.md)
- [Security, governance and operations](../security-governance.md)
- [Deployment settings, connections and identities](../deployment-settings.md)
