---
description: "How teams give AI assistants and coding agents scoped access, keep human approval separate and keep secrets and delivery identities protected."
---

# Identity, access and trust boundaries for AI tooling

AI coding assistants and agents are no longer only text suggesters. They can read repository files, propose multi-step plans, call tools through a standard interface and, in some setups, help prepare or apply changes. That makes them actors in the delivery system, even when they are helpful and well behaved.

The practical question is not whether to trust an AI tool. It is what the tool is allowed to read, change, propose or approve, and which human or pipeline identity remains accountable for the result.

## The short version

- Treat an AI assistant or agent as a scoped actor, not as an extension of a senior administrator.
- Separate what an assistant can propose from what a person or deployment pipeline may approve or execute.
- Use short-lived, least-privilege identities for deployment; prefer workload identity federation or managed identity over long-lived secrets.
- Keep secrets out of prompts, logs and repository files. Secret values and operator-only confirmations should remain manual.

## Know which actor is doing what

A delivery path can involve a human operator, an AI assistant or agent, a local helper process, a repository, a pipeline identity, a target environment and a secret store. Drawing the boundary makes clear that an assistant preparing a plan is not the same as a pipeline deploying a build.

![Trust boundaries around an AI assistant: operator, local helper or MCP endpoint, tool allowlist, read-only repository context, deployment pipeline identity, target environment and secrets store](../assets/diagrams/agent-trust-boundaries.svg)

*Figure 1. Separate the operator, assistant, local helper or tool endpoint, repository context, deployment identity and secrets boundary. The assistant proposes within its sandbox; it does not inherit the pipeline's authority.*

Local assistants may use a helper compiled on the machine, a loopback-only MCP endpoint with a per-session token, or a hosted model endpoint. Each adds a boundary that needs thought: what code runs locally, which packages or updates are downloaded, which tools can be invoked and whether repository content or environment details leave the machine. [AI-assisted delivery: agents, tools and trust boundaries](../ai-agents-in-delivery.md) covers these mechanics and their limits.

## Plan approval is not deployment approval

A useful pattern is **plan, review, then apply**. Ask for a proposal that names the target and the files or actions involved. Check those details yourself. If another change lands before you act, review the new proposal rather than carrying the old decision forward.

![Sequence showing an operator asking for a change, an agent returning a validated plan, explicit confirmations and approval, then execution or a pull request and a separate deployment identity and approval](../assets/diagrams/agent-plan-approve-sequence.svg)

*Figure 2. The assistant proposes; the operator approves; the deployment pipeline uses its own identity and approval. A plan approval is not a production deployment approval.*

Two separations matter most:

- **No self-approval.** The tool that proposes a change should not also approve it. An MCP or assistant surface should not expose an approval or execute tool that lets it bypass the operator. Confirmations and secrets that only the operator should handle remain manual.
- **Deployment approval stays with people and the platform.** Deploying the resulting build to test or production still uses the pipeline's environment protection, approval gates and least-privilege identity. See [approvals and promotion](../approvals-and-promotion.md).

## Separate human decisions from machine permissions

It helps a team to write down who may do what. An assistant may be allowed to read repository context and propose a plan; a human operator may approve that plan and confirm high-risk steps; the pipeline identity may deploy a specific built artefact; nobody should let an assistant read secrets or approve its own repository edit.

![Authority matrix showing actions from reading context and proposing plans through editing the repository, approving plans, accessing secrets and deploying, mapped to assistant, human operator and deployment pipeline](../assets/diagrams/agent-authority-matrix.svg)

*Figure 3. An authority matrix makes the intended split explicit: propose, approve, execute and access secrets are different permissions held by different actors.*

The same thinking applies to connections. If an assistant or MCP server can query a Dataverse environment, give it a scoped allowlist and a constrained runspace or token rather than a broad administrator login. Prefer workload identity federation or managed identity for pipelines over client secrets, scope credentials to one environment and rotate anything long-lived. [Deployment identities](../deployment-identities.md), [release supply chain security](../release-supply-chain.md) and [governance and operations](../governance-and-operations.md) cover the detailed controls.

A maker asks an assistant to change the case form. The assistant edits local files using the maker's file access. A reviewer approves the change in Git. A separate build job reads the reviewed commit. Only the protected deployment job can use the production identity. Ask who could change that last job. If the assistant can grant itself access by editing a file, the earlier prompts offer little protection.

## Which account will the tool use?

A local agent may be able to run a command using your existing sign-in. Try the task in a separate workspace with limited credentials. Ask the operator to show the account and target before any write, then check the resulting activity log.

Do not assume a capability is available in your tenant because it appears in a demonstration. Check current status, supported hosts, permission needs and data-handling behaviour before enabling it, and keep the normal pull-request, build and approval controls in place regardless of which assistant produced a change. **PREVIEW** comparisons such as Environment Analysis can also be incomplete or incorrect; treat them as evidence to investigate, not permission.

## Questions for your team

- Which AI tools can currently read our repositories or connect to our environments, and under whose account?
- Can an assistant propose, edit, approve or deploy? Are those permissions separated?
- Are secrets ever pasted into prompts, notes or generated files, and would we notice?
- What evidence is kept when an assistant suggests a change that later reaches production?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Guided setup's authentication step configures each environment's deployment identity and process owner. Use workload identity federation where supported. Keep the branch mapping in `alm-config.psd1` and credentials in protected platform stores. A coding agent preparing a change doesn't need the identity that DEPLOY uses.

Review the actual target and plan before applying a configuration change. Approval of that plan doesn't approve a release. For more information see [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [CLI plans](https://alm4dataverse.github.io/stable/cli/agents/).

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps, authorise a service connection for the deployment pipeline only. In GitHub Actions, scope the cloud identity's trust to the approved repository and deployment environment. Keep the assistant outside both. Use the audit trail to show who reviewed source, who approved production and which identity performed the write.

## References and implementation resources

- [Using the CLI from agents](https://alm4dataverse.github.io/stable/cli/agents/) — what a command can change and what its result tells you.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - short-lived, scoped deployment identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) - tenant policy and Conditional Access context.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - permissions, secrets and runner controls.

## Related reading

- [Security when AI agents and new contributors join](security-with-ai-agents.md)
- [Deployment identities, authentication, and credential lifecycle](../deployment-identities.md)
- [Promoting one build through ordered environments in Power Platform](../approvals-and-promotion.md)
