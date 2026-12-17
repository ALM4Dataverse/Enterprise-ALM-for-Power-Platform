---
description: "Latest Microsoft Copilot harness (formerly GitHub Copilot harness) quirks for Copilot Studio ALM: naming, upgrades, models, billing and limits."
---

# Microsoft Copilot harness and Copilot Studio lifecycle quirks

Copilot Studio's new reasoning-heavy harness has changed names, capabilities and delivery rules faster than most ALM processes. Launched in 2026 as the **GitHub Copilot harness**, it was renamed the **Microsoft Copilot harness** in October 2026 and coexists with the standard and Customer Conversation harnesses. Older posts, product screens and third-party guides may still show the GitHub Copilot name during the rollout.

This page collects the quirks affecting planning, source control, deployment and testing, as documented by Microsoft in late 2026. Preview labels and billing move quickly; re-check the linked official pages.

## What the harness is, and what it isn't

A harness is the runtime layer between the AI model and your agent configuration. It decides when to call the model, what instructions, knowledge, tools, skills and memory to send, how to interpret results and how to recover from failed steps. The model supplies reasoning; the harness orchestrates the task.

Three harnesses are currently described in Microsoft's Copilot Studio guidance:

| Harness | Fits best | Main building blocks | ALM and billing quirks |
| --- | --- | --- | --- |
| **Microsoft Copilot harness** (formerly GitHub Copilot harness) | Long-running, reasoning-heavy processes with many sources or ambiguous steps | Instructions, knowledge, tools, skills, workflows, MCP servers, connected agents, memory; native files and code interpreter | Usage-based Copilot Credits for use, building, testing and evaluation; managed agents can be read-only; upgrading a standard agent creates a new agent |
| **Standard harness** | Bounded, rule-based conversations with explicit topics | Topics, triggers, variables, entities, knowledge, actions, tools and component collections | Existing Copilot Studio licensing model; no skills or memory; component collections are the reuse mechanism |
| **Customer Conversation harness** | Customer-facing voice and chat scenarios needing escalation and multi-agent architecture | Conversation flows, knowledge, skills and human escalation | Usage-based Copilot Credits; aimed at external web/voice channels rather than internal agents |

Don't confuse the Microsoft Copilot harness with the **GitHub Copilot coding assistant**. The harness runs inside Copilot Studio and follows that environment's governance and billing. It doesn't require a GitHub Copilot subscription, GitHub Enterprise Cloud or GitHub administration. The Copilot Studio CLI and MCP server can be used from AI coding tools including GitHub Copilot CLI (preview), but that is a separate authoring path, not the runtime harness.

Existing agents keep working with no capability or billing change, but UI labels, documentation and search results may disagree during the rollout. Record the current and legacy harness names in architecture notes so nobody mistakes a rename for a different product.

## Harness capabilities that change the design

The harness choice isn't just a performance switch; it changes which components exist and what can be reused. Current comparison guidance shows real limits:

- **Prompt tools are gone on the Microsoft Copilot harness.** Standard agents can use prompts; Microsoft Copilot harness agents use **skills**, reusable Markdown instruction packages activated when a request matches.
- **Skills and memory are harness-specific.** Standard harness agents don't support them. Microsoft Copilot harness agents can use both, plus workflows, MCP servers and connected agents.
- **Knowledge support differs.** SharePoint, Dataverse tables, websites, file upload and Graph connectors appear across both, but **Azure AI Search knowledge isn't currently supported on the Microsoft Copilot harness**. Computer use is planned rather than available. Check the current comparison before promising feature parity.
- **Connected agents are same-harness only.** A Microsoft Copilot harness connected agent can delegate only to other Microsoft Copilot harness agents. There's no supported way to connect a standard agent and a Microsoft Copilot harness agent so they can invoke each other, which constrains multi-agent designs and harness upgrades.
- **Reuse works differently.** Standard agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared Microsoft Copilot skills send updates to recipients, so changes can reach several agents at once; review them before production.
- **Code interpreter and sandboxing differ.** Code interpreter is opt-in on the standard harness and native on the Microsoft Copilot harness, where each task runs in a Copilot Studio-governed sandbox. Creating and editing Word, Excel, PowerPoint and PDF files is part of that harness's value.
- **A more capable harness can overwork a simple task.** Microsoft warns that using the Microsoft Copilot harness on a small, bounded scenario can add latency and Copilot Credit consumption without improving the outcome.

## Lifecycle quirks to design around

### Managed agents can be read-only

