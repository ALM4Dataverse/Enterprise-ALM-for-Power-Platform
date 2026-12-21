---
description: "Copilot Studio harnesses and model lifecycle in ALM: read-only managed agents, harness upgrades, connected agents, model changes and evaluation cost."
---

# Copilot Studio harnesses and model lifecycle

An agent release has a dimension ordinary solutions don't: the harness and model underneath it. The same instructions, topics and tools can behave differently — cost differently, or stop being editable — when the harness changes, when Microsoft moves the default model, or when a managed agent opens read-only in the target.

Treat harness and model as recorded parts of the release, reviewed and evaluated like any other change, and most of the surprises in this area become routine.

Choosing a harness is a matching exercise, not a feature-maximising one. Bounded, rule-based work rarely needs a reasoning-heavy harness's latency and credit consumption; long-running processes may need capabilities the standard harness lacks. Connected agents, shared components and knowledge-source support then constrain how far you can migrate piecemeal.

For the release path — environments, export, deployment, evaluation gates and checklists — see [Microsoft Copilot Studio agents and harness lifecycle in ALM](copilot-studio-agents.md). Copilot Studio agents are not [Copilot Managed Runtime apps](copilot-managed-runtime.md), which use a different hosting and deployment model.

## Harnesses, models, and lifecycle behaviours

A harness is the runtime layer between the model and agent configuration. Three are documented: **Microsoft Copilot** (formerly GitHub Copilot), **Customer Conversation** and **standard**. Lifecycle advice applies across all three, but portability differs:

- **Standard harness** suits bounded, rule-based topics; reuse is through component collections (topics, knowledge, actions, entities). It uses existing Copilot Studio licensing and doesn't support skills or memory.
- **Microsoft Copilot harness** suits long-running, reasoning-heavy processes; building blocks are instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. It uses usage-based Copilot Credits for building, testing, evaluation and runtime; Dataverse for Teams environments don't support it.
- **Customer Conversation harness** targets external voice and chat scenarios with multi-agent escalation and also uses Copilot Credits.

The reasoning-heavy harness launched in 2026 as the **GitHub Copilot harness** and was renamed the **Microsoft Copilot harness** in October 2026. Older posts, screens and third-party guides still use the old name. Existing agents keep working with no capability or billing change, but record current and legacy names in architecture notes so nobody mistakes a rename for a new product.

The Microsoft Copilot harness isn't the GitHub Copilot coding assistant and needs no GitHub Copilot subscription or GitHub administration. Using the Copilot Studio CLI or MCP server from AI coding tools including GitHub Copilot CLI is an authoring path, not the runtime harness.

### Managed agents can be read-only

On the Microsoft Copilot harness, an agent deployed in a managed solution that doesn't allow customisations opens **read-only** in the target. You can't fix it by editing production. Change the agent in the source environment, rebuild or re-export and import an update. Check managed properties and unmanaged-customisation settings before promising post-deployment edits, and include read-only checks in smoke tests.

### Upgrading from the standard harness creates a new agent

Upgrading a standard harness agent to the Microsoft Copilot harness creates a **new agent copy**, not an in-place update. Treat it as a migration release: add the new agent to the right solution and publisher, evaluate it against the original's core scenarios, plan channels, sharing, authentication, connections and telemetry separately, and keep the old agent available until the new one is proven.

Agents created on the Microsoft Copilot harness can't be transferred back to the standard harness.

### Connected agents and feature gaps

Microsoft Copilot harness connected agents can delegate only to other Microsoft Copilot harness agents; there is currently no supported way for a standard agent and a Microsoft Copilot harness agent to invoke each other. That limits multi-agent designs and complicates a partial migration: upgrading one agent may require upgrading its connected agents too.

Check the current comparison before moving an existing standard agent. On the Microsoft Copilot harness:

