---
description: "Copilot Studio ALM quirks for the Microsoft Copilot harness (formerly GitHub Copilot): naming, upgrades, models, billing, exports and limits."
---

# Microsoft Copilot harness and Copilot Studio lifecycle quirks

Copilot Studio's reasoning-heavy harness launched in 2026 as the **GitHub Copilot harness** and was renamed the **Microsoft Copilot harness** in October 2026. Older posts, product screens and third-party guides still use the old name. Existing agents keep working with no capability or billing change, but the language around the harness is unsettled.

This page is limited to the quirks that change an ALM plan: harness selection, managed solutions, upgrades, model changes, testing cost, export limits and post-deployment settings. Microsoft's detailed feature and billing guidance remains authoritative; re-check the linked pages because previews and prices move.

## Harness facts that affect delivery

A harness is the runtime layer between the model and agent configuration. Three harnesses are currently documented: **Microsoft Copilot** (formerly GitHub Copilot), **Customer Conversation** and **standard**. Most lifecycle advice applies across all three, but portability differs:

- **Standard harness** suits bounded, rule-based topics; reuse is through component collections (topics, knowledge, actions, entities). It uses the existing Copilot Studio licensing model and doesn't support skills or memory.
- **Microsoft Copilot harness** suits long-running, reasoning-heavy processes; its building blocks are instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. It uses usage-based Copilot Credits for building, testing, evaluation and runtime. Dataverse for Teams environments don't support it.
- **Customer Conversation harness** targets external voice and chat scenarios with multi-agent escalation; it also uses Copilot Credits.

The Microsoft Copilot harness isn't the **GitHub Copilot coding assistant** and doesn't require a GitHub Copilot subscription or GitHub administration. The Copilot Studio CLI and MCP server can be used from AI coding tools including GitHub Copilot CLI, but that is an authoring path, not the runtime harness. Record both the current and legacy harness names in architecture notes so nobody mistakes a rename for a new product.

## Lifecycle quirks that change the ALM plan

### Managed agents can be read-only

On the Microsoft Copilot harness, an agent deployed in a managed solution that doesn't allow customisations opens **read-only** in the target. You can't fix it by editing production. Change the agent in the source environment, rebuild or re-export the solution and import an update. Check managed properties and unmanaged-customisation settings before promising post-deployment edits, and include read-only checks in smoke tests.

### Upgrading from the standard harness creates a new agent

Upgrading a standard harness agent to the Microsoft Copilot harness creates a **new agent copy**, not an in-place update. Treat it as a migration release: add the new agent to the right solution and publisher, evaluate it against the original's core scenarios, plan channels, sharing, authentication, connections and telemetry separately, and keep the old agent available until the new one is proven. Agents created on the Microsoft Copilot harness can't be transferred back to the standard harness.

### Connected agents are same-harness only

Microsoft Copilot harness connected agents can delegate only to other Microsoft Copilot harness agents. There's currently no supported way for a standard agent and a Microsoft Copilot harness agent to invoke each other. That limits multi-agent designs and complicates a partial migration: upgrading one agent may require upgrading its connected agents too.

### Feature gaps that affect a migration

Check the current comparison before moving an existing standard agent. On the Microsoft Copilot harness:

- Prompt tools are replaced by **skills**, reusable Markdown instruction packages.
- **Azure AI Search knowledge** isn't currently supported; SharePoint, Dataverse tables, websites, file upload and Graph connectors are.
- **Computer use** is listed as planned rather than available.
- **Skills and memory** are Microsoft Copilot harness features; standard agents don't support them.
- **Shared skills** deliver updates to recipients, so one change can reach several agents. Review shared component changes before production.
- Code interpreter is native rather than opt-in, and file creation/editing is built in for Office and PDF outputs.

Microsoft also warns that using the Microsoft Copilot harness for a small, bounded task can add latency and Copilot Credit consumption without improving the result. Match the harness to the task.

### Model changes are releases

When Copilot Studio moves an agent to a new default model, Microsoft currently lets you keep the agent on its current model for up to **30 days**. Use that window to run the evaluation set against the new model in development and test before production moves. Record the harness and model in release evidence; a model change can alter answers, latency and cost even when the solution and instructions don't change.

