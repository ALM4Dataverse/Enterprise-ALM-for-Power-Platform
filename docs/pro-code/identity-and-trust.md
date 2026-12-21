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

A helpful pattern is **plan, then approve, then apply**. The assistant assembles a proposed plan from actions or tools the setup actually knows about. The operator reviews the plan, confirms high-risk steps and only then allows the change to proceed. Some steps, such as editing repository files or changing setup options, need an explicit plan approval of their own.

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

Two limits matter when people are not security specialists. First, approval prompts do not compensate for a broad identity: if someone approves a plausible-looking plan they cannot fully assess, scoped permissions and automatic checks still have to contain the damage. Second, a firewall does not separate Power Platform environments because requests share the central service endpoint; a token reaches every environment where its principal has roles. Use distinct principals and roles per environment, and read [Security when AI agents and new contributors join](security-with-ai-agents.md) for the confirmation-fatigue and supply-chain side.

## Preview status and practical limits

Assistant and MCP integrations are evolving quickly. In ALM4Dataverse, the optional setup assistant is **PREVIEW** and experimental, and its hosting, model choice, MCP and local helper behaviour carry limits described in the product documentation. Some features depend on service sign-in, organisation policy or licensing. Its saved choices and sign-in state are kept for the user on the local machine rather than being written into the application repository.

Do not assume a capability is available in your tenant because it appears in a demonstration. Check current status, supported hosts, permission needs and data-handling behaviour before enabling it, and keep the normal pull-request, build and approval controls in place regardless of which assistant produced a change. **PREVIEW** comparisons such as Environment Analysis can also be incomplete or incorrect; treat them as evidence to investigate, not permission.

## Questions for your team

- Which AI tools can currently read our repositories or connect to our environments, and under whose account?
- Can an assistant propose, edit, approve or deploy? Are those permissions separated?
- Are secrets ever pasted into prompts, notes or generated files, and would we notice?
- What evidence is kept when an assistant suggests a change that later reaches production?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse makes deployment identity an explicit per-environment setup choice. Guided setup's authentication step can create or reuse the app registration, prefers workload identity federation on Azure DevOps and GitHub, warns when identities are reused across environments and records the process owner; environment bindings and options live in `alm-config.psd1` and protected platform stores. The optional setup assistant is **PREVIEW** and experimental: it proposes validated plans, requires operator approval for repository edits and high-risk steps, holds no deployment credentials and keeps secrets manual. Separate principals per environment and tenant policy remain your design. For more information see [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Create a service connection or app registration per environment and grant its application user only that environment's roles. Prefer workload identity federation or managed identity over stored secrets. Keep authoring tools, MCP endpoints and agent sessions on separate scoped identities; never let them reuse the deployment identity.

```yaml
# GitHub Actions - job-scoped OIDC identity and explicit permissions
permissions:
  contents: read
  id-token: write
jobs:
  deploy-test:
    runs-on: windows-latest
    environment: TEST
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - uses: azure/login@<full-commit-sha>
        with:
          client-id: ${{ vars.TEST_CLIENT_ID }}
          tenant-id: ${{ vars.TENANT_ID }}
```

```yaml
# Azure DevOps - environment-bound service connection and approval
jobs:
  - deployment: DeployTest
    environment: TEST
    pool: { vmImage: windows-latest }
    strategy:
      runOnce:
        deploy:
          steps:
            - task: PowerPlatformImportSolution@2
              inputs:
                authenticationType: PowerPlatformSPN
                PowerPlatformSPN: 'PowerPlatform-TEST'
                SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
```

On Azure DevOps, scope pipeline authorisation to each service connection and variable group and put approvals on the environment. On GitHub, keep secrets at environment scope and require reviewers where the plan provides them. Do not create one broad service principal reused across development, test and production: a token can reach every environment where that principal has an application user and roles, and a firewall cannot select an environment for it. Remove unused credentials and rotate remaining secrets with an overlap, including any credentials held by desktop helpers or MCP tools.

## References and implementation resources

- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - current assistant status, setup options and framework boundaries.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - short-lived, scoped deployment identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) - tenant policy and Conditional Access context.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - permissions, secrets and runner controls.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [AI-assisted delivery: agents, tools and trust boundaries](../ai-agents-in-delivery.md)
- [Deployment identities and authentication](../deployment-identities.md)
- [Security when AI agents and new contributors join](security-with-ai-agents.md)
- [Release supply chain security](../release-supply-chain.md)
- [Approvals and promotion](../approvals-and-promotion.md)
- [Governance and operations](../governance-and-operations.md)
- [Review and quality at agent speed](review-and-quality.md)
- [Copilot Managed Runtime apps in ALM](../copilot-managed-runtime.md)
