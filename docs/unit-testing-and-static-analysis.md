---
description: "Catch Dataverse plug-in and client mistakes before they reach an environment, using fake-based unit tests, compile-time analysers and Solution Checker."
---

# Tests and analysis for code

Some defects are cheapest to catch before the code leaves a developer machine: a plug-in that sets a field it should not, a client that retrieves every column on every call, a connection string with a secret in it. Deployment validation cannot find those quickly, because by the time a package reaches a validation environment you have paid for a build, an import and a round trip.

None of it replaces integration testing against real Dataverse. It buys a cheap answer to a narrow question — does this code do what the test says, and does it avoid the mistakes we can predict? — on every change, instead of discovering the same mistake in a shared validation environment.

## Why code-level checks earn their keep

A pull request gate only works if it tells the truth quickly. Environment-bound checks are essential, but they are slow, they contend for shared targets, and their failures are hard to read: was it the code, the target's data, a hook, or someone else's concurrent import?

Code-level checks run in the build agent with no Dataverse connection. A failure points at the change that caused it, and the developer who can fix it is usually already looking at the pull request.

That speed changes what you can afford to check. A twenty-minute check that depends on a shared environment gets run nightly, and its results are read late. A one-minute check runs on every commit, and failures are fixed the same day. The expensive environment tests stay for the questions only a real Dataverse can answer: security roles, query behaviour, throttling, plug-in registration and the actual import and upgrade path.

## Test doubles for Dataverse code

Dataverse ships no test framework for server-side code. Microsoft's guidance points to community frameworks that fake the Organization service, so .NET tests can exercise a plug-in, custom workflow activity or client without a connection.

The point of a test double is independence. A stub returns canned answers. A fake implements a simplified working version of the dependency. A mock also verifies the interactions your code made. For Dataverse work you want the second kind: a fake Organization service that stores records and evaluates queries, because your plug-in's behaviour depends on what the service returns.

Whatever you choose, the double must be hermetic. No network, no live environment, no shared state that another suite can change mid-run, no ordering against other tests. If a unit test needs a real organisation to behave, it is an integration test with extra steps, and it has lost the speed that justified it.

You have two realistic choices for the fake:

- **Fake4Dataverse** is the ALM4Dataverse project's own fake. It implements the Organization service in memory — records, queries, pipeline hooks, roles — and can export metadata from a development environment into XML fixtures your tests load. The fake's shape then tracks a real environment without copying production data. Prefer its strict preset in CI: a double that silently answers whatever you ask flatters your code, while one that fails on unhandled requests tells you what your code assumes.
- **FakeXrmEasy** is the longer-established community option. It also mocks the server-side APIs for fast unit tests, and Microsoft does not support it either. If your team already has tests on it, the question is maintenance and coverage, not a forced migration.

Pick by evidence: which requests and messages your code uses, how completely each fake handles them, how it deals with the metadata your code depends on, and whether the project is actively maintained. Fake4Dataverse's handler coverage and adapters are catalogued in its [documentation](https://alm4dataverse.github.io/fake4dataverse/); check them against the requests your code makes before adopting it.

A good test in this style is dull on purpose:

1. **Arrange** with fixture metadata and seeded records. Generate the metadata fixture from a development environment, commit it like code, and regenerate it when the schema changes. Never seed from production data.
2. **Act** through the real code path. Register the actual plug-in step against the fake context, or call the client code with the fake service, and let the pipeline hooks run.
3. **Assert** on outcomes you can observe without a server: records created or updated, exceptions thrown, and the fake's operation log, which reads like a transcript of what your code tried to do.

> [!WARNING]
> **A passing fake test proves your logic, not Dataverse.** A fake cannot prove that a security role permits the operation, that a query performs acceptably, that the service honours its limits under load, or that a message behaves exactly as the real service does. Pair fast fake-based tests in every pull request with fewer integration tests against a real validation environment, as [Testing](testing-validation.md) describes.

Suppose a plug-in refuses to approve a supplier without payment terms. The fake returns a supplier and the unit test sees the refusal. That test still passes if the step was registered on the wrong message or its filtering attributes exclude the change. Deploy the package, try to approve an existing supplier using the intended role and check it's refused. Keep both tests: they catch different faults.

