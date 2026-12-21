---
description: "Why moving from low-code to pro-code with AI agents changes review, skills and delivery, and what still remains true about trustworthy releases."
---

# Why pro-code with AI agents is different

Moving from low-code to pro-code is not simply swapping a visual designer for a code editor. It changes where the truth lives, who can contribute, how quickly change arrives and how many people need to understand the delivery path. AI coding agents amplify every one of those changes.

That does not mean low-code is going away. Most organisations will run visual apps, solutions, code components, code-first apps and agents side by side. The practical question is whether the team can keep that mixed estate understandable, reviewable and releasable.

## The short version

- Low-code and pro-code are a spectrum that coexist, not a winner-takes-all choice.
- AI agents speed up writing and changing code, and make it easier for people with limited software engineering experience to contribute to it.
- When authoring gets faster, the scarce capacity moves to review, integration, identity, testing and releasing.
- A generated change is still a proposal until it has been reviewed, built, validated and approved like any other change.

## Low-code and pro-code coexist

Low-code tools lower the barrier to building business apps. Makers work in visual designers, and changes are captured as solutions or platform metadata. Pro-code tools replace some of that clicking with files: source code for plug-ins, controls, web resources and code-first apps; YAML or XML for solution and agent definitions; scripts and configuration for delivery.

The boundary is fuzzy. A canvas app can be edited visually and stored as YAML. A Copilot Studio agent can be authored in the portal or in local definition files. A Power Apps Code App has a front-end project and Power Platform metadata. A team can therefore be low-code and pro-code in the same release, and the same person can move between both modes in a week.

![A spectrum from visual makers on the left to code-first and infrastructure-as-code on the right, with canvas apps, flows, solutions, code apps, plug-ins, agent definitions and infrastructure placed along it](../assets/diagrams/low-code-pro-code-spectrum.svg)

*Figure 1. Low-code and pro-code are a spectrum, not two separate worlds. Most organisations contain several points on it at once.*

## What AI coding agents change

An AI coding agent can draft code, tests, configurations, scripts and documentation, explain existing files and propose multi-file changes. That reduces the effort of starting and speeds up routine edits. It also widens who can take part: makers and business teams who would previously have stopped at a visual designer can now ask an agent for a change and get something that looks plausible.

Two things follow. First, the volume and speed of proposed change rises. Second, contributors may have less experience of the engineering habits that make code safe to release, because the agent hides the syntax and scaffolding that used to force them to learn.

![Before-and-after flow showing authoring accelerated by agents while review, validation, identity and release become the constrained queue](../assets/diagrams/bottleneck-shift.svg)

*Figure 2. Agents accelerate authoring. The bottleneck moves to reviewing, validating and releasing the change safely.*

The bottleneck moves, but the work does not vanish. Someone still has to decide whether the change is wanted, whether it fits the design, whether it respects connections and environment boundaries, whether it can be tested and whether it can be recovered if it fails. If the team only speeds up the first step, the queue grows somewhere else and the pressure to rubber-stamp it increases.

## What does not change

The habits of trustworthy delivery apply to a generated change exactly as they apply to a hand-written one:

- **One reviewed source of truth.** Changes are reviewed in version control before they become a release, not edited directly in a shared environment. See [repository structure](../repository-structure.md) and [branches and reviews](../branches-and-reviews.md).
- **One build promoted through environments.** The same immutable artefact moves from validation to production, with target values applied at deployment. See [build process](../build-process.md) and [approval and promotion](../approvals-and-promotion.md).
- **Fast checks before slow environments.** Unit tests with test doubles, static analysis and pull-request validation give quick answers without consuming a shared environment. See [unit testing, test doubles and static analysis](../unit-testing-and-static-analysis.md).
- **Clear identities and least privilege.** Both people and automation get only the access their job needs. See [deployment identities](../deployment-identities.md) and [release supply chain security](../release-supply-chain.md).
- **Recovery and evidence.** A release can be traced, verified and, where possible, reversed or fixed forward with a plan. See [recovery](../recovery.md).

