---
description: "How AI assistants and coding agents fit into Power Platform delivery: human approval, scoped tool access, secret handling, evidence and limits."
---

# AI-assisted delivery: agents, tools and trust boundaries

An AI coding assistant or agent can read repository files, explain them, propose a multi-step plan and call tools to prepare a change. That is useful for experienced developers and for teams moving into pro-code for the first time. It also adds a new actor to the delivery path, so the same questions that apply to a pipeline, a hook or a deployment identity apply to it.

Suppose you let a coding agent prepare a change to the case service. Can it also write to the protected branch, trigger a deployment or approve that deployment? Check the accounts and tools it can use, including the operator's existing sign-ins.

## What changes and what does not

Generate-and-review is still authoring. A generated change becomes a release only after it has passed through the same path as any other change: reviewed source, a reproducible build, validation, approval, deployment with target settings and a way to recover. The assistant can lower the effort of producing the change or a plan; it does not make the resulting change trustworthy by itself.

That distinction matters most when the assistant can act beyond suggesting text. A tool that can read files, invoke commands or call an MCP endpoint has a reachable surface. Treat that surface as a trust boundary: define what it can reach, who confirms its actions and what is recorded.

![An external coding agent proposes a change, an operator reviews the plan ID and a separate deployment path protects the target](assets/diagrams/agent-assisted-delivery-controls.svg)

*Figure 1. The reviewer authorises a specific plan. A change to the target calls for a new decision.*

## Treat the assistant as a scoped actor

Least privilege is not only for pipelines. An assistant or agent should get the smallest access that lets it do the job:

- **Separate authoring help from deployment authority.** An assistant helping with setup or source edits should not hold the deployment identity's rights. The generated workflow or pipeline file has its own environment-scoped identity and protection. See [deployment identities and authentication](deployment-identities.md).
- **Read repository context deliberately.** Context should come from the files or screen state the task needs and be refreshed when the user moves. Do not hand the assistant broad secrets, credentials or unrelated source.
- **Bound tool surfaces.** Tools should be registered, validated and narrow. For a local MCP integration, bind to loopback and use a per-session bearer token rather than exposing an unauthenticated port on the network. For an MCP server over Dataverse, restrict allowed environment URLs and run the host with a constrained language mode or other scoped controls.
- **Constrain local tools.** Check which programs an agent can run, which files they can read and whose credentials they inherit. A prompt asking the agent to stay in development isn't an access control.
- **No self-approval.** If an assistant can propose a plan, it should not also hold an approval or execute bypass. Explicit confirmations for high-risk steps and repository edits should stay with the operator. Approval to edit source is still not deployment approval; that gate remains in the release path.

## Plan, confirm, approve and execute

A clear sequence is easier to review and defend than an open-ended agent loop.

1. **Limit the context.** Supply the task, relevant repository files and intended target. Exclude credentials and customer records.
2. **Inspect the proposal.** Check the actual actions and file changes, not just the agent's explanation. Compare the selected target with the change request.
3. **Decide what to authorise.** Record the plan identifier and who reviewed it. A tool reporting that a plan is ready hasn't decided whether it's appropriate.
4. **Apply the reviewed plan.** If the branch or target has changed, stop. Review a replacement plan separately. Don't let an unattended retry authorise new work.
5. **Record what happened.** Plans, approvals, confirmations, actions and outcomes belong with the delivery evidence. Secrets, tokens and personal data are redacted from logs and prompts.

A plan can be valid and still be wrong for the team's intent. Human review of the resulting source diff and the normal pull-request checks remain necessary.

## Model choice, data and secrets

An external coding agent may use a hosted model or a model you run yourself. A Model Context Protocol (MCP) server exposes tools or data to the agent. Choosing where the model runs doesn't decide which tools it can use.

Key habits:

- **Keep secrets out of prompts, logs and source.** Sign-in state and API keys belong in the operating system's protected storage or the CI secret store, never in repository files or generated configuration. Redact tokens in logs and allow the operator to copy a session token without exposing it broadly.
- **Choose the model deliberately.** Model quality, availability, quota, residency and retention differ by service and plan. Treat model choice like any other dependency with licensing and data-protection implications.
- **Do not send more than the task needs.** Prefer current screen context and the smallest relevant repository files over dumping the whole repository or tenant details.
- **Respect organisation policy.** Tenant-wide AI settings, connector and MCP allow lists, DLP and content security policy can override local choices. See [governance and operations](governance-and-operations.md) and [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md) for runtime agent controls, which are separate from authoring tools.

