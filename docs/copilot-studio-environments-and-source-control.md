---
description: "Copilot Studio environments and source control in ALM: environment traps, solution discipline, Git options, authoritative definitions and secret hygiene."
---

# Copilot Studio environments, solutions and source control

Agent work fails in boring places: a trial environment that expires under a demo, a production environment that blocks the knowledge source test allowed, an agent created in the default solution with no publisher, local YAML quietly overwriting cloud edits nobody pulled. None of these are agent-design problems. They're environment and source-control discipline, and they decide whether the elegant part — instructions, topics, tools — ever reaches users intact.

Two questions govern this chapter. First, **which environments exist and what is each for**: development, test and production with the right types, access and knowledge-source policies, or the agent passes testing and fails on arrival. Second, **what is authoritative**: the cloud agent, the solution in Git, or local agent-definition files — because Copilot Studio lets makers edit in the cloud while pro-code teams edit locally, and whichever source you don't choose explicitly will eventually overwrite the one you did. For the release path itself, see [Microsoft Copilot Studio agents and harness lifecycle in ALM](copilot-studio-agents.md).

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

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

List the agent solution in `alm-config.psd1` after any custom connector solution, keep development source unmanaged in a custom solution with your publisher as preferred, and let the numbered build carry the agent definition downstream. Because `msagent` doesn't yet support unattended service-principal deployment, the ALM4Dataverse pipeline — like Power Platform Build Tools or GitHub Actions — is the delivery route for CI/CD, with publishing, authentication and channel steps owned in the runbook. ALM4Dataverse doesn't create environments, set knowledge-source policies, or decide what's authoritative between cloud and local definitions; those remain your team's explicit choices, recorded before the first release rather than rediscovered during the first incident.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. Providers supply repositories and environments natively; the agent-specific discipline below is yours to build in either custom route.

### Custom Azure DevOps pipeline

Azure DevOps provides repositories, pull requests, environments with approvals and variable groups, and Power Platform Build Tools for solution deployment. Matching the baseline means building the surrounding decisions yourself: environment topology with production-type and sandbox stages, a stated source-of-truth rule between cloud authoring and agent-definition files, review gates that check behaviour, tools and permissions rather than syntax alone, and secret hygiene for local workspaces. The pipeline mechanics are standard; the agent traps are not, and CI will not catch them for you.

### Custom GitHub Actions workflow

GitHub Actions provides repositories, pull-request review, environments and Power Platform actions for solution deployment. The same agent-specific layer is yours to build: authoritative-source rules for `msagent` or extension workflows, environment policy consistency across stages, and evidence that pulls, reviews and evaluations happened before deployment. `msagent`'s lack of service-principal deployment means unattended delivery still runs through solution pipelines in either route — plan for that boundary instead of discovering it in automation.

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

