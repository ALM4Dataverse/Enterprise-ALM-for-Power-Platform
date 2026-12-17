---
description: "How to manage Microsoft Copilot Studio agents in ALM: environments, solutions, source control, deployment, channels, testing and post-deployment steps."
---

# Microsoft Copilot Studio agents in ALM

Copilot Studio agents change more often than classic apps. Instructions, knowledge sources, tools, skills, workflows and the underlying AI model can all change behaviour without a table or app change. Treat each of those changes as a release: make it in development, prove it with evaluations, and promote the same tested solution.

This page covers the general lifecycle for Copilot Studio agents: environments, solutions, source control, deployment, channels and testing. For the current harness rename, read-only managed agents, upgrade copies, model windows, billing and export quirks, see [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md). Keep both pages open when designing agent delivery, because those quirks change how a normal Power Platform solution behaves.

## What an agent release contains

The contents of an agent depend on its harness. Standard harness agents centre on instructions, topics, triggers, variables, entities, knowledge and tools. Microsoft Copilot harness agents centre on instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. Both can use connectors, cloud flows, environment variables and connection references.

Define the release unit before you build anything:

- **The agent definition** includes its instructions and behaviour-shaping configuration. Changes to instructions or prompts are functional changes, not documentation tweaks.
- **Tools and knowledge** may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files. Some knowledge sources and custom topics may live as separate resources or Dataverse tables, so check what travels in the solution rather than assuming linked objects are included.
- **Reusable components** need an owner and version. Standard harness agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once, so plan their release cadence.
- **Connections and configuration** stay outside the definition: environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** are largely environment-specific and aren't fully solution-aware. Plan them as post-deployment steps or automation.

## Set up environments and solutions

Microsoft's Copilot Studio ALM guidance recommends at least three environments: development, test and production. Configure production as production-type and development and test as sandboxes. Use Microsoft Entra security groups to restrict access, and enable Managed Environments on test and production where licensing allows so downstream environments can block unmanaged customisations.

Control knowledge sources consistently across stages. Administrators decide in the Power Platform admin center whether makers can add local file uploads, SharePoint and OneDrive, public websites and other sources. If production blocks a source that test allows, an agent can pass test and fail after deployment. Check the same knowledge permissions, data policies and environment settings in every stage.

A few environment traps catch Copilot Studio teams regularly:

- **Dataverse is required.** Environments without a Dataverse database don't appear as agent-building environments. Dataverse for Teams environments don't support the Microsoft Copilot harness.
- **Trial environments expire.** A Copilot Studio trial environment lasts 30 days; when it expires, agents and associated flows and resources are deleted. Convert it to production before real work depends on it.
- **Don't build in the Microsoft Copilot Chat environment.** It exists for Microsoft 365 billing scenarios, not full Copilot Studio authoring.
- **Default solution syndrome.** Copilot Studio can create agents in a default solution. Create a custom solution with a custom publisher and prefix, and set it as your preferred solution so new agents and components land there automatically.
- **Keep environments only when they earn their place.** An early-release environment to catch platform changes before production, or a production-aligned environment for urgent fixes, can be justified; sprawling near-identical environments usually aren't.

Follow the same solution rules as other Power Platform artefacts: work in unmanaged solutions in development, export and deploy managed packages downstream, promote the same tested artefact rather than rebuilding between test and production, and create separate solutions only when components genuinely need independent deployment. Don't customise a managed agent in a downstream environment. On the Microsoft Copilot harness, a managed agent that doesn't allow customisations opens read-only; change it in the source environment and import an updated solution.

## Put agent definitions in source control

Copilot Studio supports source control at two levels:

- **Solution-level source control.** Dataverse Git integration connects a development environment's solutions to Azure DevOps or GitHub. This suits low-code teams that already work in solutions and use pull requests at solution level.
- **Agent-definition source control.** The Copilot Studio extension for Visual Studio Code clones an agent to local files, including its YAML definition, with IntelliSense and validation. The Copilot Studio CLI and MCP server (preview) let pro-code teams create or pull an agent into a local workspace, review changes as file differences and deploy approved source to named targets.

These options have different failure modes. The Visual Studio Code extension pushes changes directly to the cloud agent, so push only from a branch your team has agreed represents current work. The CLI deploy step updates the cloud draft; it doesn't make the change available to users until the agent is published. Decide which source is authoritative: if makers can still edit in Copilot Studio, pull cloud changes into the local workspace before starting new work, or stale local files will overwrite them.

Keep secrets, token caches, machine-specific registration files, private conversation transcripts and personal configuration out of agent repositories. Review connection reference definitions for environment-specific values before sharing a repository. In pull requests, review behaviour as well as syntax: instructions, tools, knowledge sources, permissions and evaluation cases all matter, and evaluation results make good review evidence.

Service-principal deployment from CI/CD isn't yet available for the Copilot Studio CLI. Until it is, use Power Platform Pipelines or Power Platform Build Tools when you need unattended deployment with a service identity.

## Deploy and complete the post-deployment work

The deployment order mirrors other Power Platform releases:

1. **Deploy dependencies first.** Put custom connector solutions before the connection references and agent solution. Add flows, environment variables and other required objects to the agent solution before export; use **Add required objects** where needed.
2. **Deploy the agent solution** with target environment variable values and connection references supplied through deployment settings.
3. **Configure the settings that aren't solution-aware.** Microsoft currently lists Azure Application Insights, manual authentication settings, Direct Line and web channel security, deployed channels such as Teams and Microsoft Copilot, sharing with makers or end users, and the connections bound to connection references. Add these to a per-environment checklist or automate them where possible.
4. **Publish the imported agent** before sharing it. Reconfigure user authentication where needed and expect the agent icon to take up to 24 hours to appear everywhere. Published agents can also appear in the Microsoft 365 admin centre plugin registry; admins control visibility and permissions at registry level.
5. **Run a smoke test in the target channel.** Open the agent in each deployed channel, confirm authentication and connections, check that knowledge sources resolve, exercise tool calls and verify that users see the right agent. Use a channel display name suffix (preview) with an environment variable, such as `Support Agent (TEST)`, to tell agents apart in Teams and Microsoft Copilot.

That post-deployment list is not optional ceremony. A green solution import proves the package installed; it doesn't prove the agent authenticates, has the right knowledge, calls tools under the right identity or is published to the right channel.

## Testing and quality gates

Agent behaviour changes even when the solution version doesn't. A change to an instruction, knowledge source, tool description, skill or model can alter answers and tool use across many conversations. Build evaluation into every change, not just major releases:

- **Create a regression test set.** Use Agent Evaluation in Copilot Studio to build test sets from a CSV file, AI-generated questions or your own cases. Use methods such as **Answer quality**, **Meaning match**, **Tool use** and **Custom**, then rerun the same set after each change and compare results.
- **Evaluate with a realistic identity.** Each evaluation runs as a selected user profile with that user's knowledge, tools and connections. Use a test profile with the same access as target users, otherwise a passing evaluation can hide permission and connection failures.
- **Keep the evidence.** Each run records the test set, user profile, date and results. Copilot Studio keeps results for 89 days, so export them and store them with the release record.
- **Automate the gate where it pays.** Agent Evaluation is available through an API, so a pipeline can trigger evaluations and attach results. Microsoft's Copilot Agent Kit provides an Agent Review Pipeline for Power Platform Pipelines that dispatches a GitHub Actions workflow, runs deterministic and AI-driven checks, scores the agent and approves or rejects the stage against a threshold. It requires a custom pipelines host, a GitHub repository, an Entra app registration and Copilot credits; the AI stages consume Copilot Studio messages per run.
- **Budget for evaluation cost.** Evaluations and AI-based review consume Copilot Credits. The Microsoft Copilot harness also uses usage-based billing for building, testing and evaluating agents, so estimate cost before running large suites or gating every deployment.

A good gate blocks a specific failure: a missing tool permission, a regression in answer quality, a knowledge source that no longer resolves or an instruction violation. Evaluations are evidence for a release decision, not proof that every real conversation will succeed.

## How common approaches handle Copilot Studio agents

| Approach | Packaging and promotion | Main boundary |
| --- | --- | --- |
| Manual solution export and import | Maker exports from Copilot Studio and imports into the target environment | Slow and easy to miss non-solution-aware settings; little enforced evidence or approval |
| Power Platform Pipelines | Managed solution promotion with staged approvals, connection and variable validation and optional gated extensions | Targets must be managed; platform host and personal pipelines can't be extended; one solution per deployment and one development environment per solution |
| Azure DevOps or GitHub Actions with Build Tools and GitHub Actions | Source control, CI/CD, Solution Checker, environment approvals, evaluation API and custom gates | Team owns pipeline code, identities, secrets, pinning and orchestration |
| Copilot Studio CLI and MCP server (preview) | Local agent definitions, source control, deployment to named targets and evaluation commands | Preview tooling; deploy updates cloud draft and needs publish; no service-principal deployment for CLI yet |
| Maintained frameworks and accelerators | Package solution deployment, ordering, target settings and hooks around the agent solution | Doesn't automate agent authoring, harness migration, evaluation design, channel publishing or sharing |

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

Agents packaged as Power Platform solutions follow the same solution path in ALM4Dataverse: list the agent solution in `alm-config.psd1` after any custom connector solution, let EXPORT and BUILD produce the numbered package, and let DEPLOY and IMPORT apply it with per-target connection references and environment variables discovered by guided setup. Configuration data and bounded hooks can cover repeatable deployment settings, but keep agent-specific post-deployment steps visible in the runbook.

ALM4Dataverse doesn't author or evaluate agents, choose or migrate harnesses, manage models, publish channels, set sharing or manual authentication, configure Application Insights or Direct Line settings, or create connections. Agents on the Microsoft Copilot harness may also open read-only in managed targets, so changes belong in the source environment and a new build. It doesn't replace Copilot Studio's own lifecycle limits; see [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) - environments, solutions, harness lifecycle considerations, source control, testing and deployment tools for Copilot Studio.
- [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) and [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) - custom solutions, preferred solutions, export/import limitations and dependency handling.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) and [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness) - standard, Microsoft Copilot and Customer Conversation harness capabilities.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) - environment access, trial expiry and unsupported environment types.
- [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) and [Automate testing and deployment of agents using pipelines in Power Platform](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-automate-test-deploy) - evaluation gates, prerequisites and credit consumption.
- [Run evaluations and view results](https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-agent-evaluation-results) - Agent Evaluation test sets, methods, user profiles and result retention.
- [Overview of pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/pipelines) and [Extend pipelines in Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines) - staged deployment and extension limits.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment settings for target connections and variables.

## Related reading

- [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Environment roles and topology](environment-topology.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Dataverse deployment settings, connections, and identities](deployment-settings.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Approvals, promotion and recovery](approvals-recovery.md)
- [Glossary](glossary.md)
- [Implement ALM for agents in Microsoft Copilot Studio (training)](https://learn.microsoft.com/en-us/training/modules/implement-alm-agents-power-platform/)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
