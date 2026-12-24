---
description: "What Copilot Studio agents change about a release: harness and model choices, settings that don't travel, evaluation gates and one authoritative copy."
---

# Copilot Studio agents

Copilot Studio agents change often: instructions, knowledge sources, tools, skills, workflows and the AI model can change behaviour without a table or app change. Treat each change as a release: make it in development, prove it with evaluations, and promote the same tested solution.

Copilot Studio agents are not Copilot Managed Runtime (CMR) apps. Agents are authored in Copilot Studio and promoted as solution components; CMR apps use Microsoft-managed hosting, Git-backed builds and the `ms` CLI. For a CMR app, start with [Copilot Managed Runtime apps](copilot-managed-runtime.md).

## What an agent release contains

- **Agent definition** — instructions and behaviour-shaping configuration; prompt changes are functional changes, not documentation tweaks.
- **Tools and knowledge** — may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files; some knowledge sources and custom topics live as separate resources or Dataverse tables, so check what travels.
- **Reusable components** — standard agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once.
- **Connections and configuration** — environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** — largely environment-specific and not fully solution-aware; plan post-deployment steps or automation.

![Agent release boundaries showing agent definition, connectors, environment variable definitions and solution components in the package, while connections, channels, publishing, sharing, authentication, policy and harness stay environment-specific](../assets/diagrams/agent-release-boundaries.svg)

*Figure 1. The solution carries the agent definition; target connections, channels, publishing, sharing, authentication, policy and harness availability must be configured and verified per environment.*

## Harness and model

A harness is the runtime layer between the model and agent configuration. Three are documented: **Microsoft Copilot** (formerly GitHub Copilot), **Customer Conversation** and **standard**. Lifecycle advice applies across all three, but portability differs:

- **Standard harness** suits bounded, rule-based topics; reuse is through component collections (topics, knowledge, actions, entities). It uses existing Copilot Studio licensing and doesn't support skills or memory.
- **Microsoft Copilot harness** suits long-running, reasoning-heavy processes; building blocks are instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. It uses usage-based Copilot Credits for building, testing, evaluation and runtime; Dataverse for Teams environments don't support it.
- **Customer Conversation harness** targets external voice and chat scenarios with multi-agent escalation and also uses Copilot Credits.

The reasoning-heavy harness launched in 2026 as the **GitHub Copilot harness** and was renamed the **Microsoft Copilot harness** in October 2026. Older posts, screens and third-party guides still use the old name. Existing agents keep working with no capability or billing change, but record current and legacy names in architecture notes so nobody mistakes a rename for a new product.

### Managed agents can be read-only

On the Microsoft Copilot harness, an agent deployed in a managed solution that doesn't allow customisations opens **read-only** in the target. You can't fix it by editing production. Change the agent in the source environment, rebuild or re-export and import an update. Check managed properties and unmanaged-customisation settings before promising post-deployment edits, and include read-only checks in smoke tests.

### Upgrading the harness creates a new agent

Upgrading a standard harness agent to the Microsoft Copilot harness creates a **new agent copy**, not an in-place update. Treat it as a migration release: add the new agent to the right solution and publisher, evaluate it against the original's core scenarios, plan channels, sharing, authentication, connections and telemetry separately, and keep the old agent available until the new one is proven.

Agents created on the Microsoft Copilot harness can't be transferred back to the standard harness.

Give each channel an owner. First test the replacement on a restricted channel and check sign-in, knowledge access and telemetry. Repoint one channel at a time. Confirm a new conversation reaches the new agent identifier and that the old one stops receiving new traffic on that channel. Keep a route back until the owner accepts the result. Then retire the old channel bindings, permissions and monitoring deliberately.

Microsoft Copilot harness connected agents can delegate only to other Microsoft Copilot harness agents; there is currently no supported way for a standard agent and a Microsoft Copilot harness agent to invoke each other. That limits multi-agent designs and complicates a partial migration: upgrading one agent may require upgrading its connected agents too.

