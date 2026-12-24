---
description: "Let AI coding agents help with Power Platform delivery without handing them production: scoped access, meaningful prompts, tool review and code review."
---

# AI agents in delivery

An AI coding assistant or agent can read repository files, explain them, propose a multi-step plan and call tools to prepare a change. That is useful for experienced developers and for teams moving into pro-code for the first time. It also adds a new actor to the delivery path, so the same questions that apply to a pipeline, a hook or a deployment identity apply to it.

Suppose you let a coding agent prepare a change to one of your apps. Can it also write to the protected branch, trigger a deployment or approve that deployment? Check the accounts and tools it can use, including the operator's existing sign-ins.

**What would happen if you clicked approve by mistake?** If one wrong click could change production, fix the permissions before asking people to concentrate harder.

## Treat the agent as a scoped actor

- **Separate authoring help from deployment authority.** An assistant helping with setup or source edits should not hold the deployment identity's rights. The generated workflow or pipeline file has its own environment-scoped identity and protection. See [Identities and access](deployment-identities.md).
- **Read repository context deliberately.** Context should come from the files or screen state the task needs and be refreshed when the user moves. Do not hand the assistant broad secrets, credentials or unrelated source.
- **Bound tool surfaces.** Tools should be registered, validated and narrow. For a local MCP integration, bind to loopback and use a per-session bearer token rather than exposing an unauthenticated port on the network. For an MCP server over Dataverse, restrict allowed environment URLs and run the host with a constrained language mode or other scoped controls.
- **Constrain local tools.** Check which programs an agent can run, which files they can read and whose credentials they inherit. A prompt asking the agent to stay in development isn't an access control.
- **No self-approval.** If an assistant can propose a plan, it should not also hold an approval or execute bypass. Explicit confirmations for high-risk steps and repository edits should stay with the operator. Approval to edit source is still not deployment approval; that gate remains in the release path.

### Which account will it use?

A maker asks an assistant to change a form. The assistant edits local files using the maker's file access. A reviewer approves the change in Git. A separate build job reads the reviewed commit. Only the protected deployment job can use the production identity. Ask who could change that last job. If the assistant can grant itself access by editing a file, the earlier prompts offer little protection.

A local agent may be able to run a command using your existing sign-in. Try the task in a separate workspace with limited credentials. Ask the operator to show the account and target before any write, then check the resulting activity log.

Try a read-only test with synthetic data. Ask the development assistant to inspect the production schema. Its tool policy should reject the target before sending a request. Record the tool, intended target, decision and time in the tool audit log. Check separately that the development principal has no production role. If the tool records no denial, don't claim its logs prove enforcement.

## Plan, review, then apply

1. **Limit the context.** Supply the task, relevant repository files and intended target. Exclude credentials and customer records.
2. **Inspect the proposal.** Check the actual actions and file changes, not just the agent's explanation. Compare the selected target with the change request.
3. **Decide what to authorise.** Record the plan identifier and who reviewed it. A tool reporting that a plan is ready hasn't decided whether it's appropriate.
4. **Apply the reviewed plan.** If the branch or target has changed, stop. Review a replacement plan separately. Don't let an unattended retry authorise new work.
5. **Record what happened.** Plans, approvals, confirmations, actions and outcomes belong with the delivery evidence. Secrets, tokens and personal data are redacted from logs and prompts.

![An external coding agent proposes a change, an operator reviews the plan ID and a separate deployment path protects the target](assets/diagrams/agent-assisted-delivery-controls.svg)

*Figure 1. The reviewer authorises a specific plan. A change to the target calls for a new decision.*

Approving a plan isn't approving a deployment. The change still needs reviewed source, a build and a [production approval](approvals-and-promotion.md) from somebody who isn't the agent.

## Prompts aren't proof of review

The idea behind plan-and-approve is sound: the agent proposes and a person decides. It breaks down as a primary defence when the volume of prompts rises and the person's ability to judge each one falls. A maker new to pro-code is shown a detailed plan involving a pipeline setting or a deployment script; it looks like technical boilerplate; they approve it because they do not want to block the team. Nothing malicious happened, yet an unknown change passed the gate.

This is the **confirmation fatigue** problem. If every routine action asks for permission, people learn that the fastest path is to click yes. If the actions are complex and the person has limited experience, they may not know what they are agreeing to. "Some level of accepting risk" is unavoidable; pretending that every prompt is an informed security decision is worse than admitting it. The alternative is to make the prompt mean something: keep prompts for high-impact choices, show the specific effect and the safer option, and put limits and automatic checks around the rest. [Moving a team to pro-code](moving-to-pro-code.md) covers how to avoid putting inexperienced contributors in positions where they feel forced to approve without understanding.

