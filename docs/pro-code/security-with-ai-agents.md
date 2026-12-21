---
description: "How teams keep AI-assisted delivery secure when people cannot accurately assess every prompt, covering confirmation fatigue, supply chain and scoped access."
---

# Security when AI agents and new contributors join

AI agents prepare changes and call tools, and people who have never written pro-code are now making changes with them. Both are useful. Both make one old assumption unsafe: that a person will carefully read and correctly judge every warning, plan and approval prompt before anything happens.

Security has to assume that people will sometimes click through a plausible-looking prompt, especially when they lack the experience to assess what the agent produced. That is not a reason to exclude people or ban AI. It is a reason to design controls so that a mistaken click does not hand over the environment.

## The short version

- A confirmation prompt is not a security control when the person cannot judge the output and is asked dozens of times a day. Design safe defaults and limits instead.
- Keep the assistant and its tools inside the same supply-chain discipline as every other dependency: select, pin, verify and update them deliberately.
- Power Platform uses a central service endpoint for all environments. Network firewalls cannot separate development from production; scoped identities and roles must do that work.
- Ask people to decide only what they can genuinely assess. Accept residual risk explicitly, with an owner and review date.

## Prompts are not proof of review

The idea behind plan-and-approve is sound: the agent proposes and a person decides. It breaks down as a primary defence when the volume of prompts rises and the person's ability to judge each one falls. A maker new to pro-code is shown a detailed plan involving a pipeline setting or a deployment script; it looks like technical boilerplate; they approve it because they do not want to block the team. Nothing malicious happened, yet an unknown change passed the gate.

![Comparison of prompt-only safety under delivery pressure, where repeated approvals lead people to click through, with controls that do not depend on perfect vigilance such as limiting scope, automatic verification, deliberate high-risk steps and detection](../assets/diagrams/confirmation-fatigue.svg)

*Figure 1. Repeated prompts do not turn a person into a reviewer. Controls should limit what a wrong click can do, verify automatically and reserve human decisions for questions people can actually judge.*

This is the **confirmation fatigue** problem. If every routine action asks for permission, people learn that the fastest path is to click yes. If the actions are complex and the person has limited experience, they may not know what they are agreeing to. "Some level of accepting risk" is unavoidable; pretending that every prompt is an informed security decision is worse than admitting it. The alternative is to make the prompt mean something: keep prompts for high-impact choices, show the specific effect and the safer option, and put limits and automatic checks around the rest. [Teams without a pro-code background](skills-and-support.md) covers how to avoid putting inexperienced contributors in positions where they feel forced to approve without understanding.

## Controls that do not depend on perfect vigilance

If a person cannot reliably catch every subtle risk in an agent's output, the delivery design must catch or contain it before and after the click. Layer controls so the failure of one does not expose production:

![Four layers around AI-assisted delivery - limit blast radius, verify automatically, make high-risk steps deliberate and detect and recover - followed by a distinct residual risk accepted with an owner and review date](../assets/diagrams/security-in-depth-ai-change.svg)

*Figure 2. Limit what can happen, verify what people cannot, make high-risk steps deliberate and detect recovery needs. Residual risk remains, but it is named and owned.*

- **Limit the blast radius.** Give assistants and agents narrow tools, scoped context and no standing access to production secrets or deployment identities. Prefer read-only context; allowlist the tools and endpoints they can call. A wrong suggestion then cannot become an unreviewed production change on its own.
- **Verify mechanically.** Static analysis, unit tests with test doubles, pull-request build validation, configuration warnings and deployment validation do not get tired or impressed by confident prose. They are not infallible, but they are repeatable and cheaper than asking someone who cannot read code to inspect a diff.
- **Make high-risk steps deliberately different.** Production deployment, changes to hooks or pipeline files, identity changes and data migration should require an owner or peer who can assess them, not a routine yes on the same dialog as a harmless formatting edit. Stage risky changes through non-production targets and feature flags where the risk fits.
- **Detect and recover.** Assume some bad change gets through. Keep logs, monitoring, environment comparison and a tested recovery plan so the team can find and fix it quickly. Evidence should record what the assistant proposed and what the person approved, without keeping secrets or personal data.

