---
description: "How to manage Microsoft Copilot Studio agents in enterprise ALM: environments, solutions, source control, deployment, channels, testing and lifecycle gates."
---

# Microsoft Copilot Studio agents in ALM

Copilot Studio agents change often: instructions, knowledge sources, tools, skills, workflows and the AI model can change behaviour without a table or app change. Treat each change as a release: make it in development, prove it with evaluations, and promote the same tested solution.

This page covers the general lifecycle for Copilot Studio agents: environments, solutions, source control, deployment, channels and testing. For the current harness rename, read-only managed agents, upgrade copies, model windows, billing and export quirks, see [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md). Keep both pages open: those quirks change how a normal solution behaves.

Copilot Studio agents are not Copilot Managed Runtime (CMR) apps. Agents are authored in Copilot Studio and promoted as solution components, while CMR apps use Microsoft-managed hosting, Git-backed builds and the `ms` CLI. If you are releasing a CMR app, start with [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

## What an agent release contains

The contents of an agent depend on its harness. Standard harness agents centre on instructions, topics, triggers, variables, entities, knowledge and tools. Microsoft Copilot harness agents centre on instructions, knowledge, tools, skills, workflows, MCP servers, connected agents and memory. Customer Conversation harness agents target external voice and chat scenarios and also use Copilot Credits. Standard and Microsoft Copilot harness agents can both use connectors, cloud flows, environment variables and connection references.

Define the release unit before you build anything:

- **The agent definition** includes its instructions and behaviour-shaping configuration. Changes to instructions or prompts are functional changes, not documentation tweaks.
- **Tools and knowledge** may point to connectors, flows, MCP servers, websites, SharePoint, Dataverse tables or uploaded files. Some knowledge sources and custom topics may live as separate resources or Dataverse tables, so check what travels in the solution rather than assuming linked objects are included.
- **Reusable components** need an owner and version. Standard harness agents reuse topics, knowledge, actions and entities through component collections; Microsoft Copilot harness agents reuse skills, workflows, MCP servers and connected agents. Shared components can change several agents at once, so plan their release cadence.
- **Connections and configuration** stay outside the definition: environment variables for settings and secrets, connection references for target connections, and custom connectors in their own solution imported first.
- **Channels, authentication, sharing and telemetry** are largely environment-specific and aren't fully solution-aware. Plan them as post-deployment steps or automation.

## Set up environments and solutions

Microsoft's Copilot Studio ALM guidance recommends at least three environments: development, test and production. Configure production as production-type and development and test as sandboxes. Use Microsoft Entra security groups to restrict access, and enable Managed Environments on test and production where licensing allows so downstream environments can block unmanaged customisations.

Control knowledge sources consistently across stages. Administrators decide in the Power Platform admin centre whether makers can add local file uploads, SharePoint and OneDrive, public websites and other sources. If production blocks a source that test allows, an agent can pass test and fail after deployment. Check the same knowledge permissions, data policies and environment settings in every stage.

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
- **Agent-definition source control.** The Copilot Studio extension for Visual Studio Code clones an agent to local files, including its YAML definition, with IntelliSense and validation. The Copilot Studio CLI (`Microsoft.Agents.Hosting.Cli`, invoked as `msagent`, in preview) lets pro-code teams create or pull an agent into a local workspace, keep definitions and workflows in Git, review changes as file differences and deploy to named development, test and production targets. `msagent deployment create` saves a target, `msagent agent deploy` uploads the definition to the cloud draft (add `--publish` to make it available to users), `msagent agent eval run` evaluates the draft, and `msagent agent pull` brings cloud edits back into the workspace. The CLI is distinct from the `ms` CLI used for Copilot Managed Runtime apps; see [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).

These options have different failure modes. The Visual Studio Code extension pushes changes directly to the cloud agent, so push only from a branch your team has agreed represents current work. The CLI deploy step updates the cloud draft; it doesn't make the change available to users until the agent is published. Decide which source is authoritative: if authors can still edit in Copilot Studio, pull cloud changes into the local workspace before starting new work, or stale local files will overwrite them.

Keep secrets, token caches, machine-specific registration files, private conversation transcripts and personal configuration out of agent repositories. Review connection reference definitions for environment-specific values before sharing a repository. In pull requests, review behaviour as well as syntax: instructions, tools, knowledge sources, permissions and evaluation cases all matter, and evaluation results make good review evidence.

Service-principal deployment from CI/CD isn't yet available for the Copilot Studio CLI (`msagent`); Microsoft lists it as on the roadmap. Until it is, use Power Platform Build Tools, GitHub Actions or your own solution pipeline when you need unattended deployment with a service identity. The CLI still requires interactive sign-in, environment access and licensing; local edits and terminal tests don't bypass cloud billing, connectors or approvals.

## Deploy and complete the post-deployment work

The deployment order mirrors other Power Platform releases:

1. **Deploy dependencies first.** Put custom connector solutions before the connection references and agent solution. Add flows, environment variables and other required objects to the agent solution before export; use **Add required objects** where needed.
2. **Deploy the agent solution** with target environment variable values and connection references supplied through deployment settings.
3. **Configure the settings that aren't solution-aware.** Microsoft currently lists Azure Application Insights, manual authentication settings, Direct Line and web channel security, deployed channels such as Teams and Microsoft Copilot, sharing with makers or end users, and the connections bound to connection references. Add these to a per-environment checklist or automate them where possible.
4. **Publish the imported agent** before sharing it. Reconfigure user authentication where needed and expect the agent icon to take up to 24 hours to appear everywhere. Published agents can also appear in the Microsoft 365 admin centre plugin registry; admins control visibility and permissions at registry level.
5. **Run a smoke test in the target channel.** Open the agent in each deployed channel, confirm authentication and connections, check that knowledge sources resolve, exercise tool calls and verify that users see the right agent. Use a channel display name suffix (preview) with an environment variable, such as `Support Agent (TEST)`, to tell agents apart in Teams and Microsoft Copilot.

That list isn't ceremony: a green import proves the package installed, not that the agent authenticates, has the right knowledge, calls tools under the right identity or reaches the right channel.

## Testing and quality gates

Agent behaviour changes even when the solution version doesn't. A change to an instruction, knowledge source, tool description, skill or model can alter answers and tool use across many conversations. Build evaluation into every change, not just major releases:

- **Create a regression test set.** Use Agent Evaluation in Copilot Studio to build test sets from a CSV file, AI-generated questions or your own cases. Use methods such as **Answer quality**, **Meaning match**, **Tool use** and **Custom**, then rerun the same set after each change and compare results.
- **Evaluate with a realistic identity.** Each evaluation runs as a selected user profile with that user's knowledge, tools and connections. Use a test profile with the same access as target users, otherwise a passing evaluation can hide permission and connection failures.
- **Keep the evidence.** Each run records the test set, user profile, date and results. Copilot Studio keeps results for 89 days, so export them and store them with the release record.
- **Automate the gate where it pays.** Agent Evaluation is available through an API, so release automation can trigger evaluations and attach results to the release record. Microsoft's Copilot Agent Kit also offers an Agent Review Pipeline as a concrete evaluation option: it runs deterministic and AI-driven checks, scores the agent and approves or rejects a deployment against a threshold. Its AI stages consume Copilot credits, so budget for it as above.
- **Budget for evaluation cost.** Evaluations and AI-based review consume Copilot Credits. The Microsoft Copilot harness also uses usage-based billing for building, testing and evaluating agents, so estimate cost before running large suites or gating every deployment.

A good gate blocks a specific failure — a missing tool permission, regression in answer quality, unresolved knowledge source or instruction violation — not every real conversation.

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Use the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline) for solution build and deployment. List the agent solution in `alm-config.psd1` after any custom connector solution and keep development source unmanaged. Configuration data and bounded hooks can cover repeatable deployment settings, but keep agent-specific post-deployment steps visible in the runbook. Check for topic names containing a period before EXPORT because Copilot Studio blocks export of those agents.

