---
description: "Copilot Studio environments and source control in ALM: environment traps, solution discipline, Git options, authoritative definitions and secret hygiene."
---

# Copilot Studio environments, solutions and source control

Agent work fails in boring places: a trial environment that expires under a demo, a production environment that blocks the knowledge source test allowed, an agent created in the default solution with no publisher, local YAML quietly overwriting cloud edits nobody pulled. None of these are agent-design problems. They're environment and source-control discipline, and they decide whether the elegant part — instructions, topics, tools — ever reaches users intact.

What environments exist, and what each is for, decides whether an agent reaches users at all: development, test and production need the right types, access and knowledge-source policies, or the agent passes testing and fails on arrival.

What is authoritative is the second question: the cloud agent, the solution in Git, or local agent-definition files. Copilot Studio lets makers edit in the cloud while pro-code teams edit locally, and whichever source you don't choose explicitly will eventually overwrite the one you did. For the release path itself, see [Microsoft Copilot Studio agents and harness lifecycle in ALM](copilot-studio-agents.md).

## Environments, solutions, and source control

Copilot Studio ALM guidance recommends at least three environments: development, test and production. Configure production as production-type and development and test as sandboxes. Restrict access with Microsoft Entra security groups, and enable Managed Environments on test and production where licensing allows so downstream environments can block unmanaged customisations.

Control knowledge sources consistently: administrators decide in the Power Platform admin centre whether makers can add local file uploads, SharePoint and OneDrive, public websites and other sources. If production blocks a source that test allows, an agent can pass test and fail after deployment. Check knowledge permissions, data loss prevention (DLP) policies and environment settings in every stage.

Environment traps catch Copilot Studio teams regularly:

- **Dataverse is required.** Environments without Dataverse don't appear as agent-building environments; Dataverse for Teams doesn't support the Microsoft Copilot harness.
- **Trial environments expire.** A Copilot Studio trial lasts 30 days; when it expires, agents and associated flows and resources are deleted. Convert it to production before real work depends on it.
- **Don't build in the Microsoft Copilot Chat environment.** It exists for Microsoft 365 billing scenarios, not full Copilot Studio authoring.
- **Default solution syndrome.** Create a custom solution with a custom publisher and prefix, and set it as your preferred solution so new agents and components land there.
- **Keep environments only when they earn their place.** An early-release or production-aligned environment can be justified; sprawling near-identical environments usually aren't.

Use the same solution rules as other Power Platform artefacts: work in unmanaged solutions in development, deploy managed packages downstream, promote the same tested artefact rather than rebuilding, and split solutions only when components need independent deployment. Don't customise a managed agent downstream: on the Microsoft Copilot harness a managed agent that doesn't allow customisations opens read-only, so change it in the source environment and import an updated solution.

Copilot Studio also supports source control at two levels:

- **Solution-level source control.** Dataverse Git integration connects a development environment's solutions to Azure DevOps or GitHub. This suits low-code teams that already work in solutions and use pull requests at solution level.
- **Agent-definition source control.** The Copilot Studio extension for Visual Studio Code clones an agent to local YAML files with IntelliSense and validation. The Copilot Studio CLI (`Microsoft.Agents.Hosting.Cli`, invoked as `msagent`, in preview) lets pro-code teams create or pull an agent into a local workspace, keep definitions and workflows in Git, review file differences and deploy to named development, test and production targets. `msagent deployment create` saves a target, `msagent agent deploy` uploads the definition to the cloud draft, `msagent agent eval run` evaluates it, and `msagent agent pull` brings cloud edits back. Publishing the draft is a separate step before users see it. The CLI is distinct from the CMR `ms` CLI.

These options fail differently. The Visual Studio Code extension pushes directly to the cloud agent, so push only from an agreed current branch. The CLI updates the cloud draft; it doesn't reach users until the agent is published. Decide what is authoritative: if authors can still edit in Copilot Studio, pull cloud changes before new work or stale local files will overwrite them.