When an agent on the Microsoft Copilot harness is deployed through a managed solution that doesn't allow customisations, it opens read-only in the target environment. You can't fix it by editing the agent in production. Change it in the environment where it was authored, export a new solution version and import it through your normal pipeline. Confirm the target environment's managed properties and unmanaged-customisation settings before relying on direct edits, and review your post-import verification and smoke tests accordingly.

### Upgrading from the standard harness creates a new agent

Microsoft's lifecycle guidance is explicit: upgrading a standard harness agent to the Microsoft Copilot harness creates a new agent — a copy of the original — rather than mutating it in place. Treat that as a migration release, not a configuration toggle:

- Add the new agent to the right solution and publisher.
- Evaluate it against the original agent's core scenarios before switching channels or users.
- Plan channel publishing, sharing, authentication, telemetry and connections separately for the new agent.
- Check connected agents and reusable components; standard and Microsoft Copilot agents can't invoke each other directly.
- Keep the old agent available for rollback until the new one has proven itself, then retire it deliberately.

Conversely, an agent created on the Microsoft Copilot harness can't be transferred to the standard harness. Microsoft can create a Microsoft Copilot harness agent from a standard harness agent, but the reverse path isn't supported. Decide the harness deliberately at the start of an agent's life.

### Model changes are releases

When Copilot Studio moves an agent to a new default model, Microsoft currently allows the agent to remain on its current model for up to **30 days**. Use that window to run your evaluation set against the new model in development and test before production moves. Model changes can alter response quality, latency and credit consumption even though the solution version and agent instructions haven't changed.

Record the selected model and harness in release notes or evaluation evidence, include model upgrades in your testing calendar, and don't assume a model change is invisible to the business. Some reasoning models and emerging agentic capabilities are available only through the Microsoft Copilot harness, which is another reason to keep harness and model choices visible in architecture decisions.

### Availability and environment constraints

Not every Power Platform environment can run these agents:

- **Dataverse is required.** Copilot Studio agent-building environments need a Dataverse database.
- **Dataverse for Teams environments don't support the Microsoft Copilot harness.** Upgrade to Dataverse if you need it.
- **Trial environments expire after 30 days** and delete the agents and associated resources inside them. Convert to production before real work depends on them.
- **The Microsoft Copilot Chat environment isn't an authoring environment** for full Copilot Studio agents. Don't build production agents there.

### Billing and evaluation cost

The Microsoft Copilot harness uses usage-based billing through Copilot Credits for use and for AI-driven authoring, testing and evaluation. Standard harness agents keep the pre-existing Copilot Studio licensing model, and Microsoft 365 Copilot licensed users continue to get fair use on Copilot Chat or standard harness agents. Customer Conversation agents also use Copilot Credits. Build, test and evaluation activity can consume credits, not only end-user conversations.

That affects ALM directly. Large evaluation suites, frequent gated deployments and AI-based review steps consume Copilot Studio messages or credits each run. Estimate cost before making evaluation a mandatory gate on every commit, and separate smoke checks from full regression suites. Microsoft's Agent Review Pipeline notes that its AI evaluation stages consume Copilot Studio messages per evaluation run.

## Export and import quirks

Microsoft's Copilot Studio export guidance lists limitations that ordinary Power Platform pipeline checklists miss:

- **Keep the source solution unmanaged.** Copilot Studio guidance says a managed solution can't be exported from its export experience; if you change the source solution to managed, you need a new solution. Keep development source unmanaged and let your Power Platform export or CI create the managed package.
- **Not all components and properties travel.** Agent instructions are included, but some custom topics and knowledge sources might not be included if stored as separate resources or Dataverse tables. Conversation ID, CDS Bot ID and environment ID don't transfer, and the imported agent may be missing elements such as its icon and channel details.
- **Comments don't export.** Topic-level and node-level comments are lost. Keep design rationale in reviewed source or release notes.
- **A period in a topic name blocks export.** A solution containing an agent with a period (`.`) in any topic name can't be exported. Add a naming check to pre-export validation.
- **Add components before export.** Add topics, flows and environment variables to the agent's solution before export, using **Add required objects** where needed. Removing an agent from a solution doesn't remove its components; remove them separately.
- **Never edit agent components directly in the solution.** Removing or changing topics and other components directly from a solution causes export and import to fail. Make changes through normal Copilot Studio authoring.
- **Custom connectors must go first.** Import custom connectors in a separate solution before the connection references and agent solution, as covered in [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md).
- **Publish and reconfigure after import.** An imported agent must be published before it can be shared, user authentication must be configured again, and an icon may take up to 24 hours to appear. Published agents can appear in the Microsoft 365 admin centre plugin registry automatically; visibility and permissions there are managed separately.