- Prompt tools are replaced by **skills**, reusable Markdown instruction packages.
- **Azure AI Search knowledge** isn't currently supported; SharePoint, Dataverse tables, websites, file upload and Graph connectors are.
- **Computer use** is listed as planned rather than available, and code interpreter is native rather than opt-in with file creation and editing built in for Office and PDF outputs.
- **Skills and memory** are Microsoft Copilot harness features; standard agents don't support them.
- **Shared skills** deliver updates to recipients, so one change can reach several agents; review shared component changes before production.

For a small, bounded task the Microsoft Copilot harness can add latency and Copilot Credit consumption without improving the result; match the harness to the task.

### Model changes are releases

When Copilot Studio moves an agent to a new default model, Microsoft currently lets you keep the agent on its current model for up to **30 days**. Run the evaluation set against the new model in development and test before production moves. Record the harness and model in release evidence; a model change can alter answers, latency and cost even when the solution and instructions don't change.

### Evaluation and billing

Evaluations and AI-based review consume Copilot Credits or Copilot Studio messages. The Microsoft Copilot harness charges usage-based credits for building, testing and evaluation, not only end-user conversations; standard harness agents keep the existing licensing model.

Large evaluation suites and mandatory AI review on every commit are a cost decision, so distinguish smoke checks from full regression suites. Agent Evaluation results are kept for 89 days, so export them with release evidence.

![Three Copilot Studio harnesses - standard, Customer Conversation and Microsoft Copilot - comparing capabilities, billing and upgrade behaviour](assets/diagrams/harness-choice-and-upgrade.svg)

*Figure 1. Match the harness to the job, then treat an upgrade as a migration: capabilities, billing, connected agents and upgrade behaviour differ by harness.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports Copilot Studio harness changes through the carrying solution: EXPORT captures it, BUILD packs it and DEPLOY imports it. Harness and model are not configuration the framework manages; record current and legacy harness names, model and evaluation results with the release.

To configure this, list each agent solution in guided setup's solutions step (or in `alm-config.psd1`).

Treat a harness upgrade as a migration: a new agent copy in the right solution, evaluated against the original, with channels and sharing planned separately and the old agent kept until proven. Managed agents that open read-only are fixed in the source environment and rebuilt. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/) and the parent chapter [Copilot Studio agents](copilot-studio-agents.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

Neither platform knows what a harness is. Your pipeline can still refuse to release unless the harness, model and evaluation evidence are recorded.

```yaml
# GitHub Actions — record harness/model and require evaluation evidence
- run: |
    "## Agent release`nHarness: $env:AGENT_HARNESS`nModel: $env:AGENT_MODEL" >> $env:GITHUB_STEP_SUMMARY
    if (-not (Test-Path ./evidence/evaluation-results.json)) { throw 'Evaluation evidence missing' }
  shell: pwsh
```

```yaml
# Azure DevOps — same gate, build summary dialect
- pwsh: |
    if (-not (Test-Path ./evidence/evaluation-results.json)) { throw 'Evaluation evidence missing' }
    Write-Host "##[section]Harness: $env:AGENT_HARNESS / Model: $env:AGENT_MODEL"
  displayName: Require harness/model record and evaluation evidence
```

A harness upgrade is a migration release: new agent copy, evaluated, old agent kept until proven. Treat harness or model changes in a diff like breaking changes, because behaviour is the change. When the platform moves a default model, the 30-day stay window is a release-calendar item you track and act on.

## References and implementation resources

- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview), [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness), [About agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview) and [FAQ for agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) - capabilities, connected-agent limits, lifecycle and billing.
- [The GitHub Copilot harness in Copilot Studio is now the Microsoft Copilot harness](https://www.microsoft.com/en-us/copilot/blog/copilot-studio/the-github-copilot-harness-in-copilot-studio-is-now-the-microsoft-copilot-harness/) - rename announcement.
- [Run evaluations and view results](https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-agent-evaluation-results) and [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) - evaluation retention, thresholds and credit consumption.
- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) - harness lifecycle within the wider agent ALM guidance.

## Related reading

- [Microsoft Copilot Studio agents and harness lifecycle in ALM](copilot-studio-agents.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