ALM4Dataverse doesn't author or evaluate agents, choose or migrate harnesses, manage models, publish channels, set sharing or manual authentication, configure Application Insights or Direct Line settings, or create connections. Agents on the Microsoft Copilot harness may also open read-only in managed targets, so changes belong in the source environment and a new build. It doesn't replace Copilot Studio's own lifecycle limits; see [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md), [configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Custom Azure DevOps pipelines
and custom GitHub Actions workflows are compared here on native capability and on what you
would have to extend or build to match the ALM4Dataverse baseline for agent solutions. Both
providers can package and import the agent solution with Microsoft's Power Platform tooling,
but they don't provide agent-specific export checks, evaluation gates or the post-deployment
Copilot Studio steps. See [Tools and building blocks](tools-and-building-blocks.md) for the
provider tasks, actions and community tools involved.

### Custom Azure DevOps pipeline

Azure Pipelines provides stages, jobs, templates, environments with approvals and checks,
variable groups and Key Vault-backed groups, service connections, pipeline artefacts and
deployment history, while Power Platform Build Tools tasks and the Power Platform CLI cover
solution export, pack, import and deployment settings for connection references and
environment variables. Those primitives can deliver the agent solution, but matching the
ALM4Dataverse baseline would already mean building and maintaining its configured solution
ordering, build-once packages, manifests, hooks, configuration data and evidence, since a
custom pipeline starts without them. Beyond that shared layer, an agent delivery would need
checks that reject topic names containing a period before export, confirm the expected agent
components and connection references, and require evaluation evidence for harness or model
changes; keeping development source unmanaged and deploying custom connector solutions
first; storing evaluation results, harness and model versions as release evidence beyond
Copilot Studio's retention window; and performing the post-import platform steps the
solution doesn't automate, including publishing the agent, configuring user authentication
and channels, sharing it with the right users and groups and running smoke-test
conversations with representative users. The Copilot Studio CLI (`msagent`, in preview)
still lacks unattended service-principal deployment, so any automation around publishing,
sharing or channels depends on an approved API or CLI path and otherwise requires an owned
runbook entry with evidence.

