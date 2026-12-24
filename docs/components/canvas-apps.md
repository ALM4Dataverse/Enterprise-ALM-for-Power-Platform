---
description: "What canvas apps change about a Power Platform release: source formats and their limits, connection references, sharing, publishing and post-import checks."
---

# Canvas apps

## What to know first

- Export canvas apps in a [solution](../solutions.md), never as an app package. Packages don't support Dataverse dependencies and don't give you managed promotion.
- Users see the *published* version. Test and promote that one.
- Sharing doesn't reliably travel. Plan it for every environment.

## What the release has to cover

- **The app and its components.** App properties, screens, formulas, components and any component library dependencies. Changes to formulas or visibility are functional changes, even if the visual layout barely moves.
- **Data sources and connections.** Dataverse tables, SharePoint lists, Office 365 services, custom connectors and flows. In a solution-aware app, connectors should bind to connection references rather than a personal connection.
- **Environment-specific values.** Site URLs, list names, API endpoints, tenant or document locations, and app links. Environment variables carry these values, including data-source environment variables where a canvas app needs a target data source.
- **Solution dependencies.** Canvas apps commonly depend on Dataverse tables, cloud flows, custom connectors, environment variables, connection references and the security roles used by their data sources. Add required objects before export; custom connectors belong in their own solution deployed first.
- **Sharing and permissions.** App sharing with users, groups, security roles, Teams or the organisation's app catalogue isn't reliably carried by a solution. Plan who can use and edit the app in each environment, and verify it after deployment.
- **The published version.** Users see the published app, not an unpublished Studio draft. The version you test must be the version you publish and promote.

## Source formats

- **Power Platform Git integration is the supported path.** This feature, also documented as Dataverse Git integration, writes the solution in YAML source-control format. Canvas app source is represented as `.pa.yaml` files (for example `App.pa.yaml`, one file per screen and files for components) under the app's source folder. The files inside the `\Src` folder are the intended source-control input. Don't treat other JSON files inside `.msapp` as source, because they aren't stable between saves.
- **Publication controls what you can commit.** Canvas app changes aren't available to commit through Git integration until the app is published. Publish in the development environment, then commit the source.
- **The YAML is mainly for review.** The `.pa.yaml` schema is still evolving, and the generated source is intended primarily for reviewing changes made in Studio. Make significant edits in Power Apps Studio. Minor edits directly in the repository can be pulled back into the app with Power Platform Git integration, but only if you accept the risk; external editing, merging and conflict resolution are supported only there.
- **Code components block direct YAML edits.** You can't edit `.pa.yaml` files directly in the repository if the app contains code components; editing them prevents the app from running. If you corrupt the source, reopen a previous app version in the maker portal. `pac canvas pack` and `pac canvas unpack` are deprecated; use Power Platform Git integration for source control. `pac canvas create` is generally available, and other canvas CLI commands remain for specific operations.
- **YAML solution format matters.** Canvas app `.msapp` components and modern flows are supported only in the YAML solution source-control format; the legacy XML format doesn't support `.msapp`. Microsoft's current FAQ says `pac solution pack` supports YAML, while `unpack`, `clone` and `sync` don't yet. Some tools, including ALM4Dataverse, unpack canvas content themselves inside an XML layout. That's their format, not Microsoft's, so Microsoft's support statement doesn't cover it. Whichever you use, prove the round trip below before you depend on it.
- **Large apps hit source-control limits.** Git integration batches and squash-merges solution commits, but an individual file that exceeds platform limits can still fail a commit; Azure DevOps base64-encodes files, reducing the practical limit to roughly 17 MB. Large canvas apps, PCF bundles and binaries are common culprits. Split oversized apps into component libraries or smaller apps where practical.

### Prove a round trip before adopting a format

Change one label and one required-field rule in Studio, publish in development and review the resulting diff. Use the supported solution path to package and import into test. Reopen the app as an ordinary user. Confirm the new label appears, a missing value blocks saving and a valid one saves. If the change is readable in Git but can't make that journey, you've proved reviewability only.

## In each target

1. Create the connection in each target environment for every connector the app uses, complete consent and share it with the intended users and process owner. A development connection ID isn't valid in test or production.
2. Use connection references in the solution. Existing canvas apps moved into a solution may still bind directly to a connection; Microsoft notes that some canvas app migrations require removing the data source and adding it again with the associated connection reference.
3. Use environment variables for site URLs, list names, API endpoints and other target values; use Secret variables backed by Key Vault for secrets. Keep values out of Git and supply them in the deployment settings file for the target.
4. Import custom connectors first if the app uses them, followed by the canvas app solution with target connection references and environment variable values mapped in deployment settings.
5. Publish the imported app before sharing it, configure app sharing and permissions, and verify that users in the target can open it and read the right data.

After deployment, check that app links or URLs used by other solutions aren't hard-coded to the development environment. App IDs and environment URLs change between environments; use environment variables and dynamic links where integrations or Teams need the app. Share the app with the right Entra groups or security roles and test as a real user, not only as an app author or system administrator.

![Canvas app release view showing the app definition, connection references, environment variables and metadata in the solution, with connections, sharing, access, data and smoke tests applied per environment](../assets/diagrams/canvas-app-release-view.svg)

*Figure 1. Canvas app source and metadata travel in the solution; target connections, sharing, permissions and user-journey checks are completed per environment.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Export the app with its solution and test the round trip](https://alm4dataverse.github.io/stable/usage/exporting-changes/). EXPORT unpacks canvas content inside its own XML layout, which isn't Microsoft's YAML format. Don't mix the two in one repository.

## References and implementation resources

- [Source code files for canvas apps (`.pa.yaml`)](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml) - active source format, `.msapp` extraction, retired formats and limitations.
- [Source control for canvas apps](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/canvas-apps-git-integration) - publishing before commit, `.pa.yaml` structure, editing guidance and code-component limitation.
- [Use data source environment variables in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables-data-source-canvas-apps) - target data-source configuration.

## Related reading

- [Settings, connections and secrets](../settings-and-secrets.md): prepare the connections.
- [Testing](../testing-validation.md): choose a UI test tool.
- [Source control and reviews](../source-control.md): one authoritative source.
