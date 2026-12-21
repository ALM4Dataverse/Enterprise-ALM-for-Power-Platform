---
description: "How AI assistants and coding agents fit into Power Platform delivery: human approval, scoped tool access, secret handling, evidence and limits."
---

# AI-assisted delivery: agents, tools and trust boundaries

An AI coding assistant or agent can read repository files, explain them, propose a multi-step plan and call tools to prepare a change. That is useful for experienced developers and for teams moving into pro-code for the first time. It also adds a new actor to the delivery path, so the same questions that apply to a pipeline, a hook or a deployment identity apply to it.

This chapter covers the general concepts: what an assistant may read, propose, change or approve; how human approval and deployment identity stay separate; how secrets and model choice are handled; and what evidence remains. The detailed setup steps live in ALM4Dataverse documentation.

## What changes and what does not

Generate-and-review is still authoring. A generated change becomes a release only after it has passed through the same path as any other change: reviewed source, a reproducible build, validation, approval, deployment with target settings and a way to recover. The assistant can lower the effort of producing the change or a plan; it does not make the resulting change trustworthy by itself.

That distinction matters most when the assistant can act beyond suggesting text. A tool that can read files, invoke commands or call an MCP endpoint has a reachable surface. Treat that surface as a trust boundary: define what it can reach, who confirms its actions and what is recorded.

![Control flow around AI-assisted delivery showing user context and read-only repository access, validated plan from registered actions, operator confirmations and approval, constrained host execution and recorded evidence](assets/diagrams/agent-assisted-delivery-controls.svg)

*Figure 1. Controls around an AI assistant or agent: scoped context, validated plans from registered actions, explicit operator confirmations, bounded execution and recorded evidence.*

## Treat the assistant as a scoped actor

Least privilege is not only for pipelines. An assistant or agent should get the smallest access that lets it do the job:

- **Separate authoring help from deployment authority.** An assistant helping with setup or source edits should not hold the deployment identity's rights. The generated workflow or pipeline file has its own environment-scoped identity and protection. See [deployment identities and authentication](deployment-identities.md).
- **Read repository context deliberately.** Context should come from the files or screen state the task needs and be refreshed when the user moves. Do not hand the assistant broad secrets, credentials or unrelated source.
- **Bound tool surfaces.** Tools should be registered, validated and narrow. For a local MCP integration, bind to loopback and use a per-session bearer token rather than exposing an unauthenticated port on the network. For an MCP server over Dataverse, restrict allowed environment URLs and run the host with a constrained language mode or other scoped controls.
- **Constrain local helpers.** A helper compiled or downloaded on the machine should be pinned, verified and cached deliberately. Local execution may be suitable for setup helpers; when a host cannot support the helper safely, report the assistant as unavailable and keep normal setup working.
- **No self-approval.** If an assistant can propose a plan, it should not also hold an approval or execute bypass. Explicit confirmations for high-risk steps and repository edits should stay with the operator. Approval to edit source is still not deployment approval; that gate remains in the release path.

## Plan, confirm, approve and execute

A clear sequence is easier to review and defend than an open-ended agent loop.

1. **Assemble a bounded context.** The assistant receives the current screen or dashboard context, the relevant repository view and a refreshed understanding of the setup or task. Sensitive values are excluded.
2. **Propose a plan from known actions.** The plan is validated against registered tools or actions rather than free-form shell commands. If a step is not supported, say so; do not pretend it happened.
3. **Let the operator decide.** The operator sees the plan and approves it. High-risk steps, repository file edits and destructive operations need their own confirmation. Secret entry and operator-only confirmations stay manual and are not delegated to the model.
4. **Execute within a bounded host.** Code runs in a child process or isolated collectible load context with a stop control and bounded loop. Failures are reported clearly and retries do not widen the scope silently.
5. **Record what happened.** Plans, approvals, confirmations, actions and outcomes belong with the delivery evidence. Secrets, tokens and personal data are redacted from logs and prompts.

A plan can be valid and still be wrong for the team's intent. Human review of the resulting source diff and the normal pull-request checks remain necessary.

## Model choice, data and secrets

