---
description: "How to build, sign, map and deploy plug-ins, code components and environment-specific Dataverse managed identities safely through Dataverse ALM."
---

# Plug-ins, custom controls and managed identities

Compiled Dataverse components bring extra baggage to a release: language toolchains,
package formats, signing requirements and registration metadata. And a plug-in that calls
Azure resources may also depend on a Dataverse managed identity whose application and
tenant IDs differ by environment. These aren't things to sort out by hand after a solution
import. They belong in your build and deployment contract.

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

**Treat identities as environment configuration.** Keep the managed identity record and
component binding versioned inside the solution. Supply the application ID, certificate
thumbprint or other environment-specific values at deployment, and grant Azure
permissions separately for each target. Rotate and revoke credentials deliberately.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse builds mapped components during its build stage from repository-relative
    paths. A solution entry can declare `mappings` for plug-in assemblies, plug-in packages or
    other unpacked solution files, with a build command and deterministic output mapped into
    the package. Guided setup can discover plug-ins and create the mapping, then test the
    result in a validation environment. So you get a repeatable path from source to package
    rather than a hand-registered assembly that only exists on one machine.

    For managed identities, a solution can declare `managedIdentities` entries that bind the
    Dataverse identity record to environment-specific application IDs. Deployment patches the
    exported value before import, and deployment reports describe the Entra and Azure values
    each target still needs. If you're on an earlier fixed release without this capability, it
    reports the configuration as unsupported; upgrade the shared version before using it.

    See [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/),
    [Deploy plug-in managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/),
    [Guided component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/) and
    [`managedIdentities`](https://alm4dataverse.github.io/stable/config/alm-config/#managed-identities).

=== "Custom Azure DevOps pipeline"

    Build plug-in assemblies, custom controls and related assets in a pinned .NET/Node job, sign them where required, and map built outputs into the solution before `PowerPlatformPackSolution@2`. Deploy the solution with `PowerPlatformImportSolution@2`, which imports the plug-in assembly as a solution component; configure Dataverse managed identities or environment-specific app registrations outside the package where they can't travel.

    Verify that the assembly registered on the expected steps and that the target identity has the required Dataverse roles and access to downstream resources. Custom control bundles should be built from the reviewed commit and included in the solution rather than uploaded by hand. Run a smoke test that invokes the plug-in or control path.

=== "Custom GitHub Actions workflow"

    Build plug-ins and controls in a pinned toolchain job (`actions/setup-dotnet`, `actions/setup-node`, lock files), sign as needed and map outputs into the solution before `pack-solution@v1`. Deploy with `import-solution@v1` and a rendered settings file for target connection references and environment variables.

    Managed identities and app registrations are environment configuration and don't travel in the solution; provision them separately with environment-specific secrets or federated credentials and verify least-privilege Dataverse roles. Upload build logs and checksums, and invoke the plug-in or control path in post-deployment verification.

## References and implementation resources

- [Write a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/write-plug-in) and [Register a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/register-plug-in) - assembly and registration lifecycle.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) and [Create a plug-in package with Visual Studio](https://learn.microsoft.com/en-us/power-platform/developer/howto/vs-create-package) - package structure and registration.
- [Power Apps Component Framework overview](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/overview) - custom control project and bundle build.
- [Managed identity overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) and [Set up managed identity](https://learn.microsoft.com/en-us/power-platform/admin/set-up-managed-identity) - Dataverse managed identity records and target credentials.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - federated credentials and least-privilege Azure access.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack and unpack solution components.

## Related reading

- [Power Platform Enterprise ALM Bible](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Security roles, teams and assignments](security-roles-assignments.md)
- [Testing and validation](../testing-validation.md)
- [Security, governance and operations](../security-governance.md)