Keep secrets, token caches, machine-specific registration files, private conversation transcripts and personal configuration out of repositories. Review connection reference definitions for environment-specific values before sharing. Review pull requests for behaviour as well as syntax: instructions, tools, knowledge sources, permissions and evaluation cases matter, and evaluation results make good evidence.

`msagent` doesn't yet support service-principal deployment from CI/CD; Microsoft lists it as on the roadmap. Until then, use Power Platform Build Tools, GitHub Actions or your solution pipeline for unattended deployment. The CLI still requires interactive sign-in, environment access and licensing, and local edits or terminal tests don't bypass cloud billing, connectors or approvals.

When AI agents or contributors new to pro-code also edit local files, authority is even more important: a local agent can propose a clean-looking change against a stale clone while the cloud agent has moved on. Name the authoritative surface, pull before editing and reconcile conflicts in one reviewed source. [Who is the source of truth?](pro-code/source-of-truth.md) covers the team decision, and [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) covers confirmation fatigue and identity limits.

![Three candidate sources for one Copilot Studio agent - cloud authoring, solution Git integration and local agent definition files - pointing to one explicitly chosen authoritative source](assets/diagrams/agent-source-authority.svg)

*Figure 1. Choose one authoritative source per agent and reconcile the others through a deliberate pull, review and publish process.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supports Copilot Studio agents through the normal solution pipeline, because the definition CLI has no unattended service-principal deployment yet. Decide authority explicitly — cloud authoring, Dataverse Git integration or local definition files — and keep secrets, token caches and transcripts out of repositories.

To configure this, list each agent solution in `alm-config.psd1` after connectors and, in guided setup's solutions step, create a custom solution with your publisher as preferred. Environment creation, knowledge-source policy and trial expiry stay yours. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/) and the parent chapter [Copilot Studio agents](copilot-studio-agents.md).

## Implementing this in your own Azure DevOps or GitHub pipelines

Delivery is solution import either way. The pipeline decisions are which definition source is authoritative and how it reaches the pipeline without interactive sign-in.

```yaml
# GitHub Actions — solution pipeline carries the definition; CLI authoring stays interactive
- uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
  with:
    environment-url: ${{ vars.DATAVERSE_URL }}
    app-id: ${{ vars.POWERPLATFORM_CLIENT_ID }}
    tenant-id: ${{ vars.POWERPLATFORM_TENANT_ID }}
    client-secret: ${{ secrets.POWERPLATFORM_CLIENT_SECRET }}
    solution-file: ./out/ContosoAgent.zip
- run: ./scripts/publish-and-smoke.ps1 -EnvironmentUrl $env:DATAVERSE_URL
  shell: pwsh
```

```yaml
# Azure DevOps
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoAgent.zip'
```

The definition CLI (`msagent`) is an interactive authoring loop. Pull cloud changes before local work, keep secrets, transcripts and token caches out of Git, and review pull requests for behaviour rather than file diffs alone. Until unattended deployment exists there, solution pipelines are the CI/CD path; record that boundary in the runbook instead of scripting around an interactive sign-in.

## References and implementation resources

- [Establish an application lifecycle management (ALM) strategy](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/alm) — environments, solutions, harness lifecycle, source control, testing and deployment tools.
- [Create and manage solutions in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-overview) and [Export and import agents using solutions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-solutions-import-export) — custom and preferred solutions, export/import limits, dependencies and publishing.
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience) — environment access, trial expiry and unsupported environment types.
- [Develop Copilot Studio agents with the CLI](https://learn.microsoft.com/en-us/copilot/managed-runtime/developer/agents/cli/) — preview `msagent` CLI for local definitions, deployment targets, publishing and evaluations; service-principal deployment is not yet available.

## Related reading

- [Microsoft Copilot Studio agents and harness lifecycle in ALM](copilot-studio-agents.md)
- [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md)
- [Power Platform environments, roles and topology](environment-topology.md)
- [Structuring a Power Platform source repository](repository-structure.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)