![Comparison of prompt-only safety under delivery pressure, where repeated approvals lead people to click through, with controls that do not depend on perfect vigilance such as limiting scope, automatic verification, deliberate high-risk steps and detection](assets/diagrams/confirmation-fatigue.svg)

*Figure 2. Repeated prompts do not turn a person into a reviewer. Controls should limit what a wrong click can do, verify automatically and reserve human decisions for questions people can actually judge.*

### Controls that don't depend on perfect attention

- **Limit the blast radius.** Give assistants and agents narrow tools, scoped context and no standing access to production secrets or deployment identities. Prefer read-only context; allowlist the tools and endpoints they can call. A wrong suggestion then cannot become an unreviewed production change on its own.
- **Verify mechanically.** Static analysis, unit tests with test doubles, pull-request build validation, configuration warnings and deployment validation do not get tired or impressed by confident prose. They are not infallible, but they are repeatable and cheaper than asking someone who cannot read code to inspect a diff.
- **Make high-risk steps deliberately different.** Production deployment, changes to hooks or pipeline files, identity changes and data migration should require an owner or peer who can assess them, not a routine yes on the same dialog as a harmless formatting edit. Stage risky changes through non-production targets and feature flags where the risk fits.
- **Detect and recover.** Assume some bad change gets through. Keep logs, monitoring, environment comparison and a tested recovery plan so the team can find and fix it quickly. Evidence should record what the assistant proposed and what the person approved, without keeping secrets or personal data.

## Agents and tools are dependencies

- **Select deliberately.** Approve which assistants, MCP servers and extensions a team may use. Review what files or environments each can reach and who publishes it. Do not treat a marketplace listing or an impressive demo as a security review.
- **Pin and verify what you run.** Use reviewed versions, check published signatures or checksums where available and inspect changes to the agent's tools before updating them.
- **Keep credentials scoped and out of context.** An API key for a model endpoint, a GitHub sign-in token or a Power Platform credential should never be embedded in prompts, source files or screenshots. Prefer workload identity federation or short-lived tokens and isolated secret stores.
- **Watch and update.** Record which tools and versions the team enabled, watch for advisories and removal, and re-review when an integration gains new permissions. A tool that was safe for reading files is not automatically safe when it can call an environment.

A firewall won't keep an agent in development, because every environment shares the same Power Platform API host. [Separate identities](deployment-identities.md#one-identity-per-environment) will.

## Review what the agent changed

When an AI agent can produce a pull request in minutes, the limiting factor is rarely the amount of code a team can write. It is the time and attention needed to decide whether the change is correct, safe and worth releasing.

- **What is this trying to change, and why?** The pull request should explain intent, not just list edits.
- **Does the diff match the explanation?** An agent's description can sound convincing while missing a file, a dependency or a side effect.
- **What is the blast radius?** Changes to deployment hooks, pipeline files, shared templates, configuration mappings or identity settings deserve a code owner's attention even when small.
- **What proves it?** Tests, screenshots, validation output or a reasoned explanation of why a check does not apply.
- **What happens if it fails?** Recovery or fix-forward should be clear for higher-risk changes.

The change says “email the customer when an order ships”. Every check passes. The reviewer spots that the flow runs on any edit to a shipped order. Correcting a typo tomorrow could send the message again. Reject the change and ask for a test that ships an order, edits its notes and counts the emails. One is the only passing result.

### Exceptions need an expiry date

Some checks find things the team cannot fix immediately: an unmapped component, an unsupported option or an advisory dependency. Suppressing such a warning can be legitimate, but a suppression without scope, reason and review becomes a permanent "ignore" button that hides real problems.

Good warning handling has four properties: a **stable identifier** and documentation link so people can look it up; a **narrow scope** so suppressing one solution does not silence the rest; a **mandatory justification** recorded with the exception; and **periodic review** so it is removed when the reason goes away.

## When to stop

Suppose the assistant asks to “synchronise changes” and shows a production target. Stop. Keep the proposed changes, cancel the operation and have the platform team check the target selection and permissions. If the action has already started, check the run history before anyone tries again. Record what the tool could actually do and who will close the gap.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Give an agent a reviewed route to change configuration](https://alm4dataverse.github.io/stable/cli/agents/). The agent proposes a plan and a person applies it by ID. An agent with shell access can still use any credential within reach, so limit those outside the prompt.

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - platform controls for review, permissions and approvals.
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) - short-lived, scoped deployment identities.
- [Configure identity and access management](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/conditional-access) - tenant policy and Conditional Access context.

## Related reading

- [Moving a team to pro-code](moving-to-pro-code.md): support the people as well as the tools.
- [Dependencies and the supply chain](release-supply-chain.md): protect what runs with deployment rights.
- [Tests and analysis for code](unit-testing-and-static-analysis.md): checks that don't get tired.
