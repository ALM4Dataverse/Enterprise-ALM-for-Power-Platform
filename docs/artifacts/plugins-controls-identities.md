---
description: "How to build, sign, map and deploy plug-ins, code components and environment-specific Dataverse managed identities safely through Dataverse ALM."
---

# Plug-ins, custom controls and managed identities

Compiled Dataverse components bring extra baggage to a release: language toolchains, package formats, signing requirements and registration metadata. A plug-in that calls Azure resources may also depend on a Dataverse managed identity whose application and tenant IDs differ by environment. These belong in your build and deployment contract, not in hand edits after a solution import.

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

## Which output belongs in the solution?

**Build from repository source.** Keep the project, package references and lockfiles in version control. Let the pipeline build assemblies, plug-in packages or control bundles from pinned inputs, then map only the required output into the solution package. If you can't rebuild an artefact from the repository, it isn't a reproducible release.

**Record the mapping.** A mapping from repository build output to the unpacked solution
destination makes the package reproducible and reviewable. Don't treat an unpacked `bin/`
folder or a hand-registered development environment as the source of truth — that's how
source and package drift apart in the first place.

**Which signature do you need?** A strong name identifies a .NET assembly. For an individually registered plug-in assembly, configure strong naming in the project build. Plug-in packages have different [assembly signing requirements](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/build-and-package). Certificate signing for a plug-in managed identity is a separate operation on the built output, before packing. Keep the private key outside the artefact.

A Power Apps component framework control has a different output: build its production bundle and map the control files, not a DLL. For either route, inspect the packed solution to prove the mapping picked up the new output rather than an old export.

**Test the code before the package.** Run plug-in logic against a fake Dataverse service in unit tests and apply compile-time analyser rules for the recurring patterns — stateless plug-ins, depth checks, filtering attributes — instead of discovering them through a failed registration or a throttled production call. [Unit testing, test doubles and static analysis](../unit-testing-and-static-analysis.md) covers the pattern and its limits.

**Treat identities as environment configuration.** Keep the managed identity record and
component binding versioned inside the solution. Supply the application ID, signing
certificate details and other environment-specific values at deployment, grant Azure
permissions separately for each target, and create each environment's federated identity
credential from the signing certificate and environment ID. Rotate and revoke credentials
deliberately.

![Compiled component flow from source project through build and sign, solution mapping into the package and deployment with target plug-in managed identity applied](../assets/diagrams/plugin-build-map-and-identity.svg)

*Figure 1. Map the final output, including any required signature. Signing a DLL elsewhere on the runner won't change the copy inside the solution.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives plug-ins, custom controls and managed identities the same repeatable build and target-aware deployment as the rest of your solution. At BUILD it runs each declared component build command — for example a pinned `dotnet build` — deterministically and maps the output into the package. At DEPLOY it patches managed identity IDs per target and reports the federated credential each environment still needs.

To configure this, declare each component's mapping under `mappings` on its solution entry in `alm-config.psd1`; guided setup's component-mappings editor discovers plug-ins and writes them. Declare managed identities per solution under `managedIdentities` with the target `applicationId`, plus optional `tenantId` and certificate path for reporting. For more information see [component mappings](https://alm4dataverse.github.io/stable/setup/component-mappings/) and [managed identities](https://alm4dataverse.github.io/stable/usage/managed-identities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Build the plug-in project with `DotNetCoreCLI@2` in Azure DevOps or `dotnet build` in GitHub Actions. Restore locked dependencies and fail on any required signing failure. Restrict signing credentials to the protected build. Build controls separately from their lockfile.

Map the final output with a reviewed SolutionPackager mapping or stage it at the expected unpacked component path before packing. Extract the packaged binary in a clean directory and compare its digest with the final build output. Deliberately leave an old export in the source tree when testing this check. Verify registration, execution and managed identity access in a disposable target.

## References and implementation resources

- [Write a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/write-plug-in) and [Register a plug-in](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/register-plug-in) - assembly and registration lifecycle.
- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) and [Create a plug-in package with Visual Studio](https://learn.microsoft.com/en-us/power-platform/developer/howto/vs-create-package) - package structure and registration.
- [Power Apps Component Framework overview](https://learn.microsoft.com/en-us/power-apps/developer/component-framework/overview) - custom control project and bundle build.
- [Managed identity overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-identity-overview) and [Set up managed identity](https://learn.microsoft.com/en-us/power-platform/admin/set-up-managed-identity) - Dataverse managed identity records and target credentials.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - federated credentials and least-privilege Azure access.
- [Microsoft Power Platform CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - pack and unpack solution components.

## Related reading

- [Unit testing, test doubles and static analysis for Dataverse code](../unit-testing-and-static-analysis.md)
- [Deployment identities, authentication, and credential lifecycle](../deployment-identities.md)
- [Web resources and bundled front-end assets](web-resources-frontend.md)
