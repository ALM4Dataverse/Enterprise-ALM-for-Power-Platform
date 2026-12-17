---
description: "Choose your starting route through the Power Platform ALM Fieldbook based on whether you are new to ALM, choosing an approach or building a pipeline."
---

# Choose your Power Platform ALM route

There isn't a single correct reading order for this fieldbook. Most people arrive with a
specific decision in front of them: understanding ALM, choosing an approach, building a
pipeline or preparing something for production. Pick the route below that matches your
situation, then follow the links as far as you need. You can always come back for the
detail when a real decision needs it.

## New to Power Platform ALM

Start with the ideas and vocabulary before diving into pipeline mechanics:

1. [Fieldbook overview](overview.md) explains the lifecycle and maps every page.
2. [Quick answers](quick-answers.md) gives straight answers on what ALM is, which
   approach to start with and what the guide doesn't cover.
3. [Principles and assessment](principles.md) introduces the control points behind
   trustworthy delivery and how to assess an existing process.
4. [Core principles and anti-patterns](core-principles.md) expands those principles and
   links to the common anti-patterns each on their own page.
5. [Environments, solutions and branching](environments-and-solutions.md) covers the
   environment topology and solution boundaries you'll need for everything else.
6. [Branching strategies and environments](branching-strategies.md) pairs branches with
   development environments and explains how changes merge.
7. Keep the [glossary](glossary.md) open when a term is ambiguous.

## Choosing an approach

There's no universal default. Fit depends on your team, constraints and appetite for
running delivery infrastructure:

- [Approaches compared](approaches.md) is the hub, with a summary of the main options and
  where ALM4Dataverse fits.
- [Comparing the approaches](approach-comparison.md) goes through the landscape, strengths
  and limitations by approach.
- [Choosing and migrating](choosing-an-approach.md) covers platform requirements, hybrid or
  coexistence patterns, a decision checklist and exit or migration paths.
- [Anti-patterns overview](anti-patterns.md) helps you spot the shortcuts that make any
  approach fail in practice.

## Building my own pipeline

If you're assembling a custom Azure DevOps pipeline or GitHub workflow from Microsoft's
building blocks, this route takes you from design through to operations:

1. [Custom pipeline reference map](custom-pipeline-reference.md) explains what a custom
   pipeline must own and gives a minimum-viable blueprint.
2. [Lifecycle stages and building blocks](lifecycle-stages-reference.md) maps each stage to
   official tools, tasks, actions and APIs.
3. [Security and reliability checklist](custom-pipeline-checklist.md) covers pinning,
   secrets, permissions, idempotency, failure handling and recovery.
4. [Builds, packages and release artefacts](build-and-artifacts.md) explains build-once,
   artefact identity, validation and retention.
5. [Dependencies and pinning](dependencies-and-pinning.md) covers tool and package
   dependencies, pinned versus unpinned versions and supply-chain risk.
6. [Deployment settings, connections and identities](deployment-settings.md) covers target
   settings and authentication design.
7. [Data, assets and hooks](data-assets-hooks.md) and the
   [artefact guides](data-assets-hooks.md#manage-each-artefact-deliberately) cover
   everything a solution doesn't carry.
8. [References and building blocks](custom-pipeline-references.md) is the full list of
   official sources.

## Preparing for production

Before a release goes live, make sure the controls around it match the risk:

- [Testing and validation](testing-validation.md) and
  [testing and validation strategy](testing-strategy.md) cover test portfolios, test data,
  checks, gates and what ALM can and can't prove.
- [Approvals, promotion and recovery](approvals-recovery.md),
  [approvals and promotion](approvals-and-promotion.md) and [recovery](recovery.md) cover
  promoting one build, approval gates, deployment evidence and how to recover honestly.
- [Security, governance and operations](security-governance.md),
  [securing the release supply chain](release-supply-chain.md) and
  [governance and operations](governance-and-operations.md) cover permissions, supply-chain
  integrity, identity and operating model.
- [Release artefacts, manifests and evidence](artifacts/release-artifacts-evidence.md)
  covers the provenance and evidence you'll want to keep.

## Improving an existing process

If something already works but feels painful, don't start by replacing the tool. Trace one
recent change from request to production and look for the weakest control. The
[principles assessment](principles.md#assessing-an-existing-process) gives you a maturity
scale, the [anti-patterns section](anti-patterns.md) helps diagnose common causes and
[choosing and migrating](choosing-an-approach.md) helps decide whether to improve, replace
or combine approaches.

<aside class="fieldbook-footnote" id="how-alm4dataverse-approaches-this" markdown="1">
<p class="fieldbook-footnote__label">Footnote · ALM4Dataverse</p>

Whichever route you pick, ALM4Dataverse is one option rather than a prerequisite. If you
choose it, its shared Azure DevOps or GitHub automation implements export, build,
deployment, import, validation, approvals and evidence around your configuration. If you
choose another route, the principles, comparisons and anti-patterns still apply. The
[responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
page explains what ALM4Dataverse automates and what your team still owns.

</aside>

## References and custom-pipeline building blocks

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - the platform definition of ALM.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - a practical overview of environments, solutions and automation.
- [Recommendations for safe deployment practices](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/safe-deployments) - validation, progressive exposure and recovery.
- [Power Platform Well-Architected](https://learn.microsoft.com/en-us/power-platform/well-architected/) - wider design guidance that supports delivery choices.

## Related reading

- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Operations and reference](operations-and-reference.md)
- [Quick answers](quick-answers.md)
- [Approaches compared](approaches.md)
- [Custom pipeline reference map](custom-pipeline-reference.md)
- [Anti-patterns overview](anti-patterns.md)
- [Glossary](glossary.md)
