---
description: "How mixed low-code and pro-code teams keep one release discipline, share ownership and support contributors as AI agents widen who builds code."
---

# Release discipline and the team operating model

Agents and new coding tools make it easier to produce a change. They do not change what has to be true before that change reaches production: it needs a reviewed source, a reproducible build, target-specific settings, checked identities, appropriate approval, verification and a recovery plan.

What does change is the team around that path. More people can contribute code, more components arrive from different authoring tools, and experienced engineers can become a bottleneck if ownership and support are not designed deliberately.

## The short version

- Keep one release contract for mixed low-code and pro-code work: reviewed source, build once, promote the same artefact, verify and recover.
- Code-first apps, plug-ins, web resources, agent definitions and infrastructure still travel alongside solutions and hooks; do not let them invent a parallel release route.
- Make ownership explicit: platform owners maintain shared implementation and guardrails; application teams own their source, values, tests and hooks; security and governance set policy.
- Spread the shared implementation and support model rather than asking every application team to become a pipeline specialist.

## One release contract for mixed surfaces

Pro-code components do not arrive as a neat solution file only. A release may combine solutions, custom connectors, compiled plug-ins, controls, web resources, Power Apps Code Apps, Copilot Studio agent definitions, Copilot Managed Runtime apps, data, assets, deployment hooks, Fabric or Power BI workspaces and Azure or SharePoint infrastructure.

The release contract stays the same regardless of how the source was authored: a reviewed commit builds into one immutable numbered artefact with pinned inputs; approval and validation happen before deployment; the same artefact is promoted to each environment with that environment's settings and identity. Where an established packaging route such as Package Deployer is still needed for a supported case, treat it as an explicit, owned exception rather than a second silent route.

![Mixed pro-code and low-code surfaces entering a shared path from reviewed source through pinned build, numbered artefact, approval and deployment to verification and recovery](../assets/diagrams/mixed-pro-code-release.svg)

*Figure 1. Different authoring surfaces still share one release path. The build is done once and the same artefact is promoted with target-specific settings.*

The details of each surface belong in the component playbooks under [components and platforms](../components-and-platforms.md). Shared release mechanics live in [delivery pipeline](../delivery-pipeline.md), [build process](../build-process.md), [artefact management](../artifact-management.md), [dependencies and pinning](../dependencies-and-pinning.md) and [recovery](../recovery.md).

## Who owns what

Ownership is the operating model. A shared implementation only reduces burden when the split is real: one team cannot silently change a shared pipeline that others depend on, and application teams cannot assume the platform team will fix their environment-specific values or hooks.

![Ownership lanes across platform team, application team, security and governance, and makers or new contributors, each with clear responsibilities for shared guardrails, application source and policy](../assets/diagrams/team-ownership-lanes.svg)

*Figure 2. One accountable owner per control. Platform, application, security and contributor responsibilities overlap in the workflow but stay distinct in decision rights.*

| Role | Owns | Needs from the others |
| --- | --- | --- |
| Platform and shared implementation owners | Shared templates, actions, scripts, upgrade path, security patches, guided setup and default guardrails | Clear requirements, feedback on friction and an agreed upgrade cadence |
| Application team | Solutions, code projects, configuration, values, tests, data definitions, assets, hooks and their release choices | Fast checks, a supported setup path and time to review and learn |
| Security and governance | Tenant policy, identity standards, environment rules, data protection, exceptions and audit | Visibility of pipelines, identities and evidence, and early warning of new patterns |
| Makers and new contributors | Small, well-scoped changes, asking for help and taking part in review | Safe on-ramps, plain-language feedback, pairing and clear ownership |

The split matters more as agent-assisted development spreads, because a contributor may be creating code that someone else must maintain and operate. [Principles, ownership and assessment](../principles.md) and [scaling across repositories and projects](../scaling-across-repositories.md) set out the shared-implementation model in detail.

## A staged path, not a big-bang change

Moving to mixed pro-code delivery works better as a series of learning steps than a platform-wide switch. Start with one application whose source, release route and owner are clear. Add the fast checks and support rails before increasing volume. Pilot with a team that needs the capability, then use what you learn to improve defaults for the next team.

![Four-stage adoption roadmap from agreeing source and baseline, adding fast checks and support, piloting with one team, to scaling through shared implementation and measures](../assets/diagrams/adoption-roadmap.svg)

