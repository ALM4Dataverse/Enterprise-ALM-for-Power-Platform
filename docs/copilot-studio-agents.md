---
description: "Manage Microsoft Copilot Studio agents in enterprise ALM: solutions, source control, publishing, deployment, evaluation gates and release checklists."
---

# Microsoft Copilot Studio agents and harness lifecycle in ALM

Copilot Studio agents change often: instructions, knowledge sources, tools, skills, workflows and the AI model can change behaviour without a table or app change. Treat each change as a release: make it in development, prove it with evaluations, and promote the same tested solution.

The harness and model behaviours that change how a normal solution behaves are covered in [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md).

Copilot Studio agents are not Copilot Managed Runtime (CMR) apps. Agents are authored in Copilot Studio and promoted as solution components; CMR apps use Microsoft-managed hosting, Git-backed builds and the `ms` CLI. For a CMR app, start with [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

## What an agent release contains

The contents depend on the harness. Standard harness agents centre on instructions, topics, triggers, variables, entities, knowledge and tools. Microsoft Copilot harness agents centre on instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. Both can use connectors, cloud flows, environment variables and connection references.

Define the release unit before you build anything:

- **Agent definition** — instructions and behaviour-shaping configuration; prompt changes are functional changes, not documentation tweaks.
- **Tools and knowledge** — may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files; some knowledge sources and custom topics live as separate resources or Dataverse tables, so check what travels.
- **Reusable components** — standard agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once.
- **Connections and configuration** — environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** — largely environment-specific and not fully solution-aware; plan post-deployment steps or automation.

Harness and model choice changes what a release contains and how it behaves — including read-only managed agents, harness upgrades that create new agents, and model changes that act as releases. [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md) covers those lifecycle behaviours; the release path itself follows.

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
- **Automate the gate where it pays.** Agent Evaluation has an API, so release automation can trigger runs and attach results. Microsoft's Copilot Agent Kit offers an Agent Review Pipeline that runs deterministic and AI-driven checks, scores the agent and approves or rejects deployment against a threshold. Its AI stages consume Copilot credits, so estimate cost before large suites or gating every deployment.

A good gate blocks a specific failure — a missing tool permission, regression in answer quality, unresolved knowledge source or instruction violation — not every real conversation.

![Agent release boundaries showing agent definition, connectors, environment variable definitions and solution components in the package, while connections, channels, publishing, sharing, authentication, policy and harness stay environment-specific](assets/diagrams/agent-release-boundaries.svg)

*Figure 1. The solution carries the agent definition; target connections, channels, publishing, sharing, authentication, policy and harness availability must be configured and verified per environment.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports Copilot Studio agents through the solution that carries them: EXPORT captures the solution, BUILD packs it and DEPLOY imports it. Keep development source unmanaged, check for periods in topic names before export, and note that attachment-name repair is on by default (`workarounds.agentFileAttachmentPaths = $true`) on versions that understand it.

To configure this, list each agent solution in `alm-config.psd1` after any custom connector solution using guided setup's solutions step. Configuration data and bounded hooks cover repeatable settings. Publishing, authentication, channels and sharing stay runbook steps, and some harnesses leave managed agents read-only; ALM4Dataverse authors and evaluates nothing. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Agents deploy as solutions through either platform's import step. Everything agent-specific after import is runbook work your pipeline should sequence explicitly.

```yaml
# GitHub Actions
- run: |
    if (Get-ChildItem ./solutions/ContosoAgent -Recurse -Filter *.yml | Select-String -Pattern '^name:.*\.') { throw 'Topic name contains a period - export will fail' }
    pac solution import --environment $env:DATAVERSE_URL --path ./out/ContosoAgent.zip --publish-changes
  shell: pwsh
- run: ./scripts/publish-agent.ps1 -EnvironmentUrl $env:DATAVERSE_URL   # your runbook step: publish, auth, channels
  shell: pwsh
```

```yaml
# Azure DevOps
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoAgent.zip'
    PublishWorkflows: true
```

Keep development source unmanaged and connectors first. Expect attachment-name issues on older tooling and repair them once your PAC version supports it. Treat evaluation as a gate with evidence: export the results into the release record, because the portal doesn't keep them forever. Channels, sharing and authentication are per-target steps, so list them in the job rather than improvising after go-live.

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