The same logic applies to [review and quality](review-and-quality.md) and [approvals and promotion](../approvals-and-promotion.md): the human gate is valuable for intent and risk, not as a substitute for technical controls.

## AI tools are part of the supply chain

Adding an assistant adds dependencies. A hosted coding model, a desktop client helper, an MCP server, a plugin, a package or an action in a workflow all execute code or receive context on the team's behalf. A tool that was helpful yesterday can change version or be compromised like any other dependency.

![Supply chain from model and assistant through tools and MCP servers, dependencies, and build and release, with controls to select, pin, scope secrets and watch for changes](../assets/diagrams/ai-tooling-supply-chain.svg)

*Figure 3. Models, client helpers, MCP tools, packages and workflow actions are part of the delivery supply chain. Each layer needs deliberate selection, pinned versions, scoped credentials and an update routine.*

Apply the practices from [release supply chain security](../release-supply-chain.md):

- **Select deliberately.** Approve which assistants, MCP servers and extensions a team may use. Review what files or environments each can reach and who publishes it. Do not treat a marketplace listing or an impressive demo as a security review.
- **Pin and verify where you run it.** Prefer exact versions or commit SHAs, checksum or signature verification and a recorded dependency lock. For the optional ALM4Dataverse setup assistant (**PREVIEW** and experimental), helper packages and runtime downloads are pinned and checksum-verified before use; that reduces one risk but does not make every future assistant trustworthy.
- **Keep credentials scoped and out of context.** An API key for a model endpoint, a GitHub sign-in token or a Power Platform credential should never be embedded in prompts, source files or screenshots. Prefer workload identity federation or short-lived tokens and isolated secret stores.
- **Watch and update.** Record which tools and versions the team enabled, watch for advisories and removal, and re-review when an integration gains new permissions. A tool that was safe for reading files is not automatically safe when it can call an environment.

## Network controls do not isolate environments

It is natural to ask whether a firewall can limit an agent or a pipeline to the development environment. In Power Platform it usually cannot do that job, because access goes through a central service endpoint shared by environments. A network rule that allows the central host allows the path to every environment; the request body, not the IP route, chooses which environment is the target.

![Network path from a client through the central Power Platform API to shared environment URLs, contrasted with the identity boundary where one token works wherever its principal has roles, and separate principals per environment reduce blast radius](../assets/diagrams/central-api-network-boundary.svg)

*Figure 4. A firewall sees the central API endpoint, not the individual Dataverse environment. Access boundaries come from identity, application-user roles and platform policy, not from network routing.*

Credential scope follows the same reality. A token issued to an Entra application or agent is valid for every environment where that principal has been granted an application user and role. One shared deployment identity with access to development, test and production means one leaked token or over-broad agent can reach all three. The controls that matter are:

- **One identity per environment where practical**, with only the roles and permissions that environment's job needs. Keep production identities out of developer machines and assistant tools. [Deployment identities and authentication](../deployment-identities.md) covers federation, application users and per-environment isolation.
- **Treat agents and MCP endpoints as their own principals.** Give a tool a limited identity or allowlist rather than reusing an administrator's session. For local tools, bind MCP endpoints to loopback with a per-session token; do not expose them on the network.
- **Use tenant controls as additional layers.** Conditional Access, environment security groups, DLP policies, managed environments and connector controls can restrict who and what can reach an environment. They reduce risk but still require roles and identity design; see [governance and operations](../governance-and-operations.md).
- **Do not rely on egress filtering for environment separation.** A corporate firewall can restrict outbound access to the service, but it cannot tell whether a request is aimed at a development or production environment. That decision happens in identity and platform authorisation.

## Accept residual risk honestly

Some residual risk will remain. A team that requires certainty before every change will either stop delivering or quietly create bypasses. Decide what risk the team accepts, write down who owns it, review it when the tooling or environment changes and measure how often exceptions or warnings are bypassed.

