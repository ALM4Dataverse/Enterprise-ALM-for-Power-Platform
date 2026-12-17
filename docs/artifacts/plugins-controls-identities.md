---
description: "What it takes to build, sign, register, and deploy plug-ins, code components, and environment-specific Dataverse managed identities safely in ALM."
---

# Plug-ins, custom controls and managed identities

Compiled Dataverse components add language toolchains, package formats, signing
requirements and registration metadata to a release. A plug-in that calls Azure resources
can also depend on a Dataverse managed identity whose application and tenant IDs differ
by environment. Those concerns belong in the build and deployment contract, not in manual
steps after a solution import.

## Why compiled components need deliberate packaging

A plug-in assembly, plug-in package or Power Apps Component Framework (PCF) control is
only useful once it is built from source, packaged with the right metadata and registered
in a solution. Common failures include:

- **Source and package drift.** A developer registers a locally built assembly while the
  repository lacks the matching source, lockfile or signing step.
- **Build output committed or copied blindly.** `bin/`, `obj/` and local SDK folders can
  enter the artifact instead of a deterministic build output.
- **Unsigned or wrongly signed packages.** Signing may be required for production use, and
  a certificate or key must not be stored in the package.
- **Environment-specific identity values.** Application IDs, certificates and Azure role
  assignments should not be baked into the managed solution shared by every environment.

## Techniques that work across tools

**Build from repository source.** Keep the project, package references and lockfiles in
version control. Let the pipeline build assemblies, plug-in packages or control bundles
from pinned inputs, then map only the required output into the solution package.

**Record the mapping.** A mapping from repository build output to the unpacked solution
destination makes the package reproducible and reviewable. Avoid treating an unpacked
`bin/` folder or a hand-registered development environment as the source of truth.

**Sign after build and before packing.** Use the platform's signing tools in the build
stage, supply the certificate and password from protected CI secrets, and keep the private
key out of source and artifacts. Verify the signed result in a disposable environment.

**Treat identities as environment configuration.** Keep the managed identity record and
component binding versioned inside the solution. Supply the application ID, certificate
thumbprint or other environment-specific values at deployment, and grant Azure
permissions separately for each target. Rotate and revoke credentials deliberately.

## How common approaches handle compiled components

| Approach | What it provides | Main boundary |
| --- | --- | --- |
| Maker portal and manual registration | Immediate feedback while developing components | No enforced source-to-package path, signing or target identity checks |
| Built-in Git integration and Power Platform Pipelines | Solution source control and solution promotion | Build output and environment-specific managed identity values still need a custom process |
| Custom pipelines with PAC CLI or provider tasks | Reproducible build, mapping, signing and deployment | The team owns mapping, secret handling, review and validation |

Managed identities are a platform feature; a pipeline does not create the Azure resources,
role assignments or Entra credentials for you. Official references describe the platform
pieces, and each team must choose which parts are automated.

## How ALM4Dataverse approaches this

ALM4Dataverse builds mapped components during its build stage from repository-relative
paths. A solution entry can declare `mappings` for plug-in assemblies, plug-in packages or
other unpacked solution files, with a build command and deterministic output mapped into
the package. Guided setup can discover plug-ins and create the mapping, then test the
result in a validation environment.

For managed identities, a solution can declare `managedIdentities` entries that bind the
Dataverse identity record to environment-specific application IDs. Deployment patches the
exported value before import, and deployment reports describe the Entra and Azure values
each target still needs. Earlier fixed releases without this capability report the
configuration as unsupported; upgrade the shared version before using it.

See [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/),
[Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/),
[Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/) and
[`managedIdentities`](https://alm4dataverse.github.io/stable/config/alm-config/#managed-identities).

## References and custom-pipeline building blocks

- [Write a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/write-plug-in) and [Register a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/register-plug-in) - assembly and registration lifecycle.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) and [Create a plug-in package with Visual Studio](https://learn.microsoft.com/en-us/power-platform/developer/howto/vs-create-package) - package structure and registration.
- [Power Apps Component Framework overview](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/overview) - custom control project and bundle build.
- [Managed identity overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) and [Set up managed identity](https://learn.microsoft.com/en-us/power-platform/admin/set-up-managed-identity) - Dataverse managed identity records and target credentials.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - federated credentials and least-privilege Azure access.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack and unpack solution components.

## Related reading

- [Power Platform ALM Fieldbook (Preview)](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Testing and validation](../testing-validation.md)
- [Security, governance and operations](../security-governance.md)