Assistants can use a hosted coding subscription, a user-supplied model endpoint and key (bring your own key, or BYOK), or a local MCP connection without a model sign-in. Each has different data-handling and cost implications. The team should agree which options are allowed before rolling them out.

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

Network segmentation rarely solves environment isolation in Power Platform. Requests reach a central Power Platform API host and the environment is selected by the request, not by a separate network path. A token is valid in every environment where its principal has an application user and roles, so a firewall that allows the service does not stop that token from reaching production. Use a distinct identity per environment where practical, scope roles and application users, and treat agent or MCP identities as additional principals. [Deployment identities and authentication](deployment-identities.md) and the [briefing page's network section](pro-code/security-with-ai-agents.md#network-controls-do-not-isolate-environments) explain the practical limits.

## Preview, limits and support for learning teams

Assistant features move quickly and some are **PREVIEW** or experimental. In ALM4Dataverse, the optional setup assistant is off by default and its feature page records current host support, download behaviour, model options and limits. Do not assume that a feature listed in a demonstration exists in your version or hosting tool; check the current release and product documentation.

Be honest about what the assistant cannot do. It cannot guarantee generated code is correct, it may misunderstand the environment, and it does not replace review or target validation. For teams new to pro-code, the assistant can be a useful explainer and first-draft partner, but pairing and fast checks still carry the learning. [Teams without a pro-code background](pro-code/skills-and-support.md) discusses that support model.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse keeps assistant use optional and separate from deployment authority. Guided setup offers an off-by-default **PREVIEW** assistant for the browser and dashboard: choose GitHub Copilot, a user-supplied model endpoint or a local MCP connection; helpers download lazily, pinned and checksum-verified on first use. The assistant proposes validated plans from registered actions, while repository edits, high-risk steps and secrets still require operator confirmation. It never holds deployment credentials or approves its own plan. Normal setup continues if the host cannot run the helper. Repository-level options such as solution mappings, static analysis enforcement and warning suppressions stay in `alm-config.psd1` through guided setup. Confirm current status and supported hosts in the setup documentation. For more information see [ALM4Dataverse automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Custom pipelines do not normally include an in-product assistant. Treat AI-produced changes as ordinary pull requests and enforce the same controls on Azure DevOps and GitHub.

- **Authoring stays outside the pipeline.** Developers and agents open pull requests. Required reviewers, CODEOWNERS and branch policies protect hooks, workflow files and configuration on both platforms.
- **Use scoped identities for automation.** In GitHub, grant `id-token: write` only to the job that needs federation and set explicit `permissions`. In Azure DevOps, use workload identity federation on the service connection and restrict who can approve environments.
- **Keep secrets out of generated code and logs.** Use platform secret stores, mask outputs and reject committed `.env` files or keys. Review any tool integration or MCP endpoint the team allows for network exposure and token handling.

```yaml
# GitHub Actions - least-privilege job that validates a PR without deploying
on: [pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - run: pac solution check --path ./out/ContosoCore.zip --outputDirectory ./reports
```

On Azure DevOps, the equivalent is a branch policy build validation using the same pack and check steps, with a narrow service connection for any environment access. Where an assistant or MCP tool is allowed outside the pipeline, isolate its credentials from deployment and log what it proposed.

## References and implementation resources

- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - current assistant preview, guided setup and repository configuration.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what remains with the team.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), [Deployments and environments in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) and [Pipeline deployment approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) - platform controls for review, permissions and approvals.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - scoped deployment identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) and [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) - tenant policy and governance context.
- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) and [Use Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - fast code and package checks for generated changes.

## Related reading

- [The pro-code shift](pro-code-shift.md)
- [The pro-code shift: identity, access and trust boundaries](pro-code/identity-and-trust.md)
- [The pro-code shift: security when AI agents and new contributors join](pro-code/security-with-ai-agents.md)
- [The pro-code shift: teams without a pro-code background](pro-code/skills-and-support.md)
- [Deployment identities and authentication](deployment-identities.md)
- [Release supply chain security](release-supply-chain.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Governance and operations](governance-and-operations.md)
- [Branching, reviews and repository hygiene](branches-and-reviews.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md)