### Evaluation and billing quirks

Evaluations and AI-based review consume Copilot Credits or Copilot Studio messages. The Microsoft Copilot harness charges usage-based credits for building, testing and evaluation, not only end-user conversations; standard harness agents keep the existing licensing model. That makes large evaluation suites and mandatory AI review on every commit a cost decision, so distinguish smoke checks from full regression suites. Agent Evaluation results are kept for 89 days, so export them with release evidence.

### Environment availability and trials

Agent-building environments need Dataverse. Trial environments expire after **30 days** and delete their agents and associated resources; convert to production before real work depends on them. The Microsoft Copilot Chat environment isn't an authoring environment for full Copilot Studio agents. Keep knowledge-source permissions and data policies consistent across stages so an agent that passes test doesn't fail in production because a source is blocked.

## Export, import and post-deployment quirks

Microsoft's Copilot Studio export guidance lists limitations that ordinary Power Platform checklists miss:

- **Keep the source solution unmanaged.** Copilot Studio guidance says a managed solution can't be exported from its export experience; if you change the source solution to managed, you need a new solution. Keep development source unmanaged and let your Power Platform export or CI create the managed package.
- **Not all components and properties travel.** Instructions are included, but some custom topics and knowledge sources might not be included if stored as separate resources or Dataverse tables. Conversation ID, CDS Bot ID and environment ID don't transfer; imported agents may lose icon and channel details.
- **Comments don't export.** Topic-level and node-level comments are lost. Keep design rationale in reviewed source or release notes.
- **A period in any topic name blocks export.** Add a topic naming check before export.
- **Add components before export.** Add topics, flows and environment variables to the agent's solution before export, using **Add required objects**. Removing an agent doesn't remove its components; remove those separately.
- **Never edit agent components directly in the solution.** Removing or changing topics directly in a solution causes export and import to fail. Use normal Copilot Studio authoring.
- **Custom connectors must go first.** Import custom connectors in a separate solution before the connection references and agent solution, as covered in [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md).
- **Publish and reconfigure after import.** An imported agent must be published before sharing, user authentication must be configured again, and icons may take up to 24 hours to appear. Published agents can appear in the Microsoft 365 admin centre plugin registry automatically; visibility and permissions there are managed separately.

Some settings aren't solution-aware and need per-environment configuration: Azure Application Insights, manual authentication, Direct Line and web channel security, deployed channels including Teams and Microsoft Copilot, sharing with makers or users, and connections bound to connection references. The **channel display name suffix** (preview) appends an environment variable to distinguish agents in Teams and Microsoft Copilot, for example `Support Agent (TEST)`.

## Code-first preview quirks

Microsoft also offers agent-definition source control:

- **Visual Studio Code extension.** Clones an agent to local YAML files. Pushing from the extension saves directly to the cloud agent, so push only from an agreed current branch and decide who may still edit the cloud agent directly.
- **Copilot Studio CLI (`msagent`, preview).** Installs as `Microsoft.Agents.Hosting.Cli`, creates or pulls a local workspace and deploys approved source to named development, test and production targets created with `msagent deployment create`. Deploying updates the cloud draft; `--publish` makes changes available to users. Use `msagent agent pull` to bring cloud changes into a local workspace and keep credentials, token caches, transcripts and machine-specific registration out of Git. It can be used from AI coding tools such as GitHub Copilot CLI. The separate `ms` CLI and CMR projects are covered in [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

Service-principal deployment from CI/CD isn't yet available for the Copilot Studio CLI; Microsoft lists it as on the roadmap. Use Power Platform Build Tools, GitHub Actions or your own solution pipeline for unattended deployment until it is. Keep credentials, token caches, machine registration files, private transcripts and personal configuration out of the repository, and review connection reference definitions before sharing source.

## ALM checklist for the Microsoft Copilot harness

1. Record harness, model, solution and channel plan, including legacy GitHub Copilot labels.
2. Check the target isn't Dataverse for Teams, has Dataverse and provides the needed knowledge sources and tools.
3. Decide whether you're creating a new agent or copying a standard one; plan evaluation, channels, sharing and retirement for both.
4. Review feature gaps such as Azure AI Search, prompts vs skills and connected-agent compatibility, plus managed read-only behaviour.
5. Budget credits for build, test, evaluation and runtime; put export limits, non-solution-aware settings and channel smoke tests in the release checklist.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Baseline: [ALM4Dataverse setup baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse doesn't wrap, rename, upgrade or evaluate Copilot Studio harnesses. If an agent is packaged as Power Platform solution components, list its solution after any custom connector solution in `solutions` to build and deploy it with target connection references, environment variables, hooks and configuration data. It can't reverse a harness migration, change model defaults, publish channels, configure manual authentication, Application Insights or Direct Line, or update the Microsoft 365 registry; those steps belong in Copilot Studio and the environment runbook. See [Copilot Studio agents in ALM](copilot-studio-agents.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match the ALM4Dataverse baseline for harness-bound agents.
Neither provider knows about harness selection, model changes, managed read-only behaviour or
Copilot Studio's lifecycle limits; those remain Copilot Studio and runbook responsibilities
in every route. See [Tools and building blocks](tools-and-building-blocks.md) for the
provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure Pipelines provides stages and jobs, templates, environments with approvals and checks,
variable groups, service connections, pipeline artefacts and deployment history, while Power
Platform Build Tools tasks and the Power Platform CLI cover solution export, pack, import and
deployment settings for connection references and environment variables. They can deliver a
solution that contains an agent, but matching ALM4Dataverse would mean building and
maintaining its configured solution ordering, build-once packages, manifest, target settings
mapping, hooks, configuration data and evidence reporting first. On top of that baseline, a
harness-aware delivery would have to add and maintain gates that fail when a topic name
contains a period, a required connection reference or environment variable is missing, or a
harness migration or model change has no attached evaluation result; make the 30-day
model-change window and trial expiry explicit in the release calendar; and treat publishing,
authentication, channel configuration and sharing as controlled post-deployment work with a
named owner, because solution import doesn't perform them. Calling the Copilot Studio API or
CLI from automation depends on supported unattended service-principal access, which isn't
currently available; exported evaluation results and harness and model versions belong in the
release record because Agent Evaluation retains results for a limited period.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and
CODEOWNERS, environments with protection rules and reviewers depending on plan, secrets and
variables, OpenID Connect federation, workflow artifacts, Releases and run history, while
Microsoft's Power Platform Actions and the Power Platform CLI cover solution export, pack,
import and deployment settings. They can build and import the agent solution, but matching
ALM4Dataverse would require building and maintaining the same configured solution ordering,
numbered immutable packages, manifests, hooks, configuration data, target settings mapping,
drift comparison and evidence reporting, plus plan-aware approval gates. Harness-specific
extensions would include validation that rejects topic names containing periods, checks that
the managed solution contains the expected agent components, and a gate that requires an
attached evaluation result for any harness or model change; keeping evaluation evidence with
the release record beyond Copilot Studio's retention period; recording legacy and current
harness labels, model changes and channel plans with the deployment; and tracking trial
expiry and managed read-only behaviour in smoke tests. Publishing, authentication, channel
configuration and sharing remain owned environment steps because the Copilot Studio CLI
doesn't yet support unattended service-principal deployment.

## References and implementation resources

- [Establish an application lifecycle management (ALM) strategy for Microsoft Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) - harness lifecycle considerations, post-deployment settings, export limitations, source control and evaluation gates.
- [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) and [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) - export rules, components, publishing and post-import behaviour.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview), [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness) and [About agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview) - current harness capabilities and billing.
- [FAQ for agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) - connected-agent limits and harness behaviour.
- [The GitHub Copilot harness in Copilot Studio is now the Microsoft Copilot harness](https://www.microsoft.com/en-us/copilot/blog/copilot-studio/the-github-copilot-harness-in-copilot-studio-is-now-the-microsoft-copilot-harness/) - Microsoft's rename announcement.
- [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) - evaluation architecture, prerequisites and credit consumption.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) - environment requirements, trial expiry and unsupported environments.
- [Implement ALM for agents in Microsoft Copilot Studio (training)](https://learn.microsoft.com/en-us/training/modules/implement-alm-agents-power-platform/) - Microsoft's ALM learning path.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Custom connectors and API integrations in ALM](artifacts/custom-connectors.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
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
