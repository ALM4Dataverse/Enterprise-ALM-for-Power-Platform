---
description: "How to release plug-ins, PCF controls, web resources and Power Apps Code Apps: build from source, map the output and check what was really packed."
---

# Code components

This page covers plug-ins, custom controls, web resources and Power Apps Code Apps.

## What to know first

- Build in the pipeline from reviewed source and a lockfile. A DLL or bundle from somebody's laptop isn't a release.
- Map the output into the solution, then open the packed ZIP and check it's the new one.
- Keep endpoints, keys and identities out of the compiled output.

## Plug-ins and custom controls

**Record the mapping.** A mapping from repository build output to the unpacked solution destination makes the package reproducible and reviewable. Don't treat an unpacked `bin/` folder or a hand-registered development environment as the source of truth — that's how source and package drift apart in the first place.

**Which signature do you need?** A strong name identifies a .NET assembly. For an individually registered plug-in assembly, configure strong naming in the project build. Plug-in packages have different [assembly signing requirements](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/build-and-package). Certificate signing for a plug-in managed identity is a separate operation on the built output, before packing. Keep the private key outside the artefact.

A Power Apps component framework control has a different output: build its production bundle and map the control files, not a DLL. For either route, inspect the packed solution to prove the mapping picked up the new output rather than an old export.

**Treat identities as environment configuration.** Keep the managed identity record and component binding versioned inside the solution. Supply the application ID, signing certificate details and other environment-specific values at deployment, grant Azure permissions separately for each target, and create each environment's federated identity credential from the signing certificate and environment ID. Rotate and revoke credentials deliberately.

![Compiled component flow from source project through build and sign, solution mapping into the package and deployment with target plug-in managed identity applied](../assets/diagrams/plugin-build-map-and-identity.svg)

*Figure 1. Map the final output, including any required signature. Signing a DLL elsewhere on the runner won't change the copy inside the solution.*

## Web resources

**Build during the pipeline, then map deterministic output.** Run the build against the approved source commit and map the resulting folder or files into the unpacked solution structure. Review source diffs in pull requests and inspect generated output only for the intended bundle changes. You don't want to read a minified bundle in review — you want to know it came from the code you reviewed.

**Keep runtime configuration outside the bundle.** Supply environment-specific API endpoints, portal URLs and other values at runtime through configuration or deployment settings rather than baking them into packaged JavaScript. Use reserved or synthetic values in examples and tests.

**Separate web resources from standalone assets.** A bundled web resource belongs to a solution component. A static migration script, template or helper file that deployment runs outside solution import belongs in deployment assets and must be packaged explicitly. See [Configuration data, assets and hooks](../data-assets-hooks.md).

Suppose a form still behaves as it did before the release. Inspect the request for the script in the browser's network tools. Compare the returned file with the mapped bundle in the deployed build. A fresh session loading the new file points to caching. If both sessions fetch the old file, inspect the form library reference, published layer and packaged path before asking everyone to clear their cache.

## Power Apps Code Apps

**Choose one publish method per solution.** Decide whether the pipeline patches the built app into the solution package before import or pushes the built app after solution import and publishing. Document the choice, test retries and keep one method per release. Mixing the two is how you end up with a release nobody can reproduce.

If the solution already contains the app and your packaging tool supports replacing its files, map the project's production output there. If the project is published separately, retain the compiled folder and identify the target solution explicitly after import. Open the deployed app, check a visible build identifier and read a known record that exists only in the intended target. That catches both an old bundle and a new bundle talking to development.

**Know which CLI publishes the app.** Microsoft's current code-app ALM guidance publishes with the npm-based Power Apps CLI: `pa app push --solution-id <solution-id>`. The Power Platform CLI `pac code push` command is still in preview and Microsoft says it will be replaced by the Power Apps CLI in a future release.

ALM4Dataverse's alternative publish route still runs `pac code push`, so pin and authorise the tool your chosen release path actually calls.

**Supply environment endpoints at runtime.** Keep environment-specific API URLs and settings in deployment configuration. Include a post-deployment smoke test that opens the app and exercises its connection to the target environment. If the app can't reach its environment, you want to know before users do.

![Two Code App publish routes from a reviewed project and lockfile: mapping built output into the solution before import, or importing metadata then pushing with the Power Apps CLI after import](../assets/diagrams/code-app-publish-routes.svg)

*Figure 2. Choose one publish route per solution: patch the built app into the solution before import, or push it after the solution establishes its metadata.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Map a compiled project to its solution](https://alm4dataverse.github.io/stable/setup/component-mappings/) and [set up a plug-in managed identity](https://alm4dataverse.github.io/stable/usage/managed-identities/). DEPLOY changes the identity IDs for each target. You still create the federated credential.

[Map bundled output to web resources](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#web-resources). BUILD runs your command before packing, so the bundle doesn't need committing.

[Add a Code App](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#power-apps-code-apps). The default puts the built app inside its solution. Publishing with `pac` instead needs a Power Platform API role that Dataverse roles don't grant.

## References and implementation resources

- [Create and register a plug-in package using PAC CLI](https://learn.microsoft.com/en-us/power-platform/developer/howto/cli-create-package) - package structure and registration.
- [Web resources in model-driven apps](https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/web-resources) - organisation and solution web resources.
- [ALM for Power Apps Code Apps](https://learn.microsoft.com/en-us/power-apps/developer/code-apps/how-to/alm) - supported lifecycle and publishing patterns.

## Related reading

- [Tests and analysis for code](../unit-testing-and-static-analysis.md): test it before you package it.
- [Dependencies and the supply chain](../release-supply-chain.md): pin what the build downloads.
- [Source control and reviews](../source-control.md): keep compiled output out of Git.