## Static analysis: source rules and package rules

Static analysis comes in two flavours for Dataverse code, and they catch different things.

**Compile-time analysers** inspect your source while it builds. The ALM4Dataverse project's `ALM4Dataverse.DataverseAnalyzers` Roslyn package covers Dataverse plug-ins, custom workflow activities and .NET clients, and the `@alm4dataverse/dataverse-analyzers` ESLint preset covers JavaScript and TypeScript projects. They target mistakes that keep recurring in delivery; secrets in connection strings and plug-ins that store state between calls are the two worth promoting to errors first.

A rule is a codified incident: bought once and enforced on every change. The full rule list lives with the product documentation. Check the current package version, rule names and documented preview status before wiring an analyser into a build as a blocking gate.

**Solution Checker** inspects the packed solution instead of your source. It runs Microsoft's best-practice rules over web resources, plug-in registrations, flows, workflow activities and Power Fx. Because it sees the package, it catches registration and component problems that source analysis never sees.

| Check | Sees | Catches well | Misses |
| --- | --- | --- | --- |
| Roslyn analysers | Your source, during build | Known code patterns: secrets, statelessness, retrieval habits, depth and registration hygiene in code | Anything only visible in the packaged solution; runtime behaviour |
| Solution Checker | The packed solution | Component and registration best practice, deprecated patterns, package-level findings | Your code's logic; whether behaviour is correct |
| Unit tests with a fake | Your code's behaviour against simulated Dataverse | Business logic, field handling, exception paths, pipeline interaction as you modelled it | Real security, real query semantics, throttling, import behaviour |
| Deployment validation | The artefact in a real environment | Import and upgrade success, hook behaviour, target settings resolution | Whether users can complete their work |

Suppressions deserve the same review discipline as the code. A justified suppression states why the rule does not apply. A blanket suppression file is a quiet way of turning the gate off. When a rule produces false positives often enough that everyone suppresses it, fix the rule configuration or drop the rule. A gate people route around teaches them to route around gates.

## Keeping the gate fast and honest

Order checks by cost and run the cheap ones everywhere. Analysers run during the build you were doing anyway. Fake-based unit tests should finish in seconds to a few minutes. If they creep up, look for tests that quietly depend on real environments, sleeps, or fixtures that rebuild the world per test.

Treat fixtures as part of the change. When a table gains a column your code reads, the metadata fixture, the fake's handling and the test belong in the same pull request. If they drift, tests start passing against a Dataverse that does not exist — the expensive version of a false green.

Resist promoting every rule to an error on day one. Start with the small set that prevents your recurring incidents, watch the warnings for a release or two, then tighten. A gate that blocks merges for noise will be bypassed within a month. A gate that blocks only real defects becomes the thing developers run locally before they push.

![Four code checks - static analyzers, Solution Checker, unit tests with test doubles and deployment or integration tests - comparing what each sees, catches well and misses](assets/diagrams/code-check-coverage.svg)

*Figure 1. Code-level checks are complementary: source analysis, package analysis, fake-based unit tests and real-environment tests see different layers of the problem.*

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Add the recommended analysers](https://alm4dataverse.github.io/stable/setup/static-analysis/). BUILD checks that they're configured. Your build command has to run them and fail when they do.

## References and implementation resources

- [Testing tools for server-side development](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/testing-tools-server) — Microsoft's guidance on unit testing server-side code and community test-double frameworks.
- [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) — the in-memory `IOrganizationService` fake from the ALM4Dataverse project: handler coverage, metadata fixtures, presets and adapters.
- [Dataverse analyzers](https://alm4dataverse.github.io/dataverse-analyzers/stable/) — Roslyn rules for plug-ins, custom workflow activities and clients, with per-rule guidance and severities.

## Related reading

- [Testing](testing-validation.md): the checks that need a real environment.
- [Code components](components/code-components.md): package what you've tested.
- [AI agents in delivery](ai-agents-in-delivery.md#review-what-the-agent-changed): why these checks matter more now.