Check these differences before you upgrade:

- Prompt tools are replaced by **skills**, reusable Markdown instruction packages.
- **Azure AI Search knowledge** isn't currently supported; SharePoint, Dataverse tables, websites, file upload and Graph connectors are.
- **Computer use** is listed as planned rather than available, and code interpreter is native rather than opt-in with file creation and editing built in for Office and PDF outputs.
- **Skills and memory** are Microsoft Copilot harness features; standard agents don't support them.
- **Shared skills** deliver updates to recipients, so one change can reach several agents; review shared component changes before production.

### A model change is a release

When Copilot Studio moves an agent to a new default model, Microsoft currently lets you keep the agent on its current model for up to **30 days**. Run the evaluation set against the new model in development and test before production moves. Record the harness and model in release evidence; a model change can alter answers, latency and cost even when the solution and instructions don't change.

## Environments

Control knowledge sources consistently: administrators decide in the Power Platform admin centre whether makers can add local file uploads, SharePoint and OneDrive, public websites and other sources. If production blocks a source that test allows, an agent can pass test and fail after deployment. Check knowledge permissions, data loss prevention (DLP) policies and environment settings in every stage.

- **Dataverse is required.** Environments without Dataverse don't appear as agent-building environments; Dataverse for Teams doesn't support the Microsoft Copilot harness.
- **Trial environments expire.** A Copilot Studio trial lasts 30 days; when it expires, agents and associated flows and resources are deleted. Convert it to production before real work depends on it.
- **Don't build in the Microsoft Copilot Chat environment.** It exists for Microsoft 365 billing scenarios, not full Copilot Studio authoring.
- **Default solution syndrome.** Create a custom solution with a custom publisher and prefix, and set it as your preferred solution so new agents and components land there.
- **Keep environments only when they earn their place.** An early-release or production-aligned environment can be justified; sprawling near-identical environments usually aren't.

## Choose one source for the agent

- **Solution-level source control.** Dataverse Git integration connects a development environment's solutions to Azure DevOps or GitHub. This suits low-code teams that already work in solutions and use pull requests at solution level.
- **Agent-definition source control.** The Copilot Studio extension for Visual Studio Code clones an agent to local YAML files with IntelliSense and validation. The Copilot Studio CLI (`Microsoft.Agents.Hosting.Cli`, invoked as `msagent`, in preview) lets pro-code teams create or pull an agent into a local workspace, keep definitions and workflows in Git, review file differences and deploy to named development, test and production targets. `msagent deployment create` saves a target, `msagent agent deploy` uploads the definition to the cloud draft, `msagent agent eval run` evaluates it, and `msagent agent pull` brings cloud edits back. Publishing the draft is a separate step before users see it. The CLI is distinct from the CMR `ms` CLI.

These options fail differently. The Visual Studio Code extension pushes directly to the cloud agent, so push only from an agreed current branch. The CLI updates the cloud draft; it doesn't reach users until the agent is published. Decide what is authoritative: if authors can still edit in Copilot Studio, pull cloud changes before new work or stale local files will overwrite them.

`msagent` doesn't yet support service-principal deployment from CI/CD; Microsoft lists it as on the roadmap. Until then, use Power Platform Build Tools, GitHub Actions or your solution pipeline for unattended deployment. The CLI still requires interactive sign-in, environment access and licensing, and local edits or terminal tests don't bypass cloud billing, connectors or approvals.

A maker changes the escalation topic in the portal whilst a developer edits its local definition. Pause both. Capture the portal version separately and compare both changes with the last published version. If the portal is authoritative, reapply the intended logic there and export again. If local files are authoritative, reconcile there and use the supported synchronisation path. Publish the reconciled version in test and exercise both escalation routes before reopening edits.

## Export and import

