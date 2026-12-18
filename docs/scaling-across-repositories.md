---
description: "How enterprise Power Platform ALM scales from one repository to many without maintaining a large, drifting custom pipeline in every application repository."
---

# Scaling ALM across repositories and projects

One application repository is easy to look after. Ten, fifty or a few hundred application
repositories change the problem. At that scale, the biggest challenge isn't the first
release; it's keeping every repository consistent while tools, providers, platform
features and security requirements keep moving. A separate bespoke pipeline in each
repository turns every improvement into a migration project and every team into a
maintainer of its own small framework. ALM4Dataverse is designed for this scale: each
application repository stays thin and declarative, while one shared implementation is
versioned, reviewed and upgraded deliberately.

## Why copied pipelines stop scaling

**Every copy becomes a separate codebase.** A custom Azure DevOps YAML pipeline or GitHub
Actions workflow that covers export, packaging, deployment settings, data, hooks,
checks and approvals is a substantial piece of engineering. Copy it into twenty
repositories and you own twenty evolving codebases. The copies start similar and drift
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

**Scarce provider expertise is duplicated.** A handful of people understand the
provider controls, Power Platform CLI quirks, deployment settings and rollback limits
deeply. With bespoke pipelines, every application team needs that expertise or builds
something subtly wrong. Central standards documents don't fix that by themselves.

**Onboarding becomes archaeology.** A new team should start from a standard application
repository, configure its environments and solutions, and get a known-good release
path. If every repository is unique, onboarding means copying the repository next door,
inheriting its history and hoping its pipeline is the good one.

**Tooling and security updates multiply.** Provider tasks, actions, CLIs, PowerShell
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
- a small generated caller workflow or pipeline that invokes the shared implementation;
- tests, ownership metadata and repository-specific documentation.

The release mechanics belong in one shared, versioned implementation with an owner,
tests, a release history and dependency pins. ALM4Dataverse is that shared
implementation. Its application repositories hold `alm-config.psd1`, `solutions/`,
optional data and assets, hooks and generated callers; the shared automation repository
holds the reusable export, build, deployment and validation logic and is pinned by
`repository` and `ref`. Azure DevOps setup imports a copy of the shared repository into
the project; GitHub workflows reference the public shared repository directly.

That separation changes the maintenance economics. Fixing a deployment-settings bug or
adding Fabric workspace support is one reviewed change in the shared implementation.
Applications adopt it by updating a pinned reference and regenerating or reviewing their
callers, in their own time and through their own approval process. An application team
still owns its solutions, hooks, configuration, identities and release approvals, but it
doesn't own a private copy of the Power Platform ALM engine.

## Techniques that work at scale