An AI agent does not change these requirements. It makes them more important because the pace and variety of proposed change both increase.

## The skills gap is part of the delivery risk

It is tempting to treat the move to pro-code as a training problem that can wait until after the tools are in place. In practice, many teams arrive with limited experience of source control, code review, automated tests, package builds, environment-specific configuration and deployment identity. Coding agents enable them to enter this world, which is valuable, but it also means a team may be producing code before it has built up the judgement to know what could go wrong.

That is a delivery risk, not a failing of the team. It shows up as experienced reviewers becoming a queue, as generated changes that work locally but not in a build, as test coverage that exists without anyone understanding what it asserts, or as agents given broad credentials because narrower access feels complicated. The response is not to gatekeep pro-code behind a formal qualification. It is to provide a safe on-ramp: clear ownership, templates and guided setup, fast feedback, pairing, strong defaults and time to learn.

[Teams without a pro-code background](skills-and-support.md) covers that challenge in detail, including how to match the level of support to the experience of the contributor and the impact of the change.

## Questions for your team

- Which of our currently visual apps or flows are being changed in code or by agents, and who knows that?
- If an agent can produce a working change in ten minutes, where does the change wait, and who reviews it?
- Which people on the team are new to pro-code, and what support do they have besides a tool licence?
- Which release controls would be easy to bypass under pressure, and how would we notice?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse keeps the shift from multiplying personal pipeline code: guided setup writes `alm-config.psd1`, a standard repository layout and small generated workflow and pipeline files pinned to one shared implementation by `repository` and `ref`. EXPORT captures reviewed source, BUILD packs one numbered artefact and DEPLOY promotes it with target settings, so agent-assisted authoring does not create a second release route. Branch protections, reviewers, identities and validation stay configured where they run. The optional setup assistant is **PREVIEW** and experimental; check current status before enabling it. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Put the same controls around agent-produced changes rather than adopting each agent's preferred workflow. Keep reviewed source in one repository, protect the branch that publishes, and run build and checks on pull requests before any deployment. Let agents prepare branches and pull requests; do not give them deployment credentials. Pin tools, actions and tasks and keep production settings in protected variables.

```yaml
# GitHub Actions - validate an agent-prepared pull request, never publish from it
on: [pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - run: pac solution check --path ./out/ContosoCore.zip --outputDirectory ./reports
```

```yaml
# Azure DevOps - a branch policy build for review, not deployment
trigger: none
pr:
  branches:
    include: [main]
pool:
  vmImage: windows-latest
steps:
  - script: pac solution pack --folder ./solutions/ContosoCore --zipfile $(Build.ArtifactStagingDirectory)/ContosoCore.zip --packagetype Managed
    displayName: Pack for pull-request validation
```

Publishing artefacts and environment deployment should run only from protected branches with approval gates. On Azure DevOps use branch policies and deployment approvals with environments; on GitHub use rulesets and deployment environment protection rules. Where an agent can call tools, give it a scoped identity and review its plan rather than sharing a release service connection.

## References and implementation resources

- [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm), [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) and [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) - Microsoft's lifecycle and solution model.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - scripted authoring, solution and deployment operations.
- [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) and [Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) - platform automation used by code-first delivery.
- [Power Platform Well-Architected: Operational excellence](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/) - design guidance connecting delivery with operational reliability.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what automation supplies and what stays with the team.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [Who is the source of truth?](source-of-truth.md)
- [Teams without a pro-code background](skills-and-support.md)
- [Review and quality at agent speed](review-and-quality.md)
- [Principles, ownership and assessment](../principles.md)
- [Approaches compared](../approach-comparison.md)
- [AI-assisted delivery: agents, tools and trust boundaries](../ai-agents-in-delivery.md)
- [Glossary](../glossary.md)
