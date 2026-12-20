---
description: "How to build, sign, map and deploy plug-ins, code components and environment-specific Dataverse managed identities safely through Dataverse ALM."
---

# Plug-ins, custom controls and managed identities

Compiled Dataverse components bring extra baggage to a release: language toolchains,
package formats, signing requirements and registration metadata. And a plug-in that calls
Azure resources may also depend on a Dataverse managed identity whose application and
tenant IDs differ by environment. These aren't things to sort out by hand after a solution
import. They belong in your build and deployment contract.

ALM4Dataverse is the primary enterprise implementation route this guide uses for compiled
components and managed identities. Custom Azure DevOps pipelines and custom GitHub Actions
workflows are compared later on native capability and what you would extend to match.

## Why compiled components need deliberate packaging

A plug-in assembly, plug-in package or Power Apps Component Framework (PCF) control only
becomes useful once it's built from source, packaged with the right metadata and
registered in a solution. When that path isn't deliberate, the same failures show up
again and again:

- **Source and package drift.** A developer registers a locally built assembly, but the
  repository doesn't have the matching source, lockfile or signing step.
- **Build output committed or copied blindly.** `bin/`, `obj/` and local SDK folders end
  up in the artefact instead of a deterministic build output.
- **Unsigned or wrongly signed packages.** Signing may be required for production use, and
  a certificate or key must never be stored in the package.
- **Environment-specific identity values.** Application IDs, certificates and Azure role
  assignments shouldn't be baked into the managed solution you share across every
  environment.

## Techniques that work across tools

**Build from repository source.** Keep the project, package references and lockfiles in
version control. Let the pipeline build assemblies, plug-in packages or control bundles
from pinned inputs, then map only the required output into the solution package. If you
can't rebuild it from the repository, can you really call it released?

**Record the mapping.** A mapping from repository build output to the unpacked solution
destination makes the package reproducible and reviewable. Don't treat an unpacked `bin/`
folder or a hand-registered development environment as the source of truth — that's how
source and package drift apart in the first place.

**Sign after build and before packing.** Use the platform's signing tools in the build
stage, supply the certificate and password from protected CI secrets, and keep the private
key out of source and artefacts. Then verify the signed result in a disposable
environment rather than straight in production.

**Test the code before the package.** Run plug-in logic against a fake Dataverse service in unit tests and apply compile-time analyser rules for the recurring patterns — stateless plug-ins, depth checks, filtering attributes — instead of discovering them through a failed registration or a throttled production call. [Unit testing, test doubles and static analysis](../unit-testing-and-static-analysis.md) covers the pattern and its limits.

**Treat identities as environment configuration.** Keep the managed identity record and
component binding versioned inside the solution. Supply the application ID, signing
certificate details and other environment-specific values at deployment, grant Azure
permissions separately for each target, and create each environment's federated identity
credential from the signing certificate and environment ID. Rotate and revoke credentials
deliberately.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse builds mapped components during BUILD from repository-relative paths. A
solution entry can declare `mappings` for plug-in assemblies, plug-in packages or other
unpacked solution files, with a build command and deterministic output mapped into the
package. Guided setup can discover plug-ins and create the mapping, then test the result in a
validation environment.

For managed identities, a solution can declare `managedIdentities` entries with a `name`
matching the Dataverse `managedidentity` record, the target `applicationId`, optional
`tenantId`, `certificatePath` for federated credential reporting and optional `component`
details. The record must be bound to the signed plug-in package or assembly in the solution.
Deployment patches the exported application and tenant IDs before import, then reports the
federated identity credential issuer, audience and subject each target still needs. Managed
identity deployment is available in v1.37.1 and later supported releases and supported moving
branches; earlier fixed versions report configured `managedIdentities` entries as
unsupported, so upgrade before using it. ALM4Dataverse doesn't create Azure resources,
federated identity credentials or Azure role assignments.

See [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/),
[Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/),
[Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/) and
[`managedIdentities`](https://alm4dataverse.github.io/stable/config/alm-config/#managed-identities).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps supplies build agents, pipeline templates, environments with approvals,
variable groups and Key Vault-backed groups for signing material, service connections and
pipeline artefacts, while Power Platform Build Tools packs, checks and imports the solution.
The provider has no native declaration of how compiled output maps into an unpacked solution
or how a managed identity record is reconciled per target. To match the ALM4Dataverse
baseline you would have to build and maintain a repository mapping convention and validation
that builds assemblies, packages or control bundles from pinned source and maps only
deterministic output into the solution before packing; signing steps that verify the signed
result and keep certificates out of source and artefacts; testing in a disposable validation
environment; environment-specific patching or recreation of managed identity application
and tenant IDs, with federated credential issuer, audience and subject reporting; capability
checks when a target's implementation doesn't support managed identity deployment; and
separate provisioning of Azure resources, federated identity credentials and least-privilege
role assignments, which no ALM tool performs for you. You would also own build log and
checksum evidence, verification that the assembly registered on the expected steps and the
target identity has the required Dataverse access, and a smoke test of the plug-in or
control path.

### Custom GitHub Actions workflow

GitHub Actions supplies hosted runners, .NET and Node toolchain setup actions, environments
with protection rules, variables and secrets, OpenID Connect federation, reusable workflows
and artefacts, while Microsoft's Power Platform Actions pack, check and import solutions. It
also lacks a native mapping layer and managed identity reconciliation per target. To match
the ALM4Dataverse baseline you would have to build and maintain the same source-to-solution
mapping convention and deterministic build validation; signing steps using protected secrets
and verification of the signed artefact; target-specific application and tenant ID
substitution or in-target record and binding creation, plus reporting of the federated
credential still needed; least-privilege Entra app registration or managed identity
provisioning, Dataverse roles and Azure role assignments outside the delivery pipeline;
version checks for managed identity support; build log and checksum evidence; and
post-deployment verification of the binding and plug-in or control path. Your team also owns
action pinning, plan-aware approval gates and maintenance of the workflows and scripts.

## References and implementation resources

- [Write a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/write-plug-in) and [Register a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/register-plug-in) - assembly and registration lifecycle.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) and [Create a plug-in package with Visual Studio](https://learn.microsoft.com/en-us/power-platform/developer/howto/vs-create-package) - package structure and registration.
- [Power Apps Component Framework overview](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/overview) - custom control project and bundle build.
- [Managed identity overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) and [Set up managed identity](https://learn.microsoft.com/en-us/power-platform/admin/set-up-managed-identity) - Dataverse managed identity records and target credentials.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - federated credentials and least-privilege Azure access.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack and unpack solution components.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Environment-specific settings, connections, and secrets](../settings-and-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Testing and validation](../testing-validation.md)
- [Power Platform release supply chain security](../release-supply-chain.md)