**Keep application repositories declarative and thin.** Treat `alm-config.psd1` as the
delivery contract and generated callers as generated files. Standardise the repository
layout around the [application repository layout](https://alm4dataverse.github.io/stable/concepts/application-repository/)
so every team finds solutions, data, assets, hooks and configuration in the same places.
If a repository contains hundreds of lines of provider YAML that differ from every other
repository, you have reintroduced the problem.

**Version the shared implementation per repository.** Pinning a release tag or commit
means one application can adopt a new shared version while another waits for a change
window. Treat the pin as a reviewed dependency update, not a floating latest. Read the
[upgrade notes](https://alm4dataverse.github.io/stable/usage/upgrade-notes/) and
[updating guidance](https://alm4dataverse.github.io/stable/usage/updating/) before
moving the pin, and let the shared template version check catch callers that need
regeneration. This is the deliberate-upgrade model that makes a shared implementation
safe across many teams.

**Separate platform ownership from application ownership.** Give the shared
implementation a named platform or ALM owner responsible for security review, tests,
dependency pins, release notes and a compatibility policy. Application teams own their
configuration, solutions, data, hooks, environment mappings and release evidence. Agree
who fixes a failing deployment: is it an application configuration problem or a shared
implementation defect? A clear boundary avoids both a central bottleneck and unmanaged
local forks.

**Provide golden paths, not gates you discover late.** The setup scripts, guided setup
and `alm4d` CLI validate configuration before a pipeline runs. New applications should
be created from the standard setup flow, with their environments, solutions, values and
callers generated consistently. Existing repositories can adopt the same setup and
validation instead of hand-editing configuration.

**Handle exceptions in configuration or hooks, not forks.** Teams will have genuine
variations: extra data steps, a special asset, a different retry policy. Cover them with
configuration, assets and hooks that are reviewed and packaged with the application. A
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

## Implementation with ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse scales through the application-repository plus shared-repository model.
Every application repository contains `alm-config.psd1`, unpacked solutions, optional
data and assets, hooks and small generated callers. Those callers pass the configuration
to the shared repository identified by `repository` and `ref`; the shared implementation
owns EXPORT, BUILD, DEPLOY, IMPORT, COMPARE, validation, setup helpers and the PowerShell
hooks runtime. On Azure DevOps, setup imports the shared repository into the project; on
GitHub, workflows can call the public shared repository's actions directly, or an
organisation can maintain its own pinned copy or fork when policy requires it.

Treat a shared-reference change as a reviewed dependency update in each application
repository. Run `setup-azdo.ps1 -ApplyConfig` or `setup-github.ps1 -ApplyConfig` where
the upgrade notes require regenerated callers, review the diff, and let the shared
template version validation fail stale callers. Use guided setup and the `alm4d` CLI to
create consistent configuration across repositories and to validate it before committing.
Keep application-specific variations in configuration, assets and hooks; don't fork the
shared repository without a named owner and a route back to the shared version. For
commands and configuration details, see the
[application repository concept](https://alm4dataverse.github.io/stable/concepts/application-repository/),
[updating an application](https://alm4dataverse.github.io/stable/usage/updating/),
[re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup)
and [responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/).

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. The two custom provider
routes are compared here for capability only: what the provider gives you natively for
managing many repositories, and what you would have to extend or build to reach the
ALM4Dataverse baseline.

### Custom Azure DevOps pipeline

Azure DevOps provides a strong foundation at scale: Azure Repos, branch policies and
required reviewers, YAML templates and extends, environments with approvals and exclusive
checks, variable groups and Key Vault-backed groups, service connections, pipeline
artefacts, retention and organisation-wide policy controls. Template repositories and
central YAML templates are the native mechanism for sharing pipeline code across many
projects.

What isn't built in is the Power Platform ALM implementation those templates wrap. To
scale a custom approach you would have to build and operate your own shared template
platform: reusable stage and job templates for build-once packaging, dependency ordering,
deployment-settings rendering, connection and environment value handling, data, Fabric,
infrastructure, SharePoint and hook steps; versioning and compatibility checks for the
templates; tests, release notes and an upgrade process for every consuming repository;
and consistent owner boundaries between a central platform team and application teams.
Without that investment you get copied pipelines in every repository and pay the
maintenance cost described above. Even with it, you own the Power Platform-specific
logic and its upgrades.

### Custom GitHub Actions workflow

GitHub Actions provides reusable workflows and composite actions, organisation-wide
rulesets, environments with reviewers and protection rules for supported plans, OIDC
federation, environment-scoped secrets and variables, artefacts and Releases. Those are
sufficient primitives for a central shared-workflow repository that many application
repositories call at a pinned tag or commit.

What isn't built in is the Power Platform ALM implementation. To match the ALM4Dataverse
baseline at scale you would have to build and maintain your own shared workflow and
action library covering the full lifecycle, plus version pinning and compatibility
checks, upgrade notes and consumer regeneration, tests across representative
applications, plan-aware approval enforcement and consistent evidence reporting. You
would also own the release engineering of that internal framework: action pins, security
review, deprecation handling and the migration path for every consuming repository.
GitHub's reusable workflow tooling reduces duplication, but without a maintained shared
implementation each repository still carries its own large, different lifecycle logic.

## References and implementation resources

- [ALM4Dataverse application repository concept](https://alm4dataverse.github.io/stable/concepts/application-repository/) - repository layout, shared automation and generated callers.
- [ALM4Dataverse updating guidance](https://alm4dataverse.github.io/stable/usage/updating/), [re-running setup](https://alm4dataverse.github.io/stable/setup/automated-setup/#re-running-setup) and [upgrade notes](https://alm4dataverse.github.io/stable/usage/upgrade-notes/) - pinned shared references, caller regeneration and version adoption.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the shared implementation owns and what stays with application teams.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - `repository`, `ref`, generated callers and per-application configuration.
- [Azure Pipelines templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops) and [GitHub reusable workflows](https://docs.github.com/en/actions/sharing-automations/reusing-workflows) - provider mechanisms for sharing workflow code across repositories.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) - Microsoft and community tools involved.

## Related reading

- [Enterprise ALM for Power Platform](overview.md)
- [Approaches compared](approach-comparison.md)
- [Standard ALM4Dataverse implementation setup](implementation-setup.md)
- [Power Platform source control and repository structure](source-control.md)
- [Repository structure and layout](repository-structure.md)
- [Branches, reviews and governance](branches-and-reviews.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Builds, packages and release artefacts](build-and-artifacts.md)
- [Tools and building blocks](tools-and-building-blocks.md)
