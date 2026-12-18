---
description: "How to manage Power Automate desktop flows and RPA in ALM: solution packaging, machine groups, desktop flow connections, deployment and verification."
---

# Power Automate desktop flows and RPA in ALM

Desktop flows and robotic process automation (RPA) bring their own delivery problems to Power Platform. A cloud flow lives in Dataverse and calls connectors, but a desktop flow needs a Windows machine, a signed-in user session, installed applications and a runtime that can find the right screen elements at the right resolution. A solution package can carry the flow definition; it can't carry the machine or the condition it was recorded in.

That doesn't make desktop flows unmanageable. It means the release contract has to cover the runtime as well as the flow. This page covers how desktop flows fit into solutions, how to promote them, what to prepare in each environment and how to verify an unattended run before trusting it with business work.

ALM4Dataverse is the primary enterprise implementation route this book uses for desktop flows.
Custom Azure DevOps pipelines and custom GitHub Actions workflows are compared later on
native capability and what you would extend to match.

## What makes desktop flows different

A desktop flow is a solution component, and a cloud flow that triggers it should be created in the same solution from the start. Microsoft's guidance is to create the cloud flow inside the solution because a cloud flow created outside a solution can't be added to one later. The solution should also contain the connection references used by the desktop flow and the cloud flow, so target environments can bind them to the right connections.

Two other features of desktop flows affect how you release them:

- **The flow is stored as binaries.** In the newer v2 schema, a desktop flow can consist of several desktop flow binary components. Before exporting, use **Add required objects** in the solution and check the package with Solution Checker so missing binaries don't travel silently. The target environment should support the schema version you are deploying; v1 and v2 flows can coexist, but upgrading a managed desktop flow directly is blocked, and certain cross-schema upgrades need the existing managed solution removed first. Check the current schema guidance for your environment before planning an upgrade.
- **The runtime is part of the release.** Unattended runs need a machine or machine group with the Power Automate machine runtime installed, enough unattended capacity for the concurrency you need, and a clean Windows session. Windows 10 and Windows 11 machines can't start an unattended run while another user session is open, even a locked one. Unattended runs use a remote desktop session at a resolution that can differ from the one used while recording, so screen size and layout are deployment concerns, not just authoring details.
- **Credentials and sessions are sensitive.** Desktop flow connections bind a machine or machine group to a Windows account and its credentials. They are not ordinary connectors you can copy between environments. Prefer credentials stored in Azure Key Vault or another supported secret store, and use the run-owner and service-principal options where automation must run without a person signed in. Microsoft's support for creating service-principal desktop flow connections is narrower than for cloud connections and may require a direct API call rather than the web portal.
- **Review is harder.** Desktop flow logic is less readable in a source diff than a cloud flow or app. Treat recordings and scripts as code that needs naming, comments, input/output contracts and test cases. Pair the source review with a description of the UI steps, target application versions, test data and expected results.

## Design the solution and runtime together

Keep the solution boundary clear: include the desktop flow, its calling cloud flow and the connection references they need. If several desktop flows serve the same business process, they can share a solution, but don't mix unrelated automations just because they use the same machine group. Separate solutions when they release on different schedules or need different owners.

Decide early where the runtime lives:

- **Attended flows** run on a user's machine while that person is signed in. They suit human-in-the-loop work, but the machine's apps, display and session state become part of the supported environment.
- **Unattended flows** run on dedicated machines or machine groups through a cloud flow. Give each environment its own machine group so development runs can't queue against production capacity, and size unattended capacity for peak concurrency and maintenance windows.
- **Machine images** should be versioned and patched like infrastructure. Record the Windows version, Power Automate machine runtime version, target applications, add-ins, locale, time zone, display resolution and scripts that change them. A golden image that drifts between environments will produce intermittent selector failures that look like flow bugs.
- **Shared services and secrets** belong in environment-specific configuration. Use environment variables and connection references at the cloud flow and solution layer, and pass target URLs, file paths, tenant names or mailbox names into the desktop flow as input parameters where the flow supports them. Don't hard-code a development server name or a user's desktop path inside the recorded steps.

