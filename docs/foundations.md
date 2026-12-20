---
description: "Why Power Platform ALM foundations come before tooling: principles, topology, solutions, source control, reviews, provider choice, approaches and scaling."
---

# Power Platform ALM foundations

If you're working out how application lifecycle management (ALM) for Power Platform and Dynamics 365 should hang together, start here. Foundations are the decisions you make before you configure any pipeline. They cover who owns which control, where work happens, how solutions and branches fit together, what belongs in Git, how reviews protect changes, which provider and approach fit your constraints, and how you keep delivery manageable as the number of applications grows.

It's tempting to start by picking a tool and wiring up an export and import. That usually produces a pipeline that works until the first awkward question: who can change production, which environment does this branch deploy to, where does this target URL live, and why does a rebuild here not match the build that was tested? Getting the foundations clear makes the delivery chapters much easier to apply, and it lets you compare tools fairly instead of arguing about preferences.

## Start with principles and ownership

Good delivery doesn't come from a tool. It comes from a handful of controls applied consistently, with someone accountable for each one.

- [Principles and assessment](principles.md) introduces the control points behind trustworthy delivery, shows how ALM4Dataverse implements them and how custom Azure DevOps pipelines and custom GitHub Actions workflows compare on capability and extension. Start here if you're new to ALM or want to find the weakest control in something that already runs.
- [Assessing an existing process](assessing-an-existing-process.md) shows how to trace one recent change end to end, place the process on a maturity scale, and sequence the first fixes at the weakest control.

## Decide environments, solutions and branching

Before you can automate anything, you need to know where work happens, how customisations are split into solutions and how branches turn into releases.

- [Environment roles and topology](environment-topology.md) covers development, validation, test and production roles, tenant and region boundaries, managed environments, licensing and recovery. It explains why environment isolation is the foundation of ALM and how ALM4Dataverse assumes separate development, validation and ordered deployment environments.
- [Solutions and branching](solutions-and-branching.md) covers designing solutions for deployment: managed and unmanaged solutions, publisher ownership, dependencies, and install, update and upgrade decisions. Give each active branch or stream its own development environment so unfinished edits can't mix in one unmanaged layer.
- [Branching and promotion models](branching-and-promotion-models.md) covers choosing a model by the parallelism you need, reserving environments per stream, merging in Git rather than Dataverse, and hotfix and feature isolation.

## Put source in order and protect it with reviews

Source control records what you intended to build. It doesn't, on its own, turn that into a controlled release. These pages cover the repository side of that contract.

- [Repository structure](repository-structure.md) explains what belongs in Git, unpacked solutions versus packed artefacts, target values and secrets that must stay out, and repository layouts that work with ALM4Dataverse and provider automation.
- [Branches and reviews](branches-and-reviews.md) covers branching, pull-request review, CODEOWNERS and branch policies, secrets hygiene, and a repository decision checklist.
- [Choosing Azure DevOps or GitHub](choosing-azure-devops-or-github.md) compares each provider's free and paid runner, approval and storage limits and how they affect ALM4Dataverse setup. Provider choice is a separate decision from approach choice, so settle it alongside your repository and review design.

## Choose an approach and plan for scale

Fit depends on your team, constraints, provider investment and appetite for operating pipelines. ALM4Dataverse is the primary enterprise route this guide uses and recommends, because it supplies a shared, maintained implementation of the delivery discipline on Azure DevOps or GitHub Actions. Custom Azure DevOps pipelines and custom GitHub Actions workflows provide strong provider primitives but require you to build and own the ALM layer to match.

- [Approaches compared](approach-comparison.md) explains why Power Platform Pipelines and manual export and import do not fit enterprise requirements, where simple managed single-solution or prototype cases may still use them, and what the custom provider routes give natively versus what you would have to extend to match ALM4Dataverse.
- [Choosing an approach](choosing-an-approach.md) covers platform boundaries, hybrid and coexistence patterns, a decision path, and exit or migration options for teams moving from an existing route.
- [Scaling across repositories](scaling-across-repositories.md) explains why copied or bespoke pipelines in many repositories become many large codebases to maintain, with drifting controls, repeated tooling upgrades and duplicated expertise, and how ALM4Dataverse keeps each application repository thin and pinned to one shared implementation.

## What to settle before moving on

You don't need every answer before reading the delivery chapters, but a few decisions make them much easier to apply. Decide which environments exist and who can change production. Agree where source lives, how solutions are split and whether a build can be promoted to more than one target. Choose whether you're adopting ALM4Dataverse or keeping or building a custom provider route, and name who owns the pipeline and its upgrade path. Write down what happens after a failed deployment and how you'll recover. If a current process feels painful, use the [principles assessment](assessing-an-existing-process.md#assessing-an-existing-process) and the [anti-patterns](anti-patterns.md) to find the weakest control before redesigning everything.

Once those decisions are recorded, the [delivery lifecycle](delivery-pipeline.md) turns them into a repeatable path from setup through build, deployment, testing, approval and recovery.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's definition and scope of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control and automation in one place.
- [ALM environment strategy considerations](https://learn.microsoft.com/en-us/power-platform/alm/environment-strategy-alm) - development, test and production separation at tenant scale.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged lifecycles.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - unpacked solution source in Git.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - `pac` command groups for scripted export, build and deployment.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider building blocks for the implementation guidance.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team owns.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - the Microsoft and community tools that complete the foundations.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Components and platforms](components-and-platforms.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Operations, security and governance](operations.md)
- [Reference](reference.md)
- [Anti-patterns](anti-patterns.md)
- [Glossary](glossary.md)