## Confirmation fatigue and secure defaults

A plan-approval prompt is only a useful control when the operator can judge the decision it presents. Asking a person to approve dozens of routine actions a day, or asking a contributor with little pro-code experience to assess a generated script, produces confirmation fatigue: the click stops being evidence of understanding.

Design for that reality. Keep prompts for high-risk choices where a person's decision actually changes the outcome, and make those prompts state the effect and the safer option. Put limits and verification around routine actions instead: scoped tools, read-only context by default, no standing secrets, automatic checks, staged rollout and recovery. [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) sets out the team view.

![Four layers around AI-assisted delivery - limit blast radius, verify automatically, make high-risk steps deliberate and detect and recover - with residual risk accepted explicitly by an owner](assets/diagrams/security-in-depth-ai-change.svg)

*Figure 2. Do not rely on a person catching every subtle generated risk at a prompt. Limit what can happen, verify mechanically, reserve decisions for high-risk steps, detect problems and own the residual risk.*

## Supply chain and network boundaries

The assistant is not the only new component. The model endpoint, local helper, MCP servers, tools, packages and client extensions are dependencies in the delivery path. Select and review them deliberately, pin and verify what runs, keep credentials out of prompts and code, and watch for version or permission changes. [Release supply chain security](release-supply-chain.md) covers dependency pinning and integrity; the [briefing page's supply-chain section](pro-code/security-with-ai-agents.md#ai-tools-are-part-of-the-supply-chain) summarises it for teams.

Allowing the shared Power Platform API host through a firewall doesn't restrict the environment selected by a request. Check the identity that each tool uses, including any delegated user session. [Separate permissions per target](deployment-identities.md) and restrict tool destinations too.

Try a read-only test with synthetic data. Ask the development assistant to inspect the production case schema. Its tool policy should reject the target before sending a request. Record the tool, intended target, decision and time in the tool audit log. Check separately that the development principal has no production role. If the tool records no denial, don't claim its logs prove enforcement.

## Helping a team learn

Give a new contributor an exercise in a disposable clone. Have them ask the agent to add a solution, review the proposed files and explain the target. Then change the source before applying. Can they recognise the stale plan and show why the original decision no longer covers the new state?

Be honest about what the assistant cannot do. It cannot guarantee generated code is correct, it may misunderstand the environment, and it does not replace review or target validation. For teams new to pro-code, the assistant can be a useful explainer and first-draft partner, but pairing and fast checks still carry the learning. [Teams without a pro-code background](pro-code/skills-and-support.md) discusses that support model.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

An external coding agent can use the application's `AGENTS.md` and the `alm4d` command-line interface (CLI). Guided setup records branches, solutions and mappings in `alm-config.psd1`. Review proposed changes against the pinned version. Apply the reviewed plan by ID, then review the resulting source before BUILD. Keep DEPLOY and production approval under separate permissions.

An agent with shell access can use whatever credentials you make available. Scope those permissions outside the prompt. For more information see [using the CLI from agents](https://alm4dataverse.github.io/stable/cli/agents/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Separate proposed changes from privileged execution. In Azure DevOps, run build validation on an isolated pool without access to production connections. In GitHub Actions, run `pull_request` validation with a read-only token and no environment secrets. Never check out an untrusted proposal in a privileged job just to collect its output.

Have the release job start from a reviewed commit. Compare assistant tool logs with repository and deployment audit records. If the agent could modify the checks, require a second reviewer responsible for those checks.

## References and implementation resources

- [Using the CLI from agents](https://alm4dataverse.github.io/stable/cli/agents/) and [applying a plan](https://alm4dataverse.github.io/stable/cli/apply/) — structured results, stale plans and recovery.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what remains with the team.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - platform controls for review, permissions and approvals.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - scoped deployment identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) - tenant policy and governance context.
- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) and [Use Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - fast code and package checks for generated changes.

## Related reading

- [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md)
- [Deployment identities, authentication, and credential lifecycle](deployment-identities.md)
- [Securing the release supply chain](release-supply-chain.md)
