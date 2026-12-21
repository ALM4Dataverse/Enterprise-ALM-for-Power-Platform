---
description: "Playbooks for how Power Platform components and platforms change the release contract: solutions, connectors, apps, flows, agents and Copilot Managed Runtime."
---

# Components and platforms

A canvas app, a compiled plug-in, a Power Page, a desktop flow and a Copilot Managed Runtime app all need source control, a build, target settings, approval and evidence. Each also has its own authoring model, source format, deployment order, runtime dependency or verification step.

The [delivery lifecycle](delivery-pipeline.md) sets out the shared path from reviewed source to a production environment. These playbooks show how specific components and platform surfaces change that path, so you don't treat every release as if it were just a solution file.

They are not a second pipeline. Each playbook shows where a component or platform tests the shared release contract and what you must add or verify for that surface. Use them alongside the delivery lifecycle, not instead of it.

They divide into two broad groups: core solution and solution artefacts, which live mainly inside Dataverse solutions and follow solution packaging and ordering rules; and apps, flows and agents, which add their own projects, runtimes, publication models or hosting services on top of, or alongside, solutions.

## Core solution and solution artefacts

These pages cover the solution package itself and the components whose source, build or deployment order needs deliberate handling inside solutions.

- [Solutions and packages](artifacts/solutions-and-packages.md) covers what travels inside a solution, install, update and upgrade decisions, managed layers, dependency order, versioning, rollback limits and recovery paths.
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md) covers layer order, publisher and base/customisation ownership, the three root component inclusion modes and unmanaged-layer drift.
- [Custom connectors and API integrations](artifacts/custom-connectors.md) covers keeping a connector in its own solution, deploying it before consuming solutions, and configuring per-environment hosts, authentication, sharing and secrets.
- [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md) covers building compiled components from repository source, signing, mapping build output into packages and handling environment-specific Dataverse managed identities.
- [Web resources and bundled front-end assets](artifacts/web-resources-frontend.md) covers deterministic front-end builds from pinned dependencies, reviewing generated output and mapping bundles into solution packages.

## Apps, flows and agents

These pages cover application surfaces with their own authoring tools, build projects, runtime environments or hosting models. Some are packaged as solution components; others, such as Copilot Managed Runtime apps and standard Power Pages sites, have a separate release path that has to be coordinated with the rest of the application.

- [Power Apps canvas apps](power-apps-canvas.md) covers solution packaging, YAML source control through Power Platform Git integration, publication, connections, environment settings, sharing, testing and source format or size limits.
- [Power Automate cloud flows](power-automate-cloud-flows.md) covers solution-aware flows, connection references, environment variables, drafts, designer limitations, ownership and deployment verification.
- [Power Platform dataflows](power-platform-dataflows.md) covers portable definitions with unportable connections: why dataflows must be edited in the maker portal after deployment, ownership and deployment-identity limits, refresh monitoring, and the deploy-unmanaged-then-fix-connections pattern.
- [Power Automate desktop flows and RPA](artifacts/desktop-flows-rpa.md) covers solution packaging and runtime preparation together: machine groups, desktop flow connections, signed-in sessions, screen-dependent behaviour and unattended verification.
- [Power Apps Code Apps](artifacts/code-apps.md) covers versioning a code-first app project, choosing one publish method per solution, deterministic builds, runtime configuration and promotion alongside Dataverse solutions.
- [Power Pages sites](artifacts/power-pages-sites.md) covers standard, enhanced and code-based site models, including deployment profiles, solution packaging, site uploads, activation and verification.
- [Microsoft Copilot Studio agents](copilot-studio-agents.md) covers the agent release path: what a release contains, deployment, channels, evaluation and quality gates, export limits and the release checklist.
- [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) covers harness choice and the lifecycle behaviours that change how a normal solution behaves: harness names, upgrade copies, read-only managed agents, connected-agent limits, model-change windows and evaluation billing.
- [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md) covers environment traps, solution discipline, and choosing what is authoritative between cloud authoring, Dataverse Git and local agent-definition files.
- [Copilot Managed Runtime apps](copilot-managed-runtime.md) covers Microsoft-managed hosting and governance, Git-backed projects, builds, deployment targets, approvals, shared connections, the `ms` CLI and ALM4Dataverse CMR automation.

## How to use these playbooks

Start with the relevant [delivery lifecycle](delivery-pipeline.md) stage. Then read the playbook for each component or platform in your solution. Each playbook explains the challenge, techniques that work across tools, ALM4Dataverse implementation guidance and implementing it in your own pipelines, so you can see what changes in source, build, deployment order, target configuration, testing and verification.

When a solution combines several surfaces, apply the strictest ordering and verification rules that the combination needs. For example, a custom connector belongs in its own solution deployed before the apps and flows that use it, while a canvas app or cloud flow still depends on connection references and environment values supplied at deployment time.

The [data, assets and hooks](data-assets-hooks.md) hub and [adjacent technologies](adjacent-technologies.md) cover the non-solution content that often releases alongside these components.

## References and implementation resources

- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - shared configuration for solutions, assets, modules and hooks.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team still owns.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - `pac` commands for solutions, Power Pages, data and admin operations.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks and actions around component build and deployment.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - the Microsoft and community tools composed across these playbooks.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Operations, security and governance](operations.md)
- [Reference](reference.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Solutions and packages](artifacts/solutions-and-packages.md)
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md)
- [Testing and validation](testing-validation.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
