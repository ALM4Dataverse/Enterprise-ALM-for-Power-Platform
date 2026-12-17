---
description: "Start with Power Platform ALM foundations: principles, environments, solutions, branching, source control, delivery approaches and anti-patterns."
---

# Power Platform ALM foundations

If you're working out how application lifecycle management (ALM) for Power Platform and
Dynamics 365 should hang together, this is the place to start. The pages here give you the
ideas, vocabulary and trade-offs that the rest of the book builds on. You don't need to read
them all in order, but the more of them you understand, the easier the delivery decisions
get later.

## Start with the orientation pages

- [Power Platform Enterprise ALM Bible](overview.md) - what the book covers, how it's
  organised and the map to every page.
- [Quick answers](quick-answers.md) - short answers to the questions readers usually ask
  first, including what ALM means and which approach to start with.
- [Glossary](glossary.md) - plain-English definitions for the terms used throughout the
  book, including the ones that mean different things to makers, admins and pipeline
  engineers.

## Principles and ownership

Good delivery doesn't come from a tool. It comes from a handful of controls applied
consistently, with someone accountable for each one.

- [Principles and assessment](principles.md) covers the control points behind trustworthy
  delivery, how the three enterprise routes meet them and how to assess an existing process.
- [Core principles and anti-patterns](core-principles.md) sets out the eleven principles,
  who should own each control and the common shortcuts that break them.
- [Anti-patterns overview](anti-patterns.md) gives each common anti-pattern its own page,
  explaining why it happens, what it costs and how to fix it.

## Environments, solutions and branching

Before you can automate anything, you need to know where work happens, how customisations
are split into solutions and how branches turn into releases.

- [Environments, solutions and branching](environments-and-solutions.md) is the hub for
  this topic, including the implementation tabs for the three enterprise routes.
- [Environment roles and topology](environment-topology.md) covers development, test and
  production roles, tenant and region boundaries, managed environments and recovery.
- [Branching strategies and environments](branching-strategies.md) covers one branch per
  environment, the four common branch models and how changes merge with or without source
  control.
- [Designing solutions and branching](solutions-and-branching.md) covers managed and
  unmanaged solutions, publisher ownership, dependencies, update and upgrade decisions and
  how branching and promotion models fit together.

## Source control and repositories

Source control records what you intended to build. It doesn't, on its own, turn that into
a controlled release.

- [Source control and repositories](source-control.md) is the hub, comparing the
  approaches and showing how to implement source control in each route.
- [Repository structure](repository-structure.md) explains what belongs in Git, unpacked
  solutions versus packed artefacts, and repository layouts.
- [Branches, reviews and repository hygiene](branches-and-reviews.md) covers branching,
  pull-request review, secrets hygiene, provider choice and a repository decision checklist.

## Approaches and choosing one

There's no universal best approach. The right one depends on your team, constraints,
provider investment and appetite for operating pipelines. The three routes this book
implements in depth are ALM4Dataverse, custom Azure DevOps pipelines and custom GitHub
Actions workflows; manual delivery, Dataverse Git integration and Power Platform Pipelines
are comparison context alongside them.

- [Approaches](approaches.md) is the hub, with the summary comparison and fit boundaries.
- [Approaches compared](approach-comparison.md) looks at ALM4Dataverse, custom Azure DevOps
  pipelines, custom GitHub Actions workflows, manual export and import, Dataverse Git
  integration, Power Platform Pipelines and other accelerators in detail.
- [Choosing an approach](choosing-an-approach.md) covers platform boundaries, hybrid
  patterns, a decision path and exit or migration options.

## What to settle before moving on

You don't need every answer before reading the delivery chapters, but a few decisions make
them much easier to apply. Decide which environments exist and who can change production.
Agree where source lives, how solutions are split and whether a build can be promoted to
more than one target. Write down what happens after a failed deployment and how you'll
recover. If a current process feels painful, use the [anti-patterns overview](anti-patterns.md)
to find the weakest control before redesigning everything.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Start with the [standard ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline); for this page: ALM4Dataverse is one implementation of the practices in this section, based on repository-driven delivery with Azure DevOps or GitHub Actions. It assumes separate development, test and production environments, source-controlled solutions, managed deployment downstream and one immutable build promoted through targets. It doesn't choose your topology, design your solution boundaries or run your recovery drills; those remain team decisions. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) page explains where the framework stops.

=== "Custom Azure DevOps pipeline"

    Start with the [standard custom Azure DevOps pipeline baseline](implementation-setup.md#custom-azure-devops-pipeline-baseline); for this page: keep the first loop small by publishing a build artefact and deploying it to test with rendered deployment settings, then add production only after that loop works. Keep a named owner for pipeline code, provider configuration, identities and retention.

=== "Custom GitHub Actions workflow"

    Start with the [standard custom GitHub Actions workflow baseline](implementation-setup.md#custom-github-actions-workflow-baseline); for this page: keep the first loop small with a build workflow that uploads an immutable artefact and a deployment workflow that downloads and imports it with environment-scoped values. Confirm your GitHub plan supports environment reviewers before relying on them, and keep a named owner for workflows, secrets, application users, retention and evidence.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's definition and scope of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control and automation in one place.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged lifecycles.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - unpacked solution source in Git.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - `pac` command groups for scripted export, build and deployment.
- [Microsoft Power Platform Build Tools for Azure DevOps](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - provider building blocks for the implementation tabs.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team owns.

## Related reading

- [Delivery pipeline](delivery-pipeline.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
- [Quick answers](quick-answers.md)
