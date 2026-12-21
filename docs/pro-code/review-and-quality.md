---
description: "How teams keep review and quality trustworthy when AI agents increase change volume, using layered checks, careful review and justified exceptions."
---

# Review and quality at agent speed

When an AI agent can produce a pull request in minutes, the limiting factor is rarely the amount of code a team can write. It is the time and attention needed to decide whether the change is correct, safe and worth releasing.

That pressure can push a team towards two bad answers: review everything line by line and become a bottleneck, or approve quickly because the checks are green. Good delivery avoids both by separating what machines can verify from what people must decide.

## The short version

- Automated checks are repeatable evidence; human review is judgement about intent, design and risk. A green build proves neither business correctness nor approval.
- Put the fastest, cheapest checks earliest. Static analysis, unit tests and pull-request validation should catch routine problems before a shared environment is involved.
- Review the diff and the reasoning behind it, not the agent's summary. Generated changes still need owners.
- Warnings and suppressions are decisions. Keep them visible, justified and reviewed rather than silently disabled.

## Layer the checks

No single check answers every question. A useful review pipeline stacks checks by cost and by what they can prove, so obvious defects fail close to the author and expensive environment tests are reserved for questions that need a real Dataverse environment.

![Ladder of checks from fast static analysis, unit tests and configuration warnings through pull-request build validation, package checks and deployment validation to human approval and production observation](../assets/diagrams/guardrail-ladder.svg)

*Figure 1. Put fast, cheap checks first. Each layer catches different problems; none replaces the others or proves a release works in production.*

| Layer | What it is good at | What it cannot prove |
| --- | --- | --- |
| Static analysis, linting and compile-time rules | Known bad patterns in source, quickly and deterministically | That the logic is right or the package can deploy |
| Unit tests and test doubles | Business logic and edge cases without an environment | Real security roles, query performance, service limits or target behaviour |
| Repository and configuration warnings | Missing mappings, unsupported settings or risky dependencies before running anything | That the environment is ready or the release is approved |
| Pull-request build validation | That the change builds and passes checks before merge | That it deploys or works against a real environment |
| Solution Checker and package checks | Component and registration best practice in the packaged solution | Your business logic or target configuration |
| Deployment validation and environment tests | Import, upgrade, integration and user-journey behaviour against real environments | That every production condition has been covered |
| Human approval and post-deployment observation | Whether the risk is acceptable and the outcome is healthy | Guarantees against every defect or incident |

The technical chapters own each layer: [unit testing, test doubles and static analysis](../unit-testing-and-static-analysis.md), [build process](../build-process.md), [test data and quality gates](../test-data-and-quality-gates.md) and [testing and validation](../testing-validation.md). They also name the ALM4Dataverse capabilities and tools that support them.

## Reviewing generated changes

Even with good automation, review volume rises. The review funnel is narrow: many proposed changes enter, automated checks remove the obvious failures and the review conversation focuses on fewer, higher-value questions.

![Review funnel showing many agent-proposed changes narrowed by automated checks, with human review focused on intent, logic and risk before approval and production](../assets/diagrams/review-funnel.svg)

*Figure 2. Automated checks reduce volume, leaving human reviewers to focus on intent, design, risk and whether the evidence is sufficient.*

A review of a generated change should still ask:

- **What is this trying to change, and why?** The pull request should explain intent, not just list edits.
- **Does the diff match the explanation?** An agent's description can sound convincing while missing a file, a dependency or a side effect.
- **What is the blast radius?** Changes to deployment hooks, pipeline files, shared templates, configuration mappings or identity settings deserve a code owner's attention even when small.
- **What proves it?** Tests, screenshots, validation output or a reasoned explanation of why a check does not apply.
- **What happens if it fails?** Recovery or fix-forward should be clear for higher-risk changes.

For teams with less pro-code experience, the review conversation is also a teaching moment. Explain the concern and suggest the next step instead of only rejecting the change. Avoid turning review into a rubber stamp because an agent or a green check produced confidence.

## Warnings and exceptions need an expiry

Some checks find things the team cannot fix immediately: an unmapped component, an unsupported option or an advisory dependency. Suppressing such a warning can be legitimate, but a suppression without scope, reason and review becomes a permanent "ignore" button that hides real problems.

![Warning lifecycle showing a stable warning ID and documentation link leading to a fix or a scoped justified suppression, with review, expiry or removal and invalid suppressions remaining visible](../assets/diagrams/warning-suppression-loop.svg)

