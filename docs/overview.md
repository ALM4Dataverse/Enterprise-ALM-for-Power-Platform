---
description: "A practical guide to enterprise ALM for Power Platform: decide how you'll work, build once, prove it, release it safely and recover when something goes wrong."
---

# Enterprise ALM for Power Platform

*Using ALM4Dataverse*

Application lifecycle management (ALM) is how you plan, build, release and operate an application through every change. Most of the guidance you'll find stops when the import succeeds. That's usually where the interesting problems begin.

Start with [the release that went wrong](release-story.md). It takes five minutes and the rest of the guide keeps coming back to it.

## Where to start

| If you need to | Read |
| --- | --- |
| Set up ALM for a new application | [Environments](environment-topology.md), [solutions](solutions.md), then [source control](source-control.md) |
| Find out what's wrong with the process you have | [Assess one real change](principles.md#assess-what-you-have), then the [anti-patterns](anti-patterns.md) |
| Choose between ALM4Dataverse, Power Platform Pipelines and your own pipelines | [Approaches compared](approach-comparison.md) |
| Move production from unmanaged to managed | [Moving an unmanaged estate to managed](solutions.md#moving-an-unmanaged-estate-to-managed) |
| Deal with a deployment that has just failed | [Recovery](recovery.md) |
| Let AI agents change your application | [AI agents in delivery](ai-agents-in-delivery.md) |

## How much of this do you need?

A two-person team can write an app that approves payments. A hundred people can maintain a read-only catalogue. Which release would you worry about more?

I'd start with separate development, test and production environments, a custom publisher, reviewed source and managed solutions downstream by default. Build once, retain that numbered package and promote it with target settings supplied separately. Name the person who approves it, test the business outcome and rehearse recovery.

![ALM lifecycle from planning through development, build, deployment and operation back to the next change](assets/diagrams/alm-lifecycle.svg)

*Figure 1. If a customer receives two notifications after a retry, the next change belongs in your release checks as well as in the app.*

I recommend **ALM4Dataverse** on Azure DevOps or GitHub Actions, and I wrote it, so read [the comparison](approach-comparison.md) with that in mind. The advice in each chapter stands without it. A short **Configuring in ALM4Dataverse** section at the end links to the product page that shows you how. If you'd rather build it yourself, [one chapter](your-own-pipelines.md) covers what that takes.

## Contents

### Decide

- [Principles and ownership](principles.md): the controls that matter, who owns each one and how to assess what you have
- [Environments](environment-topology.md): which ones you need and what's never allowed to happen in each
- [Solutions](solutions.md): boundaries, publishers, updates and upgrades, and converting an unmanaged estate
- [Solution layers](solution-layers.md): why users see something other than what you deployed
- [Branching and promotion](branching-and-promotion-models.md): branch models, merging and conflicts
- [Source control and reviews](source-control.md): what belongs in Git and who protects it
- [Azure DevOps or GitHub](choosing-azure-devops-or-github.md): the plan limits that change a design
- [Approaches compared](approach-comparison.md): where each route fits and how to leave it
- [Building your own pipelines](your-own-pipelines.md): what you'd have to write and how to prove it works
- [Many repositories](scaling-across-repositories.md): sharing one implementation instead of copying it

### Build and prove

- [Builds and release artefacts](build-process.md): one package, one identity, kept long enough to matter
- [Dependencies and the supply chain](release-supply-chain.md): pinning, tokens and who can change what runs
- [Testing](testing-validation.md): what each check proves, test data and where the gates go
- [Tests and analysis for code](unit-testing-and-static-analysis.md): fast checks without an environment
- [Configuration data, assets and hooks](data-assets-hooks.md): the parts a solution can't carry
- [Data migration](data-migration-and-reconciliation.md): rehearsal, cutover and reconciliation

### Release and recover

- [Settings, connections and secrets](settings-and-secrets.md): one build, different targets
- [Identities and access](deployment-identities.md): who deploys, who owns the flows and who gets which role
- [Approvals and promotion](approvals-and-promotion.md): gates that mean something, cadence and hotfixes
- [Feature flags](feature-flags.md): deploying now and releasing later
- [Recovery](recovery.md): what you can and can't undo
- [Governance and operations](governance-and-operations.md): owners, alerts and noticing silence

### Component notes

Short pages covering only what each component changes about a release.

- [Canvas apps](components/canvas-apps.md)
- [Cloud flows](components/cloud-flows.md)
- [Code components: plug-ins, controls, web resources and Code Apps](components/code-components.md)
- [Copilot Managed Runtime apps](components/copilot-managed-runtime.md)
- [Copilot Studio agents](components/copilot-studio.md)
- [Custom connectors](components/custom-connectors.md)
- [Dataflows](components/dataflows.md)
- [Desktop flows](components/desktop-flows.md)
- [Power Pages](components/power-pages.md)
- [Fabric, Azure and SharePoint](components/outside-dataverse.md)

### Working with AI agents

- [AI agents in delivery](ai-agents-in-delivery.md): access, prompts nobody reads and reviewing generated changes
- [Moving a team to pro-code](moving-to-pro-code.md): support, ownership and pace

### Look something up

- [Anti-patterns](anti-patterns.md)
- [Glossary](glossary.md)

## What this guide leaves out

It assumes you know what a Dataverse solution is. It covers Power Apps, Power Automate, Power Pages, Copilot Studio, Copilot Managed Runtime and Dynamics 365 customer engagement apps on Dataverse. Application design, licence negotiation, wider tenant administration and the Finance and Operations toolchain are out of scope.