These gaps make a post-deployment checklist part of the release, not an afterthought.

## Components that aren't solution-aware

Some Copilot Studio settings don't move with a solution. Configure them in each target environment or automate them:

- Azure Application Insights settings
- Manual authentication settings
- Direct Line and web channel security settings
- Deployed channels, including Teams and Microsoft Copilot
- Sharing with other makers or end users
- Connections bound to connection references in the target environment

The **channel display name suffix** (preview) helps distinguish agents across environments in Teams and Microsoft Copilot by appending an environment variable value to the display name, for example `Support Agent (TEST)`. Treat it as a release check: a production agent that still shows a test suffix, or a test agent with no suffix, causes confusion during acceptance testing.

## Code-first authoring and CLI preview quirks

The solution path is still the main lifecycle route, but Microsoft offers two code-first options:

- **Copilot Studio extension for Visual Studio Code.** Clones an agent to a local folder with YAML definitions and validation. Pushing from the extension saves directly to the cloud agent, so push only from an agreed current branch. Review changes in Git first, and decide who may edit the cloud agent directly.
- **Copilot Studio CLI and MCP server (preview).** Creates or pulls an agent into a local workspace, reviews file changes and deploys approved source to named development, test and production targets. Deploying updates the cloud draft; publishing makes changes available to users. It can also work with AI coding tools such as GitHub Copilot CLI.

The key ALM gap is unattended deployment: service-principal deployment from CI/CD isn't yet available for the CLI. Until it is, use Power Platform Pipelines or Power Platform Build Tools for unattended, approved deployments. Keep credentials, token caches, machine-specific registration files, private conversation transcripts and personal configuration out of the repository, and review connection reference definitions for environment-specific values before sharing source.

## Adopting the Microsoft Copilot harness safely

A practical checklist before moving agents to the new harness:

1. Record the harness, model, solution and channel plan, including legacy GitHub Copilot labels.
2. Check the target environment isn't Dataverse for Teams, has Dataverse and provides the required knowledge sources and tools.
3. Decide whether you're creating a new agent or copying a standard one; plan evaluation, channels, sharing and retirement for both.
4. Review feature gaps such as Azure AI Search, prompts vs skills and connected-agent compatibility; check managed-solution read-only behaviour.
5. Budget Copilot Credits for build, test, evaluation and runtime, and put export limitations, non-solution-aware settings and channel smoke tests in the deployment checklist.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

ALM4Dataverse doesn't wrap, rename, upgrade or evaluate Copilot Studio harnesses. If an agent is packaged as a Power Platform solution, ALM4Dataverse can build and deploy that solution in configured dependency order with target connection references, environment variables, hooks and configuration data. It can't make a harness migration reversible, change model defaults, publish channels, configure manual authentication, Application Insights or Direct Line, or update the Microsoft 365 registry. Those steps belong in Copilot Studio and in your environment runbook; see [Copilot Studio agents in ALM](copilot-studio-agents.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

</aside>

## References and custom-pipeline building blocks

- [Establish an application lifecycle management (ALM) strategy for Microsoft Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) - harness lifecycle considerations, post-deployment settings, export limitations, source control and evaluation gates.
- [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) and [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) - solution export rules, components, publishing and post-import behaviour.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview), [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness) and [About agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview) - current harness capabilities, feature differences and billing.
- [Microsoft Copilot harness overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/microsoft-copilot-harness-overview) and [FAQ for agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) - component model, connected-agent limitations and harness behaviour.
- [The GitHub Copilot harness in Copilot Studio is now the Microsoft Copilot harness](https://www.microsoft.com/en-us/copilot/blog/copilot-studio/the-github-copilot-harness-in-copilot-studio-is-now-the-microsoft-copilot-harness/) - Microsoft's rename announcement and scope clarification.
- [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) - evaluation architecture, prerequisites and Copilot Credit consumption.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) - environment requirements, trial expiry and unsupported environments.
- [Implement ALM for agents in Microsoft Copilot Studio (training)](https://learn.microsoft.com/en-us/training/modules/implement-alm-agents-power-platform/) - Microsoft's ALM learning path.

## Related reading

- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Environment roles and topology](environment-topology.md)
- [Branching strategies and environments](branching-strategies.md)
- [Environment settings, connections and secrets in ALM](artifacts/environment-settings-secrets.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [A Power Platform testing strategy for ALM](testing-strategy.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Approvals, promotion and recovery](approvals-recovery.md)
- [Glossary](glossary.md)
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