*Figure 3. A warning should lead either to a fix or to a scoped, justified suppression with an owner and review date. Blanket suppression hides the next real failure.*

Good warning handling has four properties: a **stable identifier** and documentation link so people can look it up; a **narrow scope** so suppressing one solution does not silence the rest; a **mandatory justification** recorded with the exception; and **periodic review** so it is removed when the reason goes away. [Build process](../build-process.md) and [test data and quality gates](../test-data-and-quality-gates.md) describe how ALM4Dataverse surfaces warnings and suppressions, and what is preview or still developing.

## Keep the gate fast and honest

A slow or noisy gate gets bypassed. Checks should finish quickly enough to run on every pull request, failures should point to the change that caused them, and flaky tests should be treated as defects in the suite rather than background noise. When a rule produces frequent false positives, fix the rule or its configuration instead of encouraging everyone to suppress it.

## Questions for your team

- Which checks run before merge, and which only run later in a shared environment?
- Could a reviewer explain what a green build does and does not prove?
- Who owns warnings and suppressions, and when were they last reviewed?
- Are experienced reviewers spending time on substance, or correcting avoidable mistakes that automation could catch?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse turns review support into mapped build steps. At BUILD it runs declared test and build commands and can fail on failing tests or error-level analyser findings before packing; the packed solution can be checked separately at a configured threshold. Optional Solution Checker and deployment validation add package and target checks. Guided setup records component mappings and analysis settings in `alm-config.psd1`. Repository configuration warnings with stable documentation links and scoped suppressions, and a separate read-only pull-request validation job, are **PREVIEW** additions; confirm current availability before relying on them. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/) and [building releases](https://alm4dataverse.github.io/stable/usage/building-releases/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Make checks layered by cost in custom pipelines: fast source checks and tests first, package checks next, shared-environment validation only after those pass, and approval before production. Run pull-request gates with read-only permissions; keep release publishing, tags and deployment on protected branches. Record a warning only when it has a stable identifier, a linked explanation, a narrow scope and a review date; reject blanket suppressions.

```yaml
# GitHub Actions - pull-request checks without release side effects
on: [pull_request]
permissions:
  contents: read
jobs:
  quality:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: dotnet test ./tests/Contoso.Tests.csproj --configuration Release
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
      - run: pac solution check --path ./out/ContosoCore.zip --outputDirectory ./reports
```

```yaml
# Azure DevOps - branch validation, then a separate gated deployment stage
pr:
  branches:
    include: [main]
stages:
  - stage: Validate
    jobs:
      - job: Check
        pool: { vmImage: windows-latest }
        steps:
          - task: PowerPlatformToolInstaller@2
          - task: PowerPlatformPackSolution@2
            inputs:
              solutionSourceFolder: '$(Build.SourcesDirectory)/solutions/ContosoCore'
              solutionOutputFile: '$(Build.ArtifactStagingDirectory)/ContosoCore.zip'
              SolutionType: Managed
          - task: PowerPlatformChecker@2
            inputs:
              authenticationType: PowerPlatformSPN
              PowerPlatformSPN: 'PowerPlatform-DEV'
              FilesToAnalyze: '$(Build.ArtifactStagingDirectory)/ContosoCore.zip'
              RuleSet: '0ad12346-e108-40b8-a956-9a8f95ea18c9'
              FailOnPowerAppsCheckerAnalysisError: true
```

Use the platform's branch policy or ruleset to make the fast check required; use environment protection and approvals for the deployment stage on Azure DevOps or GitHub. A green analytical gate still does not prove user behaviour, so keep deployment validation and acceptance testing separate. Do not put credentials for a shared or production environment in a pull-request job that contributors or agents can edit.

## References and implementation resources

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) - unit testing and community test doubles.
- [Use Power Apps checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - Microsoft's package-time static analysis.
- [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) - Roslyn and JavaScript/TypeScript analyzer documentation.
- [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) - the ALM4Dataverse test double for server-side code.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework checks and what remains the team's judgement.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [Branches, reviews and repository hygiene](../branches-and-reviews.md)
- [Unit testing, test doubles and static analysis](../unit-testing-and-static-analysis.md)
- [Build process and pull-request validation](../build-process.md)
- [Test data, validation environments and quality gates](../test-data-and-quality-gates.md)
- [Testing and validation](../testing-validation.md)
- [Release supply chain security](../release-supply-chain.md)
- [Teams without a pro-code background](skills-and-support.md)
