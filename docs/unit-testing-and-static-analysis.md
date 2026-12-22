---
description: "Fast code-level checks for Dataverse plug-ins and clients: unit tests with test doubles, Roslyn analysers and Solution Checker as gates, and their limits."
---

# Unit testing, test doubles and static analysis for Dataverse code

Some defects are cheapest to catch before the code leaves a developer machine: a plug-in that sets a field it should not, a client that retrieves every column on every call, a connection string with a secret in it. Deployment validation cannot find those quickly, because by the time a package reaches a validation environment you have paid for a build, an import and a round trip.

The fast layer underneath [testing and validation](testing-validation.md) covers unit tests for compiled Dataverse code, the test doubles that make those tests possible without a live environment, and static analysis that flags known-bad patterns at compile time or package time.

None of it replaces integration testing against real Dataverse. It buys a cheap answer to a narrow question — does this code do what the test says, and does it avoid the mistakes we can predict? — on every change, instead of discovering the same mistake in a shared validation environment.

## Why code-level checks earn their keep

A pull request gate only works if it tells the truth quickly. Environment-bound checks are essential, but they are slow, they contend for shared targets, and their failures are hard to read: was it the code, the target's data, a hook, or someone else's concurrent import?

Code-level checks run in the build agent with no Dataverse connection. A failure points at the change that caused it, and the developer who can fix it is usually already looking at the pull request.

They also act as a learning scaffold for teams new to pro-code. A clear failure from an analyser or fake-based test gives a new contributor a concrete next step without sending them away to debug a shared environment. It does not replace pairing or judgement, and a prompt that asks someone to approve generated code they cannot understand is still a weak control; fast checks reduce how often that happens.

That speed changes what you can afford to check. A twenty-minute check that depends on a shared environment gets run nightly, and its results are read late. A one-minute check runs on every commit, and failures are fixed the same day. The expensive environment tests stay for the questions only a real Dataverse can answer: security roles, query behaviour, throttling, plug-in registration and the actual import and upgrade path.

## Test doubles for Dataverse code

Dataverse ships no test framework for server-side code. Microsoft's guidance points to community frameworks that fake the Organization service, so .NET tests can exercise a plug-in, custom workflow activity or client without a connection.

The point of a test double is independence. A stub returns canned answers. A fake implements a simplified working version of the dependency. A mock also verifies the interactions your code made. For Dataverse work you want the second kind: a fake Organization service that stores records and evaluates queries, because your plug-in's behaviour depends on what the service returns.

Whatever you choose, the double must be hermetic. No network, no live environment, no shared state that another suite can change mid-run, no ordering against other tests. If a unit test needs a real organisation to behave, it is an integration test with extra steps, and it has lost the speed that justified it.

Seed the double at the service seam rather than reaching inside your own code, and assert on behaviour and outcomes, not on which internal methods were called.

You have two realistic choices for the fake:

- **Fake4Dataverse** is the ALM4Dataverse project's own fake. It implements the Organization service in memory — records, queries, pipeline hooks, roles — and can export metadata from a development environment into XML fixtures your tests load. The fake's shape then tracks a real environment without copying production data. Prefer its strict preset in CI: a double that silently answers whatever you ask flatters your code, while one that fails on unhandled requests tells you what your code assumes.
- **FakeXrmEasy** is the longer-established community option. It also mocks the server-side APIs for fast unit tests, and Microsoft does not support it either. If your team already has tests on it, the question is maintenance and coverage, not a forced migration.

Pick by evidence: which requests and messages your code uses, how completely each fake handles them, how it deals with the metadata your code depends on, and whether the project is actively maintained. Fake4Dataverse's handler coverage and adapters are catalogued in its [documentation](https://alm4dataverse.github.io/fake4dataverse/); check them against the requests your code makes before adopting it.

Both need a .NET test framework (xUnit, NUnit, MSTest or similar) around them. The fake replaces Dataverse, not your assertions.

A good test in this style is dull on purpose:

1. **Arrange** with fixture metadata and seeded records. Generate the metadata fixture from a development environment, commit it like code, and regenerate it when the schema changes. Never seed from production data.
2. **Act** through the real code path. Register the actual plug-in step against the fake context, or call the client code with the fake service, and let the pipeline hooks run.
3. **Assert** on outcomes you can observe without a server: records created or updated, exceptions thrown, and the fake's operation log, which reads like a transcript of what your code tried to do.

> [!WARNING]
> **A passing fake test proves your logic, not Dataverse.** A fake cannot prove that a security role permits the operation, that a query performs acceptably, that the service honours its limits under load, or that a message behaves exactly as the real service does. Pair fast fake-based tests in every pull request with fewer integration tests against a real validation environment, as [testing and validation](testing-validation.md) describes.

One caution on specifics: fake behaviour around unpublished records and solution layers was still settling in the first Fake4Dataverse release. Check the current version's documentation for edge cases like that instead of encoding an assumption in your tests, and re-check after you upgrade the package.

The fake returns a case and the plug-in sets the right category. That test still passes if the step was registered on the wrong message or its filtering attributes exclude the change. Deploy the package, close an existing case using the intended role and check the saved value. Keep both tests: they catch different faults.

## Static analysis: compile-time rules and package-time rules

Static analysis comes in two flavours for Dataverse code, and they catch different things.

**Compile-time analysers** inspect your source while it builds. The ALM4Dataverse project's `ALM4Dataverse.DataverseAnalyzers` Roslyn package covers Dataverse plug-ins, custom workflow activities and .NET clients, and the `@alm4dataverse/dataverse-analyzers` ESLint preset covers JavaScript and TypeScript projects. They target mistakes that keep recurring in delivery; secrets in connection strings and plug-ins that store state between calls are the two worth promoting to errors first.

Severities are configurable per rule category, so you can promote the rules that matter and leave the rest as warnings while you tune out false positives.

A rule is a codified incident: bought once and enforced on every change. The full rule list lives with the product documentation. Check the current package version, rule names and documented preview status before wiring an analyser into a build as a blocking gate.

**Solution Checker** inspects the packed solution instead of your source. It runs Microsoft's best-practice rules over web resources, plug-in registrations, flows, workflow activities and Power Fx. Because it sees the package, it catches registration and component problems that source analysis never sees.

What it cannot do is read your logic: it will not tell you that a plug-in mishandles the target entity, because by package time the reasoning is compiled away.

| Check | Sees | Catches well | Misses |
| --- | --- | --- | --- |
| Roslyn analysers | Your source, during build | Known code patterns: secrets, statelessness, retrieval habits, depth and registration hygiene in code | Anything only visible in the packaged solution; runtime behaviour |
| Solution Checker | The packed solution | Component and registration best practice, deprecated patterns, package-level findings | Your code's logic; whether behaviour is correct |
| Unit tests with a fake | Your code's behaviour against simulated Dataverse | Business logic, field handling, exception paths, pipeline interaction as you modelled it | Real security, real query semantics, throttling, import behaviour |
| Deployment validation | The artefact in a real environment | Import and upgrade success, hook behaviour, target settings resolution | Whether users can complete their work |

Use them as complements with different evidence, not as ranked substitutes. A rule promoted to an error in a compile-time analyser and a checker finding at the same severity are both reasonable pull-request gates. Neither makes the unit tests redundant, because rules check patterns and tests check decisions.

Suppressions deserve the same review discipline as the code. A justified suppression states why the rule does not apply. A blanket suppression file is a quiet way of turning the gate off. When a rule produces false positives often enough that everyone suppresses it, fix the rule configuration or drop the rule. A gate people route around teaches them to route around gates.

## Keeping the gate fast and honest

Order checks by cost and run the cheap ones everywhere. Analysers run during the build you were doing anyway. Fake-based unit tests should finish in seconds to a few minutes. If they creep up, look for tests that quietly depend on real environments, sleeps, or fixtures that rebuild the world per test.

Snapshot isolation and per-test seeding keep parallel runs independent, which matters more as the suite grows. Keep the double at the boundary: test your code against a fake *service*, not against mocks of your own classes, or you end up verifying that your code calls itself.

