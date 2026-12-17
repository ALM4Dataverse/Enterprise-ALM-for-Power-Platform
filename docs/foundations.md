---
description: "Start with Power Platform ALM foundations: principles, environments, solutions, branching, source control, delivery approaches and anti-patterns."
---

# Power Platform ALM foundations

If you're working out how Power Platform and Dynamics 365 delivery should hang together,
this is the place to start. The pages here give you the ideas, vocabulary and trade-offs
that the rest of the book builds on. You don't need to read them all in order, but
the more of them you understand, the easier the delivery decisions get later.

## Start with the orientation pages

- [Enterprise ALM Bible overview](overview.md) - what the guide covers, how it's organised and the
  map to every page.
- [Quick answers](quick-answers.md) - short answers to the questions readers usually ask
  first, including what ALM means and which approach to start with.
- [Glossary](glossary.md) - plain-English definitions for the terms used throughout the
  book, including the ones that mean different things to makers, admins and pipeline
  engineers.

## Principles and ownership

Good delivery doesn't come from a tool. It comes from a handful of controls applied
consistently, with someone accountable for each one.

- [Principles and assessment](principles.md) covers the control points behind trustworthy
  delivery, how the approaches meet them and how to assess an existing process.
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
- [Branches, reviews and governance](branches-and-reviews.md) covers branching, pull-request
  review, secrets hygiene, provider choice and a repository decision checklist.

## Approaches and choosing one

There's no universal best approach. The right one depends on your team, constraints,
provider investment and appetite for operating pipelines.

- [Approaches compared](approaches.md) is the hub, with the summary comparison, fit
  boundaries and ALM4Dataverse summary.
- [Comparing the approaches](approach-comparison.md) looks at manual export and import,
  Dataverse Git integration, Power Platform Pipelines, custom pipelines and other
  accelerators in detail.
- [Choosing and migrating](choosing-an-approach.md) covers platform boundaries, hybrid
  patterns, a decision path and exit or migration options.

## What to settle before moving on

You don't need every answer before reading the delivery chapters, but a few decisions make
them much easier to apply. Decide which environments exist and who can change production.
Agree where source lives, how solutions are split and whether a build can be promoted to
more than one target. Write down what happens after a failed deployment and how you'll
recover. If a current process feels painful, use the [anti-patterns section](anti-patterns.md)
to find the weakest control before redesigning everything.

## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    ALM4Dataverse is one implementation of the practices in this section, based on
    repository-driven delivery with Azure DevOps or GitHub Actions. It assumes separate
    development, test and production environments, source-controlled solutions, managed
    deployment downstream and one immutable build promoted through targets. It doesn't choose
    your topology, design your solution boundaries or run your recovery drills; those remain
    team decisions. The [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
    page explains where the framework stops.

=== "Custom Azure DevOps pipeline"

    Start an Azure DevOps implementation with a repository, a protected `main` branch, a Power Platform service connection for development and one for each downstream target, and a variable group per environment. Add a build pipeline that packs source and publishes an artefact, then a deployment pipeline that imports it into test with a rendered deployment settings file. Add approvals and production only after that loop works.

    If you adopt ALM4Dataverse, guided setup creates the configuration and caller pipelines for you; review the generated service connection and variable group choices, `alm-config.psd1` and branch mapping before committing. Keep a named owner for pipeline code, service connections, variable groups, identities and retention.

=== "Custom GitHub Actions workflow"

    Start a GitHub implementation with a repository, rulesets protecting `main`, one Entra application and environment per target, GitHub environments for `test` and `production` (or your equivalent) and a build workflow that uploads an immutable artefact. Add a deployment workflow that downloads that artefact and imports it with environment-scoped values.

    If you adopt ALM4Dataverse, `setup-github.ps1` generates `alm-config.psd1` and caller workflows; review the generated environments, secrets and variables, and confirm your plan supports environment reviewers before relying on them. Keep an owner for workflows, secrets, application users, retention and framework upgrades.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's definition and scope of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control and automation in one place.
- [Solution concepts for ALM](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) and [solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) - managed and unmanaged lifecycles.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) - unpacked solution source in Git.

## Related reading

- [Delivery pipeline](delivery-pipeline.md)
- [Operations and reference](operations-and-reference.md)
- [Choose a route](choose-a-route.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
- [Quick answers](quick-answers.md)