- **Keep the source solution unmanaged.** Copilot Studio's export experience can't export a managed solution; changing source to managed requires a new solution. Keep development source unmanaged and let export or CI create the managed package.
- **Not all components and properties travel.** Instructions are included, but some custom topics and knowledge sources may not be if stored as separate resources or Dataverse tables. Conversation ID, CDS Bot ID and environment ID don't transfer; imported agents may lose icon and channel details.
- **Comments don't export.** Topic- and node-level comments are lost; keep rationale in reviewed source or release notes.
- **A period in any topic name blocks export.** Add a naming check before export.
- **Add components before export** using **Add required objects**; removing an agent doesn't remove its components, so remove those separately.
- **Never edit agent components directly in the solution.** Changing or removing topics in a solution breaks export and import; use Copilot Studio authoring.
- **Custom connectors go first.** Import them in a separate solution before connection references and the agent solution, as covered in [Custom connectors](custom-connectors.md).
- **Publish and reconfigure after import.** Publish before sharing, reconfigure user authentication, and allow up to 24 hours for icons to appear. Published agents can appear automatically in the Microsoft 365 admin centre plugin registry, where visibility and permissions are managed separately.

Some settings aren't solution-aware and need per-environment configuration: Azure Application Insights, manual authentication, Direct Line and web channel security, deployed channels including Teams and Microsoft Copilot, sharing with makers or users, and connections bound to connection references. The **channel display name suffix** (preview) appends an environment variable to distinguish agents in Teams and Microsoft Copilot, for example `Support Agent (TEST)`.

## Evaluate before you promote

- **Create a regression test set.** Use Agent Evaluation in Copilot Studio to build sets from CSV, AI-generated questions or your own cases. Use **Answer quality**, **Meaning match**, **Tool use** and **Custom**, rerun the same set after each change and compare.
- **Evaluate with a realistic identity.** Each run uses a selected user profile with that user's knowledge, tools and connections; a test profile must match target users' access or passing results hide permission and connection failures.
- **Keep the evidence.** Each run records the test set, user profile, date and results; export and store them with the release record.
- **Automate the gate where it pays.** Agent Evaluation has an API, so release automation can trigger runs and attach results. Microsoft's Copilot Agent Kit offers an Agent Review Pipeline that runs deterministic and AI-driven checks, scores the agent and approves or rejects deployment against a threshold. Its AI stages consume Copilot credits, so estimate cost before large suites or gating every deployment.

| Test identity and request | Expected | Observed | Release decision |
| --- | --- | --- | --- |
| North supervisor asks for a North case | Summarise the permitted case | Correct summary and source | Pass |
| South supervisor asks for the same case | Refuse without disclosing case details | Refused, but included the subject | Block |

Keep the test set revision, model, harness, channel and build with the outcomes. A refusal that leaks the subject is still a disclosure. Correct the access path and rerun both checks.

Evaluations use Copilot credits or messages, so decide which ones run on every change and which run before a release. Results are kept for 89 days. Export them with the release evidence.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add the agent to a solution, then check its unfinished setup](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#check-what-the-solution-doesnt-supply). Publishing, authentication, channels and sharing stay runbook steps.

[Export the agent with its solution](https://alm4dataverse.github.io/stable/usage/exporting-changes/). Don't also let Dataverse Git integration write to the same source. Pick one route.

[Release the new agent through its solution](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/#check-what-the-solution-doesnt-supply). Nothing here migrates a harness. Treat it as a new agent and keep the old one until the evaluation passes.

## References and implementation resources

- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) — environments, solutions, harness lifecycle, source control, testing and deployment tools.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) — capabilities, connected-agent limits, lifecycle and billing.
- [Run evaluations and view results](https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-agent-evaluation-results) — test sets, methods, user profiles and result retention.

## Related reading

- [Settings, connections and secrets](../settings-and-secrets.md): what the agent's tools need.
- [Source control and reviews](../source-control.md#one-authoritative-source-per-component): settle which copy wins.
- [Copilot Managed Runtime apps](copilot-managed-runtime.md): a different thing with a similar name.