Treat fixtures as part of the change. When a table gains a column your code reads, the metadata fixture, the fake's handling and the test belong in the same pull request. If they drift, tests start passing against a Dataverse that does not exist — the expensive version of a false green.

Resist promoting every rule to an error on day one. Start with the small set that prevents your recurring incidents, watch the warnings for a release or two, then tighten. A gate that blocks merges for noise will be bypassed within a month. A gate that blocks only real defects becomes the thing developers run locally before they push.

![Four code checks - static analyzers, Solution Checker, unit tests with test doubles and deployment or integration tests - comparing what each sees, catches well and misses](assets/diagrams/code-check-coverage.svg)

*Figure 1. Code-level checks are complementary: source analysis, package analysis, fake-based unit tests and real-environment tests see different layers of the problem.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse runs code-level checks as ordinary build steps. At BUILD it runs mapped build commands on the component's solution entry, so a failing test or an error-level analyser finding fails the build before packaging; the packed solution is checked separately at the threshold you set. `ALM4Dataverse.DataverseAnalyzers` supplies Roslyn rules for .NET and the `@alm4dataverse/dataverse-analyzers` ESLint preset for JavaScript and TypeScript; Fake4Dataverse supplies the fake service. Enabling `staticAnalysis.enforce` requires the recommended analyzers and ESLint configuration for detected projects.

Seed fake-service tests from metadata fixtures exported from a development environment, use the Fake4Dataverse strict preset in CI, and keep integration tests against real Dataverse for what fakes cannot prove.

To configure this, map each test command in guided setup's component-mappings editor (or on the solution entry in `alm-config.psd1`); your tests are application code and stay in source control. For more information see [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/).

## Implementing this in your own Azure DevOps or GitHub pipelines

After checkout and SDK setup, run the tests in the build job. Replace the example solution path with yours. The work is consistency: the same test command and the same analyser severities in every repository.

```yaml
# GitHub Actions
- run: dotnet test ./src/Contoso.sln --configuration Release
  # Roslyn analysers run during the build; set severities in .editorconfig
```

The Azure DevOps equivalent is `DotNetCoreCLI@2` with `command: test`. Either way, fail the build on the test result, not on a log you read afterwards.

Three details decide whether the gate stays useful. Seed the fake from metadata exported from a development environment, commit the fixtures, and regenerate them with schema changes. Keep tests hermetic: no live environment, no sleeps, snapshot isolation for parallel runs. Treat analyser suppressions like code — justified in review, or the gate quietly turns itself off. Solution Checker complements these checks; it does not replace them.

## References and implementation resources

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) — Microsoft's guidance on unit testing server-side code and community test-double frameworks.
- [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) — the in-memory `IOrganizationService` fake from the ALM4Dataverse project: handler coverage, metadata fixtures, presets and adapters.
- [FakeXrmEasy](https://github.com/DynamicsValue/fake-xrm-easy) — the established community fake for Dataverse server-side APIs.
- [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) and [analyser rules](https://alm4dataverse.github.io/dataverse-analyzers/stable/rules/) — Roslyn rules for plug-ins, custom workflow activities and clients, with per-rule guidance and severities.
- [Solution checker](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/use-powerapps-checker) — Microsoft's package-time static analysis rules and severities.
- [Adding Dataverse components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/), [Playwright tests](https://alm4dataverse.github.io/stable/setup/playwright-tests/) and the [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) — component build mappings, browser-test configuration and checker configuration in ALM4Dataverse.
- [Review and quality at agent speed](pro-code/review-and-quality.md)
- [Teams without a pro-code background](pro-code/skills-and-support.md)
- [The pro-code shift](pro-code-shift.md)
- [Testing and validation](testing-validation.md) and [Tools and building blocks](tools-and-building-blocks.md) — where these checks sit in the wider test portfolio, and the catalogue entries for the tools named here.

## Related reading

- [Plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md)
- [Power Platform ALM testing and validation](testing-validation.md)
- [Test data, validation environments and quality gates](test-data-and-quality-gates.md)