### Custom GitHub Actions workflow

GitHub Actions provides workflows, reusable workflows, composite actions, rulesets and
CODEOWNERS, environments with protection rules and reviewers depending on plan, secrets and
variables, OpenID Connect federation, workflow artifacts, Releases and run history, while
Microsoft's Power Platform Actions and the Power Platform CLI handle solution export, pack,
import and deployment settings. They can build and import the agent solution, but matching
ALM4Dataverse would mean building and maintaining the same configured solution ordering,
immutable numbered packages and manifests, hooks, configuration data, target settings
mapping, drift comparison and evidence reporting rather than relying on raw provider
primitives. Agent-specific gaps to close would include validation that rejects topic names
containing a period and checks solution contents and required settings before import;
deploying custom connector solutions first and keeping development source unmanaged;
attaching evaluation results to harness or model changes; keeping evaluation evidence with
the release record; plan-aware approval gates; and handling post-deployment publishing, user
authentication, channel deployment, sharing and icon display, which remain environment
steps because the Copilot Studio CLI doesn't yet support unattended service-principal
deployment. Anything not covered by an approved API or CLI path needs a runbook step with a
named owner and captured evidence.

## References and implementation resources

- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) - environments, solutions, harness lifecycle considerations, source control, testing and deployment tools for Copilot Studio.
- [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) and [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) - custom solutions, preferred solutions, export/import limitations and dependency handling.
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) and [Compare Copilot Studio agent harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness) - standard, Microsoft Copilot and Customer Conversation harness capabilities.
- [About agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview) and [FAQ for agents powered by the Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) - current harness behaviour, connected-agent limits and lifecycle details.
- [Develop Copilot Studio agents with the CLI](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/agents/cli/) - preview `msagent` CLI for local agent definitions, named deployment targets, publishing and evaluations; service-principal deployment is not yet available.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) - environment access, trial expiry and unsupported environment types.
- [Use the Agent Review Pipeline as a CI/CD gate](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/kit-agent-review-pipeline) - deterministic and AI-driven evaluation checks, thresholds and credit consumption for the Agent Review Pipeline.
- [Run evaluations and view results](https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-agent-evaluation-results) - Agent Evaluation test sets, methods, user profiles and result retention.
- [Pre-populate connection references and environment variables for automated deployments](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools) - deployment settings for target connections and variables.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Microsoft Copilot harness and Copilot Studio lifecycle quirks](copilot-harness-quirks.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Power Platform environments, solutions, and branching models](environments-and-solutions.md)
- [Environment roles and topology](environment-topology.md)
- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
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