Machine groups add a useful scheduling abstraction: assign a desktop flow to a group and let Power Automate queue it on the next available machine. They also add a dependency. Moving a machine into a group breaks existing single-machine connections, so treat the group as the deployment target and update connections deliberately. Don't clone virtual machines after installing the machine runtime, and document how machines are registered, shared with the run identity and recreated after failure.

## Promote desktop flows with the rest of the release

Treat the desktop flow exactly like any other managed solution dependency:

1. **Develop in an unmanaged solution in a development environment.** Create the cloud flow in the solution, create or add the desktop flow, and add the matching connection references. Capture any desktop flow binary components with **Add required objects** before export.
2. **Export and build a managed package.** Keep the solution in source control and build an immutable artefact with a pinned toolchain. Desktop flow binaries are opaque compared with app source, so record the Power Automate version, machine runtime version and target application versions tested with the build.
3. **Deploy to the target environment.** The target needs the machine or machine group, the machine runtime and any target applications in place first. Then import the managed solution, supply environment variable and connection reference values from a deployment settings file, and verify the solution installed the expected version. Don't import unmanaged desktop flows into test or production; unmanaged solutions are for sharing with other makers, not controlled delivery.
4. **Configure connections and sharing.** Create or update the target desktop flow connection and any cloud flow connections, share machines or machine groups with the required application user or run owner, and confirm the cloud flow activates under a licensed owner. Connection reference values are per environment; a connection ID from development is not valid in production.
5. **Run a target smoke test.** Trigger the cloud flow in the target environment, watch the queue and machine run history, and confirm the desktop flow completed real work — a record created, a file produced, a document processed — not just a green import. Include at least one attended or unattended path that matches the target run mode.
6. **Have a recovery route.** Managed solutions don't downgrade cleanly by importing an older package over a newer one. Use a forward fix for most failures, keep machine images and target applications version-pinned so you can rebuild a host, and record which queue entries or business transactions may need replaying after a failed run.

## Where desktop flows need extra controls

The usual pipeline checks need extensions for RPA:

- **Environment and machine readiness.** Check that the target machine or machine group exists, has capacity, is online and has the required application versions. A pre-deployment hook or pipeline step can check this, but keep the check read-only and fail early if the target isn't ready.
- **Credentials and run owners.** Define who owns the Windows credential, who owns the desktop flow connection and who is checked at run time. Where a service principal triggers unattended runs, configure the run owner explicitly and test the connection as that identity; a personal connection tied to a leaver will break the automation even though the solution is unchanged.
- **Data and side effects.** Desktop flows often drive applications that don't have transactional rollback. A flow that posts an invoice or sends an email can't be undone by re-importing a solution. Use test companies, sandboxes, test mailboxes and idempotent business steps, and give each environment its own endpoints.
- **Queue, concurrency and maintenance.** Monitor queues and machine health, and check that maintenance windows don't clash with scheduled unattended runs. Document how stuck sessions, locked screens or missing UI elements are cleared, and make failed runs visible to someone who can act.
- **Change control on the machine.** Application updates, browser updates and Windows patches can break selectors or change dialogs. Include machine images and target applications in the release notes and in regression tests, not only the Power Automate solution.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](../implementation-setup.md#alm4dataverse-baseline).

Put the desktop flow, its calling cloud flow and their connection references in a solution
that builds and deploys through the normal release path; guided setup discovers the
solution's connection references and environment variables per target. ALM4Dataverse can
run `preDeploy` and `postDeploy` hooks for readiness checks, but keep hooks read-only and
repeatable because they also run during validation and import.

It doesn't install the machine runtime, register machines or machine groups, create or share
desktop flow connections, or guarantee unattended capacity. Those remain environment
preparation and runbook steps. See
[configuration settings](https://alm4dataverse.github.io/stable/setup/configuration-settings/),
[deploying](https://alm4dataverse.github.io/stable/usage/deploying/), and
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The two custom provider routes
are compared here on native capability: what the provider and Microsoft's Power Platform
tooling supply for this topic, and what you would have to build and maintain to match the
ALM4Dataverse baseline. See [Tools and building blocks](../tools-and-building-blocks.md) for
the provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure DevOps provides YAML pipelines, environments with approvals and checks, variable
groups, service connections and pipeline artefacts, while Power Platform Build Tools and the
Power Platform CLI supply solution import, deployment settings and publishing operations.
The provider doesn't provision machines, install the Power Automate machine runtime, register
machines or machine groups, or create and share desktop flow connections; solution import
moves the flow definition only. To match the ALM4Dataverse baseline you would have to build
and maintain build-once packaging that records the Power Automate, machine runtime and target
application versions with the build identity; per-target rendering of connection reference
and environment variable values; read-only, repeatable readiness gates implemented as your
own pipeline steps or scripts; post-deployment verification of flow state and run history;
and retention of target smoke-test evidence. Machine image versioning, credential rotation,
queue and maintenance monitoring, licensing checks and ownership of the runbook remain
environment operations your team runs.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, environments with
protection rules and reviewers (depending on plan), variables and secrets, OpenID Connect
federation, artefacts and run history, and Microsoft's Power Platform Actions supply solution
import and deployment settings operations. It doesn't natively provision machines, install
the machine runtime, manage machine groups or create desktop flow connections. To match the
ALM4Dataverse baseline you would have to build and maintain reusable workflow layers for
export, build and deployment that pin the flow tooling, record Power Automate and machine
runtime versions, render per-target settings, evaluate read-only readiness gates before
deployment, verify flow state, ownership and run history afterwards, run and record a
controlled test on a representative machine group, and respect plan-aware approval
capabilities. Machine provisioning, image patching, credential rotation and runbook ownership
stay separate environment responsibilities.

## References and implementation resources

- [Introduction to use ALM for desktop flows](https://learn.microsoft.com/en-us/power-automate/desktop-flows/alm/alm-intro) - the end-to-end ALM path for cloud and desktop flows, service principal setup and deployment settings.
- [Add a cloud flow, desktop flow and connection reference to a solution](https://learn.microsoft.com/en-us/power-automate/desktop-flows/alm/alm-solution) - creating flows inside solutions and mapping connection references.
- [Application lifecycle management for Power Automate v2 schema](https://learn.microsoft.com/en-us/power-automate/desktop-flows/alm-schema) - v2 binaries, Add required objects, managed updates and schema migration cases.
- [Create a connection with a service principal](https://learn.microsoft.com/en-us/power-automate/desktop-flows/alm/alm-connection) and [Set a run owner on a desktop flow connection](https://learn.microsoft.com/en-us/power-automate/desktop-flows/how-to/set-runowner-desktopflowconnection) - machine sharing, service-principal connections and run-time identity.
- [Manage desktop flow connections](https://learn.microsoft.com/en-us/power-automate/desktop-flows/desktop-flow-connections) - machine and machine group connections, credentials and attended sign-in limits.
- [Manage machine groups](https://learn.microsoft.com/en-us/power-automate/desktop-flows/manage-machine-groups), [Manage machines](https://learn.microsoft.com/en-us/power-automate/desktop-flows/manage-machines) and [Run unattended desktop flows](https://learn.microsoft.com/en-us/power-automate/desktop-flows/run-unattended-desktop-flows) - group setup, unattended capacity, sessions, RDP and runtime constraints.
- [Share or export a desktop flow](https://learn.microsoft.com/en-us/power-automate/desktop-flows/how-to/share-export-desktop-flows) - moving desktop flows between environments through solutions.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment settings files for target connection values.

## Related reading

- [Enterprise ALM for Power Platform](../overview.md)
- [Dataverse configuration data, assets, and hooks in ALM](../data-assets-hooks.md)
- [Solutions and packages in ALM](solutions-and-packages.md)
- [Environment settings, connections and secrets](environment-settings-secrets.md)
- [Settings, values and secrets](../settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](../deployment-settings.md)
- [Deployment identities, authentication, and credential lifecycle](../deployment-identities.md)
- [Power Platform ALM testing and validation](../testing-validation.md)
- [A Power Platform testing strategy for ALM](../testing-strategy.md)
- [Release cadence, release trains and feature flags](../release-cadence-and-feature-flags.md)
- [Recovering from a failed Power Platform deployment](../recovery.md)
- [Security, governance, and operations](../security-governance.md)
- [Glossary](../glossary.md)
- [Deploying in ALM4Dataverse](https://alm4dataverse.github.io/stable/usage/deploying/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
