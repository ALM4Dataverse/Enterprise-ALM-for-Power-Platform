---
description: "How enterprise Power Platform ALM scales from one repository to many without maintaining a large, drifting custom pipeline in every application repository."
---

# Scaling ALM across repositories and projects

One application repository is easy to look after. Ten, fifty or a few hundred change the problem. At that scale the biggest challenge isn't the first release; it's keeping every repository consistent while tools, Git platforms, platform features and security requirements keep moving.

A separate bespoke pipeline in each repository turns every improvement into a migration project and every team into a maintainer of its own small framework. ALM4Dataverse is designed for this scale: each application repository stays thin and declarative, while one shared implementation is versioned, reviewed and upgraded deliberately.

## Why copied pipelines stop scaling

**Every copy becomes a separate codebase.** A custom Azure DevOps YAML pipeline or GitHub
Actions workflow that covers export, packaging, deployment settings, data, hooks,
checks and approvals is a substantial piece of engineering. Copy it into twenty
repositories and you own twenty evolving codebases.

The copies start similar and drift
when one team adds a retry, another upgrades a task version and a third works around a
platform quirk. Within a year nobody can safely change one without reviewing all of
them.

**Improvements don't propagate.** Suppose you fix a secret-handling bug, add a build
verification step or adopt a new deployment setting. With per-repository pipelines, each
application team must reapply the change, retest it and release its own pipeline. The
cost of every ALM improvement scales with the number of repositories, not with the size
of the fix.

**Controls and evidence diverge.** An auditor asking "show me how every production
release is approved and which build identity deployed it" needs one answer, not a survey
of dozens of workflow files. Copied pipelines drift in approval gates, pinning, retention,
secret mapping and verification. Some repositories will be excellent; others will be
the weakest link.

**Scarce Azure DevOps and GitHub expertise is duplicated.** A handful of people understand
the platform controls, Power Platform CLI quirks, deployment settings and rollback limits
deeply. With bespoke pipelines, every application team needs that expertise or builds
something subtly wrong. Central standards documents don't fix that by themselves.

**Onboarding becomes archaeology.** A new team should start from a standard application
repository, configure its environments and solutions, and get a known-good release
path. If every repository is unique, onboarding means copying the repository next door,
inheriting its history and hoping its pipeline is the good one.

**Tooling and security updates multiply.** Azure DevOps tasks, GitHub actions, CLIs, PowerShell
modules and container images need pinning and upgrade review. With many independent
pipelines, each repository has its own upgrade queue, and some will wait far too long.

## What scales instead

The unit of reuse should be the release implementation, not a document or a template
file people copy. Every application repository should contain only what is genuinely
specific to that application:

- configuration describing its solutions, branches, environments, values, data, assets
  and hooks;
- the unpacked solution source, configuration data, scripts and templates for that
  application;
- a small generated workflow or pipeline that invokes the shared implementation;
- tests, ownership metadata and repository-specific documentation.

The release mechanics belong in one shared, versioned implementation with an owner,
tests, a release history and dependency pins. ALM4Dataverse is that shared
implementation. Its application repositories hold `alm-config.psd1`, `solutions/`,
optional data and assets, hooks and generated workflow and pipeline files; the shared automation repository
holds the reusable export, build, deployment and validation logic and is pinned by
`repository` and `ref`.

Azure DevOps setup imports a copy of the shared repository into
the project; GitHub workflows reference the public shared repository directly.

That separation changes the maintenance economics. Fixing a deployment-settings bug or
adding Fabric workspace support is one reviewed change in the shared implementation.
Applications adopt it by updating a pinned reference and regenerating or reviewing their
generated workflow and pipeline files, in their own time and through their own approval process.

An application team
still owns its solutions, hooks, configuration, identities and release approvals, but it
doesn't own a private copy of the Power Platform ALM engine.

That shared implementation also reduces the pro-code learning burden. A team with little engineering experience does not need to write and maintain export, build and deployment scripts to start contributing; it works through guided setup, a standard repository shape and checks that fail with repeatable feedback. Platform owners still have to provide plain-language setup and support, and reviewers still need capacity to help contributors grow. [Teams without a pro-code background](pro-code/skills-and-support.md) covers that side of scale.

## Techniques that work at scale