*Figure 3. A practical sequence: establish one trustworthy path with a willing team, then scale through shared implementation and guardrails rather than bespoke pipelines.*

This sequence does not require a fixed calendar. The point is that each stage produces evidence: a source that can be rebuilt, checks that fail for the right reasons, a team that can recover, and support that does not depend on one person. [Assessing an existing process](../assessing-an-existing-process.md) and [choosing an approach](../choosing-an-approach.md) help with the baseline.

## Signals that the shift is working

Avoid measuring individuals by how much code an agent produces over a week; volume is not value and can reward rework. Watch the flow of changes through the team instead, and use the trends as conversation starters.

![Six team measures: change lead time, review turnaround, first-pass check success, escaped defects and recovery time, active suppressions with age and justification, and onboarding time and contributor confidence](../assets/diagrams/team-measures.svg)

*Figure 4. Six signals to watch over time. They indicate where the team may need help; they are not a performance league table.*

- **Change lead time** from accepted change to production, and where work queues.
- **Review turnaround** and the age of waiting pull requests.
- **First-pass check success** and how much rework happens after review.
- **Escaped defects and recovery time**, including near misses and failed deployments.
- **Active suppressions and warnings**, their age, scope and justification.
- **Onboarding time and contributor confidence**, especially for people new to pro-code.

## Questions for your team

- Which parts of our release path differ between low-code and pro-code surfaces, and why?
- Who owns each control today, and could someone change production through an unowned route?
- Which team would be a good first pilot, and what support will its less-experienced contributors need?
- Which signals would tell us that review, release or support is becoming a bottleneck?
- What are we deliberately not doing yet, and what would need to be true to start?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse supplies the shared implementation that makes this team model affordable. Guided setup writes `alm-config.psd1`, a standard repository layout and small generated workflow and pipeline files that pin the shared repository by `repository` and `ref`. BUILD packs solutions and mapped code projects once, records a dependency lock, build identity and evidence, and DEPLOY promotes that artefact with target settings and identity. Platform owners can upgrade one shared implementation; application teams own solutions, configuration, values, tests, data and hooks. An opt-in Package Deployer path is **PREVIEW** for cases that need it. For more information see [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) and [automated setup](https://alm4dataverse.github.io/stable/setup/automated-setup/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Custom pipelines can keep a mixed estate manageable by reducing duplicated pipeline code. Put shared build and deploy steps in reusable templates or composite actions, version them, and pin applications to reviewed versions. Keep each application repository to source, configuration, tests and hooks; supply environment values and identities from protected platform settings. Define ownership in CODEOWNERS and branch policies so privileged changes have a responsible reviewer. Protect production with environment approvals and a tested recovery plan.

```yaml
# GitHub Actions - thin workflow calling a reviewed shared workflow
name: Release
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  release:
    uses: Contoso/shared-alm/.github/workflows/power-platform-release.yml@<full-commit-sha>
    with:
      solution-name: ContosoCore
```

```yaml
# Azure DevOps - thin pipeline extending a reviewed shared template
trigger:
  branches:
    include: [main]
extends:
  template: release/power-platform-release.yml@templates
  parameters:
    solutionName: ContosoCore
```

Measure flow and support rather than individual output: track lead time, review queue, check failures, suppressions and onboarding support. On Azure DevOps, branch policies, environments and approvals carry the controls; on GitHub, rulesets and environment protection rules do. Establish a pilot, review what works and roll the shared template upgrades deliberately. Custom routes leave shared-template versioning, compatibility testing and upgrade communication to your own platform team.

## References and implementation resources

- [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) and [Establish effective application lifecycle management practices](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/alm) - Microsoft's lifecycle and adoption guidance.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - environment separation at tenant scale.
- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - source-control context, not a deployment route.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) and [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - framework configuration and the boundary with the team.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [Delivery pipeline](../delivery-pipeline.md)
- [Build process](../build-process.md)
- [Artefact management and release evidence](../artifact-management.md)
- [Dependencies and pinning](../dependencies-and-pinning.md)
- [Approvals and promotion](../approvals-and-promotion.md)
- [Scaling ALM across repositories and projects](../scaling-across-repositories.md)
- [Governance and operations](../governance-and-operations.md)
- [Teams without a pro-code background](skills-and-support.md)