The practical test is not "did someone click approve?" It is "what would happen if this approval was wrong?" If the answer is that a wrong click could reach production without another barrier, fix the design rather than asking people to concentrate harder. [AI-assisted delivery: agents, tools and trust boundaries](../ai-agents-in-delivery.md) covers the technical controls, and [release supply chain security](../release-supply-chain.md) covers dependencies, permissions and evidence.

## Questions for your team

- Which prompts or confirmations do people see today, and which of them could a non-specialist actually judge?
- If someone approved a harmful action by mistake, what would stop it before production?
- Which AI assistants, MCP servers and helpers are allowed, who reviews them, and how are they pinned and updated?
- Does each environment have an identity that cannot reach the others if misused?
- What residual risk have we accepted, who owns it, and when will we review it?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse applies several of these controls in its generated path. Guided setup's authentication step prefers workload identity federation, warns when identities are reused across environments and records identities separately from process owners in `alm-config.psd1`; generated workflow and pipeline files declare narrow job permissions per stage. BUILD validates configuration and content, and **PREVIEW** repository diagnostics and scoped warning suppressions report issues with stable identifiers. The **PREVIEW** setup assistant pins and checksum-verifies downloaded helpers and never holds deployment credentials, approves its own plan or receives manual secrets. Separate principals per environment and DLP, Conditional Access, managed environments and environment groups stay platform controls. For more information see [authentication options](https://alm4dataverse.github.io/stable/setup/authentication-options/) and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Implementing this in your own Azure DevOps or GitHub pipelines

In custom pipelines, treat confirmations as decisions for meaningful risk, not as the main control. Create separate service connections or app identities per environment and grant each only the application-user roles it needs. Keep credentials out of prompts and logs; give AI assistants or MCP tools their own scoped identity or no environment access at all. Prefer federation, pin checksum-verified tool downloads where supported, and record which tools and versions a workflow may use.

```yaml
# GitHub Actions - each deployment job uses its own environment and credentials
permissions:
  contents: read
jobs:
  deploy-test:
    runs-on: windows-latest
    environment: TEST
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
        with:
          environment-url: ${{ vars.TEST_DATAVERSE_URL }}
          app-id: ${{ vars.TEST_CLIENT_ID }}
          tenant-id: ${{ vars.TENANT_ID }}
          client-secret: ${{ secrets.TEST_CLIENT_SECRET }}
          solution-file: ./release/ContosoCore.zip
```

```yaml
# Azure DevOps - separate service connection per target with environment approval
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-TEST'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
```

Make production approval and branch protection separate from the identity that can edit workflows and secrets; use Azure DevOps environment checks or GitHub environment protection rules. Restrict who can allow MCP or extension tools and review their permissions. Remember the central API endpoint means a firewall cannot route development traffic away from production: scope each principal and application user per environment, use tenant DLP and Conditional Access, monitor logs, and keep a tested recovery plan. Where a tool or confirmation cannot be assessed, remove the permission or reduce the scope rather than relying on the click.

## References and implementation resources

- [Automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - current assistant status, setup controls and what the framework does not enforce.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) - scoped, short-lived deployment and tool identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) and [Data loss prevention](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) - tenant policy, environment groups, connectors and data controls.
- [Managed environments overview](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview) - environment-level governance capabilities and licensing context.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - permissions, secrets and runner security.
- [Use Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - package analysis as one repeatable verification layer.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [Identity, access and trust boundaries for AI tooling](identity-and-trust.md)
- [Teams without a pro-code background](skills-and-support.md)
- [Review and quality at agent speed](review-and-quality.md)
- [AI-assisted delivery: agents, tools and trust boundaries](../ai-agents-in-delivery.md)
- [Deployment identities and authentication](../deployment-identities.md)
- [Release supply chain security](../release-supply-chain.md)
- [Governance and operations](../governance-and-operations.md)
- [Approvals and promotion](../approvals-and-promotion.md)