**Keep application repositories declarative and thin.** Treat `alm-config.psd1` as the
delivery contract and generated workflow and pipeline files as generated output. Standardise the repository
layout around the [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
so every team finds solutions, data, assets, hooks and configuration in the same places.
If a repository contains hundreds of lines of Azure DevOps or GitHub YAML that differ from every other
repository, you have reintroduced the problem.

**Version the shared implementation per repository.** Pinning a release tag or commit
means one application can adopt a new shared version while another waits for a change
window. Treat the pin as a reviewed dependency update, not a floating latest.

Read the
[upgrade notes](https://alm4dataverse.github.io/stable/usage/upgrade-notes/) and
[updating guidance](https://alm4dataverse.github.io/stable/usage/updating/) before
moving the pin, and let the shared template version check catch generated workflow and pipeline files that need
regeneration. This is the deliberate-upgrade model that makes a shared implementation
safe across many teams.

**Separate platform ownership from application ownership.** Give the shared
implementation a named platform or ALM owner responsible for security review, tests,
dependency pins, release notes and a compatibility policy. Application teams own their
configuration, solutions, data, hooks, environment mappings and release evidence.

Agree
who fixes a failing deployment: is it an application configuration problem or a shared
implementation defect? A clear boundary avoids both a central bottleneck and unmanaged
local forks.

**Provide golden paths, not gates you discover late.** The setup scripts, guided setup
and `alm4d` CLI validate configuration before a pipeline runs. New applications should
be created from the standard setup flow, with their environments, solutions, values and
generated workflow and pipeline files created consistently. Existing repositories can adopt the same setup and
validation instead of hand-editing configuration.

**Handle exceptions in configuration or hooks, not forks.** Teams will have genuine
variations: extra data steps, a special asset, a different retry policy. Cover them with
configuration, assets and hooks that are reviewed and packaged with the application.

A
fork of the shared implementation should be a last resort with an owner and a path back
to the main shared version; otherwise every fork becomes another big, different thing to
maintain.

**Make upgrades boring.** Run the shared implementation's own tests and a small set of
representative pilot applications against a new shared version before broad adoption.
Publish clear release notes and a suggested adoption window. Track which repositories
are on which shared version so security fixes and important changes don't sit unseen in
an old pin.

**Keep environment and identity conventions consistent.** Many repositories multiply
environments, service connections, variable groups, GitHub environments, application
users and process owners. Define naming, least-privilege roles, approval gates and
ownership conventions once, and have setup create or validate as much as possible.
Central consistency doesn't mean one shared production credential; it means each
application gets its own scoped identity following the same pattern.

**Plan repository boundaries before the hundredth repo.** Decide whether applications
are one repository per deployable application, multiple solutions in one repository or a
small portfolio. Keep shared connectors, security roles and core configuration in
clearly owned repositories and list them in dependency order. Avoid both a single giant
repository that every team must coordinate through and hundreds of tiny repositories
with no shared standards.

### Share a base solution between repositories

Several applications often need the same supplier table, connector or security roles. Copying them into each repository gives you several owners of one component. Treat the base as a product instead:

- **One repository owns it.** It has its own releases, and nobody else exports those components.
- **Consumers install a released, managed version** in their development environments. They build on top and never edit it.
- **Each consumer records the minimum version it needs.** Check that version in the target before importing.
- **The base goes to production first,** and only with changes existing consumers can live with. Add the new column in one release; remove the old one after every consumer has stopped using it.
- **Test the oldest supported consumer against the new base.** That's the pairing production will actually run between the two releases.

Upgrading the base is the risky part. Dataverse won't remove a component while another managed solution depends on it, so one slow team can block a clean-up for everybody. Agree how long an old column stays before you publish it. ALM4Dataverse orders solutions within one application repository. Coordinating releases between repositories is still your job.

### When one repository can't move

Pilot a shared upgrade on one representative application. Rehearse an install and an upgrade, then compare manifests and timings. Let the other teams adopt the tested reference in reviewed changes. If the finance app needs an older tool, record its current pin, the incompatibility, a named owner and an expiry date. Track resolved references across repositories until the last exception closes. Merging a fix into shared code hasn't patched a single pinned application yet.

![One shared implementation release feeding multiple thin application repositories with different pins and adoption timing](assets/diagrams/shared-implementation-upgrade.svg)

*Figure 1. Platform owners release one shared implementation; each thin application repository adopts a pinned version through a reviewed change.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Choose a pinning policy for all your repositories](https://alm4dataverse.github.io/stable/concepts/versioning-and-pinning/). Updating the shared repository doesn't patch an application pinned to an older release.

## Implementing this in your own Azure DevOps or GitHub pipelines

In Azure DevOps, declare the shared repository and its reviewed reference under `resources.repositories`, then use `extends` with a template from that repository. Restrict service connections to pipelines that use the approved template where appropriate.

In GitHub Actions, call a reusable workflow by full commit SHA. This job fragment assumes a workflow accepting a `solution` string. Replace the example repository and SHA with the reviewed values.

```yaml
jobs:
  build:
    permissions:
      contents: read
    uses: contoso/shared-alm/.github/workflows/build.yml@<full-commit-sha>
    with:
      solution: ContosoSuppliers
```

Keep a record of the resolved version for each repository. An update bot can propose changes, but the application team still needs evidence that the new version works.

## References and implementation resources

- [ALM4Dataverse application repository concept](https://alm4dataverse.github.io/stable/concepts/application-repository/) - repository layout, shared automation and generated workflow and pipeline files.
- [ALM4Dataverse updating guidance](https://alm4dataverse.github.io/stable/usage/updating/), [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [upgrade notes](https://alm4dataverse.github.io/stable/usage/upgrade-notes/) - pinned shared references, regenerating workflow and pipeline files and version adoption.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the shared implementation owns and what stays with application teams.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - `repository`, `ref`, generated workflow and pipeline files and per-application configuration.
- [Azure Pipelines templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops) and [GitHub reusable workflows](https://docs.github.com/en/actions/sharing-automations/reusing-workflows) - platform mechanisms for sharing workflow code across repositories.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools involved.

## Related reading

- [Dependencies and pinning in Power Platform ALM](dependencies-and-pinning.md)
- [Securing the release supply chain](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
