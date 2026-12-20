---
description: "Manage Microsoft Copilot Studio agents and harness lifecycle in enterprise ALM: solutions, source control, deployment, evaluation, quirks and gates."
---

# Microsoft Copilot Studio agents and harness lifecycle in ALM

Copilot Studio agents change often: instructions, knowledge sources, tools, skills, workflows and the AI model can change behaviour without a table or app change. Treat each change as a release: make it in development, prove it with evaluations, and promote the same tested solution. This chapter combines the general agent lifecycle with the harness facts and Copilot Studio quirks that change how a normal solution behaves.

Copilot Studio agents are not Copilot Managed Runtime (CMR) apps. Agents are authored in Copilot Studio and promoted as solution components; CMR apps use Microsoft-managed hosting, Git-backed builds and the `ms` CLI. For a CMR app, start with [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

## What an agent release contains

The contents depend on the harness. Standard harness agents centre on instructions, topics, triggers, variables, entities, knowledge and tools. Microsoft Copilot harness agents centre on instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. Both can use connectors, cloud flows, environment variables and connection references.

Define the release unit before you build anything:

- **Agent definition** — instructions and behaviour-shaping configuration; prompt changes are functional changes, not documentation tweaks.
- **Tools and knowledge** — may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files; some knowledge sources and custom topics live as separate resources or Dataverse tables, so check what travels.
- **Reusable components** — standard agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once.
- **Connections and configuration** — environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** — largely environment-specific and not fully solution-aware; plan post-deployment steps or automation.

## Harnesses, models, and lifecycle behaviours

A harness is the runtime layer between the model and agent configuration. Three are documented: **Microsoft Copilot** (formerly GitHub Copilot), **Customer Conversation** and **standard**. Lifecycle advice applies across all three, but portability differs:

- **Standard harness** suits bounded, rule-based topics; reuse is through component collections (topics, knowledge, actions, entities). It uses existing Copilot Studio licensing and doesn't support skills or memory.
- **Microsoft Copilot harness** suits long-running, reasoning-heavy processes; building blocks are instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. It uses usage-based Copilot Credits for building, testing, evaluation and runtime; Dataverse for Teams environments don't support it.
- **Customer Conversation harness** targets external voice and chat scenarios with multi-agent escalation and also uses Copilot Credits.

The reasoning-heavy harness launched in 2026 as the **GitHub Copilot harness** and was renamed the **Microsoft Copilot harness** in October 2026. Older posts, screens and third-party guides still use the old name. Existing agents keep working with no capability or billing change, but record current and legacy names in architecture notes so nobody mistakes a rename for a new product. The Microsoft Copilot harness isn't the GitHub Copilot coding assistant and needs no GitHub Copilot subscription or GitHub administration; using the Copilot Studio CLI or MCP server from AI coding tools including GitHub Copilot CLI is an authoring path, not the runtime harness.

### Managed agents can be read-only

On the Microsoft Copilot harness, an agent deployed in a managed solution that doesn't allow customisations opens **read-only** in the target. You can't fix it by editing production. Change the agent in the source environment, rebuild or re-export and import an update. Check managed properties and unmanaged-customisation settings before promising post-deployment edits, and include read-only checks in smoke tests.

### Upgrading from the standard harness creates a new agent

Upgrading a standard harness agent to the Microsoft Copilot harness creates a **new agent copy**, not an in-place update. Treat it as a migration release: add the new agent to the right solution and publisher, evaluate it against the original's core scenarios, plan channels, sharing, authentication, connections and telemetry separately, and keep the old agent available until the new one is proven. Agents created on the Microsoft Copilot harness can't be transferred back to the standard harness.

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

Evaluations and AI-based review consume Copilot Credits or Copilot Studio messages. The Microsoft Copilot harness charges usage-based credits for building, testing and evaluation, not only end-user conversations; standard harness agents keep the existing licensing model. Large evaluation suites and mandatory AI review on every commit are a cost decision, so distinguish smoke checks from full regression suites. Agent Evaluation results are kept for 89 days, so export them with release evidence.

## Environments, solutions, and source control

Copilot Studio ALM guidance recommends at least three environments: development, test and production. Configure production as production-type and development and test as sandboxes. Restrict access with Microsoft Entra security groups, and enable Managed Environments on test and production where licensing allows so downstream environments can block unmanaged customisations. Control knowledge sources consistently: administrators decide in the Power Platform admin centre whether makers can add local file uploads, SharePoint and OneDrive, public websites and other sources. If production blocks a source that test allows, an agent can pass test and fail after deployment; check knowledge permissions, data loss prevention (DLP) policies and environment settings in every stage.

Environment traps catch Copilot Studio teams regularly:

- **Dataverse is required.** Environments without Dataverse don't appear as agent-building environments; Dataverse for Teams doesn't support the Microsoft Copilot harness.
- **Trial environments expire.** A Copilot Studio trial lasts 30 days; when it expires, agents and associated flows and resources are deleted. Convert it to production before real work depends on it.
- **Don't build in the Microsoft Copilot Chat environment.** It exists for Microsoft 365 billing scenarios, not full Copilot Studio authoring.
- **Default solution syndrome.** Create a custom solution with a custom publisher and prefix, and set it as your preferred solution so new agents and components land there.
- **Keep environments only when they earn their place.** An early-release or production-aligned environment can be justified; sprawling near-identical environments usually aren't.

Use the same solution rules as other Power Platform artefacts: work in unmanaged solutions in development, deploy managed packages downstream, promote the same tested artefact rather than rebuilding, and split solutions only when components need independent deployment. Don't customise a managed agent downstream: on the Microsoft Copilot harness a managed agent that doesn't allow customisations opens read-only, so change it in the source environment and import an updated solution.

Copilot Studio also supports source control at two levels:

- **Solution-level source control.** Dataverse Git integration connects a development environment's solutions to Azure DevOps or GitHub. This suits low-code teams that already work in solutions and use pull requests at solution level.
- **Agent-definition source control.** The Copilot Studio extension for Visual Studio Code clones an agent to local YAML files with IntelliSense and validation. The Copilot Studio CLI (`Microsoft.Agents.Hosting.Cli`, invoked as `msagent`, in preview) lets pro-code teams create or pull an agent into a local workspace, keep definitions and workflows in Git, review file differences and deploy to named development, test and production targets. `msagent deployment create` saves a target, `msagent agent deploy` uploads the definition to the cloud draft (add `--publish` to make it available to users), `msagent agent eval run` evaluates the draft, and `msagent agent pull` brings cloud edits back. The CLI is distinct from the CMR `ms` CLI.

These options fail differently. The Visual Studio Code extension pushes directly to the cloud agent, so push only from an agreed current branch. The CLI updates the cloud draft; it doesn't reach users until the agent is published. Decide what is authoritative: if authors can still edit in Copilot Studio, pull cloud changes before new work or stale local files will overwrite them.

Keep secrets, token caches, machine-specific registration files, private conversation transcripts and personal configuration out of repositories. Review connection reference definitions for environment-specific values before sharing. Review pull requests for behaviour as well as syntax: instructions, tools, knowledge sources, permissions and evaluation cases matter, and evaluation results make good evidence. `msagent` doesn't yet support service-principal deployment from CI/CD; Microsoft lists it as on the roadmap. Until then, use Power Platform Build Tools, GitHub Actions or your solution pipeline for unattended deployment. The CLI still requires interactive sign-in, environment access and licensing; local edits and terminal tests don't bypass cloud billing, connectors or approvals.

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
