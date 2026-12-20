---
description: "Manage Microsoft Copilot Studio agents in enterprise ALM: solutions, source control, publishing, deployment, evaluation gates and release checklists."
---

# Microsoft Copilot Studio agents and harness lifecycle in ALM

Copilot Studio agents change often: instructions, knowledge sources, tools, skills, workflows and the AI model can change behaviour without a table or app change. Treat each change as a release: make it in development, prove it with evaluations, and promote the same tested solution. This chapter covers the agent release lifecycle; the harness and model behaviours that change how a normal solution behaves are covered in [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md).

Copilot Studio agents are not Copilot Managed Runtime (CMR) apps. Agents are authored in Copilot Studio and promoted as solution components; CMR apps use Microsoft-managed hosting, Git-backed builds and the `ms` CLI. For a CMR app, start with [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

## What an agent release contains

The contents depend on the harness. Standard harness agents centre on instructions, topics, triggers, variables, entities, knowledge and tools. Microsoft Copilot harness agents centre on instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. Both can use connectors, cloud flows, environment variables and connection references.

Define the release unit before you build anything:

- **Agent definition** — instructions and behaviour-shaping configuration; prompt changes are functional changes, not documentation tweaks.
- **Tools and knowledge** — may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files; some knowledge sources and custom topics live as separate resources or Dataverse tables, so check what travels.
- **Reusable components** — standard agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once.
- **Connections and configuration** — environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** — largely environment-specific and not fully solution-aware; plan post-deployment steps or automation.

Harness and model choice changes what a release contains and how it behaves — including read-only managed agents, harness upgrades that create new agents, and model changes that act as releases. [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) covers those lifecycle behaviours; this chapter covers the release path itself.


Environments, solutions and the choice between solution-level and agent-definition source control are covered in [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md).

## Export, import, and post-deployment

Microsoft's Copilot Studio export guidance lists limitations that ordinary Power Platform checklists miss:

- **Keep the source solution unmanaged.** Copilot Studio's export experience can't export a managed solution; changing source to managed requires a new solution. Keep development source unmanaged and let export or CI create the managed package.
- **Not all components and properties travel.** Instructions are included, but some custom topics and knowledge sources may not be if stored as separate resources or Dataverse tables. Conversation ID, CDS Bot ID and environment ID don't transfer; imported agents may lose icon and channel details.
- **Comments don't export.** Topic- and node-level comments are lost; keep rationale in reviewed source or release notes.
- **A period in any topic name blocks export.** Add a naming check before export.
- **Add components before export** using **Add required objects**; removing an agent doesn't remove its components, so remove those separately.
- **Never edit agent components directly in the solution.** Changing or removing topics in a solution breaks export and import; use Copilot Studio authoring.
- **Custom connectors go first.** Import them in a separate solution before connection references and the agent solution, as covered in [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md).
- **Publish and reconfigure after import.** Publish before sharing, reconfigure user authentication, and allow up to 24 hours for icons to appear. Published agents can appear automatically in the Microsoft 365 admin centre plugin registry, where visibility and permissions are managed separately.

Some settings aren't solution-aware and need per-environment configuration: Azure Application Insights, manual authentication, Direct Line and web channel security, deployed channels including Teams and Microsoft Copilot, sharing with makers or users, and connections bound to connection references. The **channel display name suffix** (preview) appends an environment variable to distinguish agents in Teams and Microsoft Copilot, for example `Support Agent (TEST)`.

The deployment order mirrors other Power Platform releases:

1. **Deploy dependencies first.** Put custom connector solutions before connection references and the agent solution, and add required objects to the agent solution before export.
2. **Deploy the agent solution** with target environment variables and connection references from deployment settings.
3. **Configure settings that aren't solution-aware**, using the list above, through a checklist or automation.
4. **Publish the imported agent** before sharing it and reconfigure user authentication; allow up to 24 hours for its icon.
5. **Smoke-test each target channel.** Confirm authentication, connections, knowledge sources, tool calls, the right agent, managed read-only behaviour and the channel display suffix where used.

A green import proves the package installed, not that the agent authenticates, has the right knowledge, calls tools under the right identity or reaches the right channel.

## Testing, evaluation, and quality gates

Agent behaviour changes even when the solution version doesn't. A change to an instruction, knowledge source, tool description, skill or model can alter answers and tool use across many conversations. Build evaluation into every change, not just major releases:

- **Create a regression test set.** Use Agent Evaluation in Copilot Studio to build sets from CSV, AI-generated questions or your own cases. Use **Answer quality**, **Meaning match**, **Tool use** and **Custom**, rerun the same set after each change and compare.
- **Evaluate with a realistic identity.** Each run uses a selected user profile with that user's knowledge, tools and connections; a test profile must match target users' access or passing results hide permission and connection failures.
- **Keep the evidence.** Each run records the test set, user profile, date and results; export and store them with the release record.
- **Automate the gate where it pays.** Agent Evaluation has an API, so release automation can trigger runs and attach results. Microsoft's Copilot Agent Kit offers an Agent Review Pipeline that runs deterministic and AI-driven checks, scores the agent and approves or rejects a deployment against a threshold; its AI stages consume Copilot credits. Evaluations and AI review consume Copilot Credits as described above, so estimate cost before large suites or gating every deployment.

A good gate blocks a specific failure — a missing tool permission, regression in answer quality, unresolved knowledge source or instruction violation — not every real conversation.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for build and deployment. List the agent solution in `alm-config.psd1` after any custom connector solution and keep development source unmanaged. Configuration data and bounded hooks can cover repeatable deployment settings, but keep agent-specific post-deployment steps in the runbook. Check for topic names containing a period before EXPORT because Copilot Studio blocks export of those agents.

One PAC CLI quirk is worth knowing before it bites at import: attachment file names that contain spaces or reserved characters arrive percent-encoded, PAC CLI decodes them, and the import then fails looking for a file under the decoded name. EXPORT, BUILD and DEPLOY repair those names (`workarounds.agentFileAttachmentPaths`, on by default since v1.48.0), gated to versions that understand the workaround — if you pin an older shared ref, the repair isn't there to save you.

ALM4Dataverse doesn't author or evaluate agents, choose or migrate harnesses, manage models, publish channels, set sharing or manual authentication, configure Application Insights or Direct Line, or create connections. Agents on the Microsoft Copilot harness may also open read-only in managed targets, so changes belong in the source environment and a new build. It doesn't replace Copilot Studio's lifecycle limits such as trial expiry, model-change windows or evaluation retention; see the [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Custom Azure DevOps pipelines and custom GitHub Actions workflows are compared on native capability and what you would extend to match the ALM4Dataverse baseline for agent solutions. Both providers can package and import the agent solution with Microsoft's Power Platform tooling, but neither supplies agent-specific export checks, evaluation gates, post-deployment Copilot Studio steps, harness or model awareness, or unattended `msagent` service-principal deployment; those remain Copilot Studio and runbook responsibilities. See [Tools and building blocks](tools-and-building-blocks.md) for provider tasks, actions and community tools.

### Custom Azure DevOps pipeline

Azure Pipelines provides stages, jobs, templates, environments with approvals and checks, variable groups and Key Vault-backed groups, service connections, pipeline artefacts and deployment history; Power Platform Build Tools and the Power Platform CLI cover solution export, pack, import and deployment settings for connection references and environment variables. Matching ALM4Dataverse means first building and maintaining its configured solution ordering, build-once packages, manifests, hooks, configuration data and evidence. Harness-aware delivery would add checks that reject topic names containing a period, confirm required connection references and environment variables, and require evaluation evidence for harness or model changes; unmanaged source and custom connectors deployed first; exported evaluation results, harness and model versions including legacy names kept beyond Copilot Studio's retention window; the 30-day model-change window and trial expiry in the release calendar; and controlled post-deployment publishing, authentication, channels, sharing and representative-user smoke tests with a named owner.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and CODEOWNERS, environments with protection rules and reviewers depending on plan, secrets and variables, OpenID Connect federation, workflow artefacts, Releases and run history; Microsoft's Power Platform Actions and the Power Platform CLI handle solution export, pack, import and deployment settings. Matching ALM4Dataverse requires the same configured solution ordering, immutable numbered packages and manifests, hooks, configuration data, target settings mapping, drift comparison, evidence reporting and plan-aware approval gates. Harness-specific extensions would reject topic names containing periods, check solution contents and required settings before import, keep development source unmanaged and deploy custom connectors first, require evaluation evidence for harness or model changes, record current and legacy harness labels, model changes and channel plans with the deployment, and track trial expiry, icon display, read-only behaviour and channel suffixes in smoke tests. Publishing, authentication, channels and sharing remain owned environment steps because `msagent` lacks unattended service-principal deployment.

## Release checklist for agent releases

Use this checklist for every agent release, and keep the evidence with the release record.

1. Record harness, model, solution and channel plan, including legacy GitHub Copilot labels.
2. Confirm the target has Dataverse, supports the harness, has needed knowledge sources, tools and licences, and track trial expiry and model-change windows.
3. Confirm whether you're creating a new agent or copying a standard one; plan evaluation, channels, sharing, authentication, connections, telemetry and retirement for both, and review feature gaps such as Azure AI Search, prompts versus skills and connected-agent compatibility.
4. Check development source is unmanaged, no topic name contains a period, rationale lives in source or release notes, components are added, and custom connectors deploy first.
5. Run the regression evaluation set with a realistic identity, compare with the baseline, attach results to the release record and budget credits.
6. Deploy the same numbered build, apply non-solution-aware settings, publish, configure authentication, channels and sharing, and smoke-test each channel, read-only behaviour and the display suffix.
7. Retire superseded agents only once the replacement is proven, and keep exported evaluation, harness and model evidence for audit and incident review.

## References and implementation resources

- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) — environments, solutions, harness lifecycle, source control, testing and deployment tools.
- [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) and [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) — custom and preferred solutions, export/import limits, dependencies and publishing.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview), [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness), [About agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview) and [FAQ for agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) — capabilities, connected-agent limits, lifecycle and billing.
- [The GitHub Copilot harness in Copilot Studio is now the Microsoft Copilot harness](https://www.microsoft.com/en-us/copilot/blog/copilot-studio/the-github-copilot-harness-in-copilot-studio-is-now-the-microsoft-copilot-harness/) — rename announcement.
- [Develop Copilot Studio agents with the CLI](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/agents/cli/) — preview `msagent` CLI for local definitions, deployment targets, publishing and evaluations; service-principal deployment is not yet available.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) — environment access, trial expiry and unsupported environment types.
- [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) — evaluation checks, thresholds and credit consumption.
- [Run evaluations and view results](https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-agent-evaluation-results) — test sets, methods, user profiles and result retention.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) — deployment settings for target connections and variables.
- [Implement ALM for agents in Microsoft Copilot Studio (training)](https://learn.microsoft.com/en-us/training/modules/implement-alm-agents-power-platform/) — Microsoft's ALM learning path.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md)
- [Copilot Studio environments, solutions and source control](copilot-studio-environments-and-source-control.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Environment-specific settings, connections, and secrets](settings-and-secrets.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Promoting one build through ordered environments in Power Platform](approvals-and-promotion.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
