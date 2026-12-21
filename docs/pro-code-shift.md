---
description: "Plain-language guide for teams moving from low-code to pro-code with AI agents: source of truth, skills, review, trust and release discipline."
---

# The pro-code shift

Power Platform work has traditionally been dominated by low-code tools: makers build apps, flows and agents in visual designers, and other teams build code components around them. Both still matter. What is changing is how much of the delivery path now expects code and text files in Git, and how quickly AI coding agents can produce that code.

That shift brings real opportunities. It also brings questions that a team cannot answer by choosing a better model or a faster editor. Who decides what the source of truth is? How does a team without a software engineering background contribute safely? How do reviewers keep up when changes arrive faster? What can an AI assistant read, change or approve? How secure is a process when people cannot judge every prompt? What must stay the same in how software is released?

This section explains those challenges in plain language for teams and their leads. You do not need a pro-code background to read it. It stays at the level of decisions, risks and practical habits, then links to the technical chapters where the standard software engineering concepts and ALM4Dataverse ways of working are covered in detail.

![Route through the pro-code shift covering why it is different, source of truth, skills and support, review and quality, identity and trust, security with AI agents, release and the team model, plus the technical chapter](assets/diagrams/pro-code-shift-route.svg)

*Figure 1. The section follows the questions a team usually meets, from why the shift is different and who can build to security when prompts are unreliable, then how the team releases and supports the work.*

## Start with the question your team is asking

| If your team is asking... | Read... |
| --- | --- |
| Why does moving to pro-code with AI agents feel harder than a tool change? | [Why pro-code with AI agents is different](pro-code/why-pro-code-with-ai-agents.md) |
| When makers, developers and agents can all edit the same application, what is authoritative? | [Who is the source of truth?](pro-code/source-of-truth.md) |
| Our team has little software engineering experience. Can we really do this? | [Teams without a pro-code background](pro-code/skills-and-support.md) |
| How can we review and test changes when they arrive faster than we can read them? | [Review and quality at agent speed](pro-code/review-and-quality.md) |
| What can AI assistants access, and who approves what they propose? | [Identity, access and trust boundaries for AI tooling](pro-code/identity-and-trust.md) |
| How secure is this when people cannot assess every prompt? | [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md) |
| What has to change in how we release applications and organise the team? | [Release discipline and the team operating model](pro-code/release-and-team-model.md) |

## How to use this section

Read it in two ways. If you need the overall picture for a discussion with your team, read the pages in order and use the diagrams as conversation starters. If you are already working through a specific problem, start at the matching page and follow its links into the technical chapters.

Each page opens with **The short version** and uses plain language. It then ends with **Questions for your team** and short **Configuring in ALM4Dataverse** and **Implementing this in your own Azure DevOps or GitHub pipelines** sections that connect the challenge to ALM4Dataverse and to a custom pipeline route. In ALM4Dataverse, guided setup and `alm-config.psd1` turn the shared approach into generated workflow and pipeline files; the sections name the relevant **PREVIEW** or experimental capability where it matters.

The technical detail lives elsewhere in the guide: the editing, source control and review chapters under [Foundations](foundations.md); the build, test, identity, approval and recovery chapters under [Delivery lifecycle](delivery-pipeline.md); and the [AI-assisted delivery and agent trust boundaries](ai-agents-in-delivery.md) chapter. Those chapters use the same **Configuring in ALM4Dataverse** pattern when a concept has a platform implementation.

## What this section does not claim

This is not a claim that low-code is obsolete or that every team must become a software engineering team. Visual makers, code components, code-first apps and agents will coexist in the same organisation, often in the same release. Nor is it a promise that AI agents replace review, testing, identity controls or approval, or that a confirmation dialog makes an unsafe change secure.

Some capabilities discussed here are **PREVIEW** or experimental in ALM4Dataverse or the underlying platforms. Each page says so where it matters and links to the current product documentation for exact status, limits and configuration. Check that detail before making a commitment.

## References and implementation resources

- [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - Microsoft's lifecycle scope and building blocks.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - the scripted tooling behind many code-first workflows.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - the platform controls pro-code delivery relies on.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what ALM4Dataverse automates and what your team still owns.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Foundations](foundations.md)
- [Principles, ownership and assessment](principles.md)
- [Approaches compared](approach-comparison.md)
- [AI-assisted delivery: agents, tools and trust boundaries](ai-agents-in-delivery.md)
- [Anti-patterns](anti-patterns.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Glossary](glossary.md)
