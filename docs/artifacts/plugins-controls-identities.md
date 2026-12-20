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

For a solution listed in `solutions`, declare component `mappings` in
`alm-config.psd1` — guided setup's component-mappings editor discovers plug-ins
and writes them. Each mapping sets a build command (executable and arguments,
for example a pinned `dotnet build`) whose deterministic output is mapped into
the package at BUILD. Managed identities are declared per solution
(`managedIdentities` with the target `applicationId`; optional `tenantId` and
certificate path for reporting): deployment patches the IDs per target and
reports the federated credential each environment still needs. Older pinned
versions may report the feature unsupported — upgrade first. See
[adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Compiled components follow a build-map-sign-pack order your pipeline enforces explicitly.

```yaml
# GitHub Actions
- run: dotnet build ./src/Contoso.Plugins -c Release
- run: signtool sign /fd SHA256 /f ./cert.pfx /p $env:SIGNING_PASSWORD ./src/Contoso.Plugins/bin/Release/net462/Contoso.Plugins.dll
  shell: pwsh   # certificate from Key Vault/CI secrets; never committed, never in the artefact
- run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
```

```yaml
# Azure DevOps
- task: DotNetCoreCLI@2
  inputs: { command: build, projects: '**/*.csproj', arguments: '--configuration Release' }
- script: signtool sign /fd SHA256 /f $(SigningCertificatePath) /p $(SigningPassword) $(System.DefaultWorkingDirectory)/src/**/Contoso.Plugins.dll
  displayName: Sign plug-in assemblies after build, before packing
```

Key points: map deterministic build output into unpacked solution source (SolutionPackager mappings or equivalent), keep bin/obj and local SDK folders out of the artefact, and patch per-target runtime identity values at deployment rather than baking application IDs into managed packages. Signing failures should fail the build — a wrongly signed deployment is a failed deployment discovered late.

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
