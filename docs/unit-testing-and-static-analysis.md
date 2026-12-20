---
description: "Fast code-level checks for Dataverse plug-ins and clients: unit tests with test doubles, Roslyn analysers and Solution Checker as gates, and their limits."
---

# Unit testing, test doubles and static analysis for Dataverse code

Some defects are cheapest to catch before the code ever leaves a developer machine: a plug-in that sets a field it shouldn't, a client that retrieves every column on every call, a connection string with a secret in it. Deployment validation can't find those quickly, because by the time a package reaches a validation environment you've paid for a build, an import and a round trip. This chapter covers the fast layer underneath [testing and validation](testing-validation.md): unit tests for compiled Dataverse code, the test doubles that make those tests possible without a live environment, and static analysis that flags known-bad patterns at compile time or package time.

None of it replaces integration testing against real Dataverse. It buys you a cheap answer to a narrow question — does this code do what the test says, and does it avoid the mistakes we can predict? — on every change, instead of discovering the same mistake in a shared validation environment.

## Why code-level checks earn their keep

A pull request gate only works if it tells the truth quickly. Environment-bound checks are essential, but they're slow, they contend for shared targets, and their failures are harder to read: was it the code, the target's data, a hook, or someone else's concurrent import? Code-level checks run in the build agent with no Dataverse connection, so a failure points at the change that caused it and the developer who can fix it is usually already looking at the pull request.

That speed changes what you can afford to check. If a check takes twenty minutes and depends on a shared environment, you'll run it nightly and read the results late. If it takes a minute, you run it on every commit, fix failures the same day, and keep the expensive environment tests for the questions only a real Dataverse can answer: security roles, query behaviour, throttling, plug-in registration and the actual import and upgrade path.

## Test doubles for Dataverse code

Dataverse ships no test framework for server-side code. Microsoft's own guidance points you at community frameworks that fake the Organization service so .NET tests can exercise a plug-in, custom workflow activity or client without a connection.

The point of a test double is independence. A stub returns canned answers; a fake implements a simplified working version of the dependency; a mock additionally verifies the interactions your code made. For Dataverse work you want the second kind — a fake Organization service that actually stores records and evaluates queries, because your plug-in's behaviour depends on what the service gives back. Whatever you choose, the double must be hermetic: no network, no live environment, no shared state another suite can change mid-run, and no ordering against other tests. If the "unit" test needs a real org to behave, you've built an integration test with extra steps and lost the speed that justified it. Seed the double at the boundary — the service seam — rather than reaching inside your own code, and assert on behaviour and outcomes, not on which internal methods were called.

You have two realistic choices for the fake:

- **Fake4Dataverse** is the ALM4Dataverse project's own fake, first released in December 2026. It implements the Organization service in memory — records, queries, pipeline hooks, roles — and can export metadata from a development environment into XML fixtures your tests load, so the fake's shape tracks a real environment without copying production data. Prefer its strict preset in CI: a double that silently answers whatever you ask is a stub flattering your code, whereas one that fails on unhandled requests tells you what your code actually assumes. Handler coverage and adapters are catalogued in its [documentation](https://alm4dataverse.github.io/fake4dataverse/); check them against the requests your code makes before adopting it.
- **FakeXrmEasy** is the longer-established community option. It also mocks the server-side APIs for fast unit tests, and Microsoft doesn't support it either. If your team already has tests on it, the question is maintenance and coverage, not a forced migration.

Pick by evidence, not fashion: which requests and messages your code actually uses, how completely each fake handles them, how it deals with metadata your code depends on, and whether the project is actively maintained. Both need a .NET test framework (xUnit, NUnit, MSTest or similar) around them; the fake replaces Dataverse, not your assertions.

A good test in this style is dull on purpose:

1. **Arrange** with fixture metadata and seeded records. Generate the metadata fixture from a development environment, commit it like code, and regenerate it when the schema changes. Never seed from production data.
2. **Act** through the real code path: register your actual plug-in step against the fake context, or call the client code with the fake service, and let the pipeline hooks run.
3. **Assert** on outcomes you can observe without a server: the records created or updated, the exceptions thrown, and the fake's operation log, which reads like a transcript of what your code tried to do.

> [!WARNING]
> **A passing fake test proves your logic, not Dataverse.** A fake can't prove that a security role permits the operation, that a query performs acceptably, that the service honours its limits under load, or that a message behaves exactly as the real service behaves. Pair fast fake-based tests in every pull request with fewer integration tests against a real validation environment, as [testing and validation](testing-validation.md) describes.

One caution on specifics: fake behaviour around unpublished records and solution layers was still settling in the first Fake4Dataverse release. Check the current version's documentation for edge cases like that instead of encoding an assumption in your tests, and re-check after you upgrade the package.

## Static analysis: compile-time rules and package-time rules

Static analysis comes in two flavours for Dataverse code, and they catch different things.

**Compile-time analysers** inspect your source while it builds. The ALM4Dataverse project's Roslyn analysers cover Dataverse plug-ins, custom workflow activities and .NET clients, targeting the mistakes that keep recurring in delivery — secrets in connection strings and plug-ins that store state between calls are the two worth promoting to errors first. Severities are configurable per rule category, so you can promote the rules that matter and leave the rest as warnings while you tune out false positives. The full rule list lives with the product documentation; what matters here is the pattern: a rule is a codified incident, bought once and enforced on every change. At the time of writing the analyser package had documentation published ahead of its NuGet release, so check its current availability before you wire it into a build as a blocking gate.

**Solution Checker** inspects the packed solution instead of your source. It runs Microsoft's best-practice rules over web resources, plug-in registrations, flows, workflow activities and Power Fx, and because it sees the package it can catch registration and component problems that source analysis never sees. What it can't do is read your logic: it won't tell you a plug-in mishandles the target entity, because by package time the reasoning is compiled away.

| Check | Sees | Catches well | Misses |
| --- | --- | --- | --- |
| Roslyn analysers | Your source, during build | Known code patterns: secrets, statelessness, retrieval habits, depth and registration hygiene in code | Anything only visible in the packaged solution; runtime behaviour |
| Solution Checker | The packed solution | Component and registration best practice, deprecated patterns, package-level findings | Your code's logic; whether behaviour is correct |
| Unit tests with a fake | Your code's behaviour against simulated Dataverse | Business logic, field handling, exception paths, pipeline interaction as you modelled it | Real security, real query semantics, throttling, import behaviour |
| Deployment validation | The artefact in a real environment | Import and upgrade success, hook behaviour, target settings resolution | Whether users can complete their work |

Use them as complements with different evidence, not as ranked substitutes. A rule promoted to an error in a compile-time analyser and a checker finding at the same severity are both reasonable pull-request gates; neither makes the unit tests redundant, because rules check patterns and tests check decisions.

Suppressions deserve the same review discipline as the code. A justified suppression states why the rule doesn't apply; a blanket suppression file is just a way of turning the gate off quietly. When a rule produces false positives often enough that everyone suppresses it, fix the rule configuration or drop the rule — a gate people route around teaches them to route around gates.

## Keeping the gate fast and honest

Order checks by cost and run the cheap ones everywhere. Analysers run during the build you were doing anyway. Fake-based unit tests should finish in seconds to a few minutes; if they creep up, look for tests that quietly depend on real environments, sleeps, or fixtures that rebuild the world per test. Snapshot isolation and per-test seeding keep parallel runs independent, which matters more as the suite grows. And keep the double at the boundary: test your code against a fake *service*, not against mocks of your own classes, or you'll end up verifying that your code calls itself.

Treat fixtures as part of the change. When a table gains a column your code reads, the metadata fixture, the fake's handling and the test belong in the same pull request. If they drift, tests start passing against a Dataverse that doesn't exist — the expensive version of a false green.

Resist promoting every rule to an error on day one. Start with the small set that prevents your recurring incidents, watch the warnings for a release or two, then tighten. A gate that blocks merges for noise will be bypassed within a month; a gate that blocks only real defects becomes the thing developers run locally before they push.

## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Start with the [ALM4Dataverse baseline](implementation-setup.md#alm4dataverse-baseline).

ALM4Dataverse supplies no unit-test framework or fake, and it doesn't pretend to: test authoring stays with your team, as [testing and validation](testing-validation.md) sets out. What it gives you is a build whose `buildCommand` mappings already compile your projects into solutions during BUILD. Run your .NET build and tests there — with analyser rules at the severities you've chosen — so a failing test or an error-level analyser finding fails BUILD before the artefact is packaged or validated. Keep the test projects and metadata fixtures in source control with the code they test; only the built plug-in assembly mapped into the solution travels in the artefact.

Solution Checker is the package-time half of the same build. When `solutionCheck` is enabled, BUILD runs `pac solution check` over the packed solutions and fails at your configured threshold, complementing rather than repeating the source-level rules. For the UI layer, ALM4Dataverse's Playwright support runs browser tests against deployed applications at configurable points; that's end-to-end evidence against a real environment, covered in [testing and validation](testing-validation.md), and it doesn't replace these code-level checks.

See [adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/) for `buildCommand` mappings, the [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) for `solutionCheck`, and [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/) for the browser-test configuration.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this guide. The custom provider routes below are compared on native capability only: what Azure DevOps or GitHub and Microsoft's Power Platform tooling provide for code-level checks, and what you would extend or build to match the baseline above. Test doubles and analysers themselves are libraries you reference in either route; choosing one doesn't depend on the provider.

### Custom Azure DevOps pipeline

Azure DevOps natively provides build validation branch policies, hosted agents with .NET toolchains, NuGet and package restore, build artefacts and test-result publication, so compiling with analysers and running .NET tests in a pull-request build is well supported. Microsoft's Power Platform Build Tools adds a Solution Checker task for the package-time rules. What you would have to build and maintain is the consistency around it: the same test and analyser configuration across every application repository, threshold and suppression policy for checker findings, a process for exporting and refreshing metadata fixtures from a development environment, and report retention that ties results to the exact commit. Without that, each repository invents its own gate and the evidence drifts.

### Custom GitHub Actions workflow

GitHub Actions natively provides pull-request workflows with required status checks and rulesets, hosted runners with .NET toolchains, dependency caching and artefact upload, so the same compile-time and unit-test checks run as merge gates. Microsoft's Power Platform Actions include a solution check action for package-time analysis. Matching the baseline means building the same shared decisions yourself: reusable workflows that apply one analyser severity and test configuration everywhere, checker thresholds with published reports, fixture export and refresh from a development environment, and plan-aware protection where private-repository required checks aren't available. The checks are identical; the maintenance of keeping them identical is the work you take on.

## References and implementation resources

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) - Microsoft's guidance on unit testing server-side code and community test-double frameworks.
- [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) - the in-memory `IOrganizationService` fake from the ALM4Dataverse project: handler coverage, metadata fixtures, presets and adapters.
- [FakeXrmEasy](https://github.com/DynamicsValue/fake-xrm-easy) - the established community fake for Dataverse server-side APIs.
- [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) and [analyser rules](https://alm4dataverse.github.io/dataverse-analyzers/stable/rules/) - Roslyn rules for plug-ins, custom workflow activities and clients, with per-rule guidance and severities.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) - Microsoft's package-time static analysis rules and severities.
- [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/), [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/) and the [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - `buildCommand` mappings, browser-test configuration and `solutionCheck` in ALM4Dataverse.
- [Testing and validation](testing-validation.md) and [Tools and building blocks](tools-and-building-blocks.md) - where these checks sit in the wider test portfolio, and the catalogue entries for the tools named here.

## Related reading

- [Power Platform ALM testing and validation](testing-validation.md)
- [Building and validating a Power Platform release](build-process.md)
- [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Enterprise ALM for Power Platform glossary](glossary.md)
- [Standard ALM4Dataverse implementation setup](implementation-setup.md)
