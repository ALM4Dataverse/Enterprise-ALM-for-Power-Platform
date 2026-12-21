---
description: "How to compose Power Platform delivery actions with loops and conditions: pipeline YAML, PAC CLI scripts and PowerShell cmdlets, with pros and cons."
---

# Composing delivery actions: YAML, PAC CLI and PowerShell

Simple delivery steps fit one task or one command. Real enterprise delivery quickly reaches steps with loops, conditions, data transforms, retries and target-specific branches: import three solutions in order only when a check passes, seed ten reference tables from filtered source, reconcile counts per business unit, publish a report only if every check succeeds.

There is no single best language for all of that. Power Platform delivery has three main building blocks, and most robust pipelines compose them rather than forcing every action into one. This chapter compares **pipeline YAML**, **scripts built on PAC CLI** and **PowerShell scripts using `Rnwood.Dataverse.Data.PowerShell`**, with their strengths, limits and the boundaries that keep automation readable and safe.

## Why composition matters

A pipeline that works only because one 300-line inline shell block hides every detail in a YAML string is hard to review, test and diagnose. A script that reimplements solution packing or approval logic duplicates what another layer already does. The useful question is not "YAML or scripts?" but **which layer should own this piece of logic**.

- **Orchestration** is about triggers, jobs, stages, conditions, dependencies, matrices, approvals, permissions, environment protection and selecting the right identity. It belongs in pipeline YAML.
- **Solution lifecycle** is about exporting, packing, unpacking, checking, importing and environment commands. Microsoft's PAC CLI owns those operations.
- **Dataverse object work** is about querying, transforming, batching and reconciling records, metadata, security or configuration. PowerShell cmdlets are a natural fit when the work needs real data access and structured logic.

![Three stacked layers: pipeline YAML for orchestration, PAC CLI scripts for solution lifecycle commands and PowerShell for Dataverse objects, with notes on each layer's role](assets/diagrams/automation-composition-layers.svg)

*Figure 1. Each layer has a distinct job. Lower layers are called by the layer above, not replaced by it.*

## Pipeline YAML: orchestration and control flow

Both Azure DevOps pipelines and GitHub Actions describe workflow structures as YAML. Azure DevOps has stages, jobs, steps, `condition`, `dependsOn`, template expressions and deployment jobs tied to environments. GitHub Actions has workflows, jobs, `needs`, `if`, matrix strategies, reusable workflows and environments with protection rules. Platform tasks and actions wrap common Power Platform commands, and you can invoke scripts from a step.

**Strengths**

- The stage and job graph is visible in source and in the platform UI.
- Approvals, environments, permissions, variables, secret masking, artefact handling and audit evidence are built into the platform.
- Conditions and matrices suit simple branching and parallel targets; reusable templates or workflows keep repeated structure consistent.
- Reviewers can see what a pipeline is allowed to do without reading a script.

**Trade-offs and limits**

- YAML expressions and schema are provider-specific. Azure DevOps conditions and GitHub expressions are different languages.
- Complex loops, JSON parsing, API pagination, large data transformations and multi-step error recovery become awkward or opaque inside YAML expressions.
- You cannot unit test a YAML expression locally; changes need a pipeline run to prove their effect.
- Long inline shell or PowerShell blocks in YAML are difficult to review, reuse and test. Pass values to reviewed script files instead, and be careful with interpolation so untrusted values do not become commands.

Use YAML for **when** something runs, **where** it deploys, **who** may approve it and **what identity** it uses. Keep detailed data and lifecycle logic in scripts called by YAML.

## PAC CLI scripts: solution lifecycle and environment commands

The Power Platform CLI (`pac`) is Microsoft's command-line interface for solution export, import, packing, unpacking, checking, version work, data operations, environment administration, Power Pages and code apps. It wraps tools such as SolutionPackager and the Configuration Migration Tool, and Microsoft provides Build Tools tasks and GitHub actions around the same operations. A script that calls `pac` is a thin, reviewable orchestration layer of its own.

**Strengths**

- Official commands cover the core solution lifecycle and common admin, data, pages and code operations.
- The same commands run on Azure DevOps and GitHub Actions, which makes custom logic portable across providers.
- Short shell or PowerShell wrappers can loop over solutions, choose options per environment and enforce exit codes.
- It keeps packaging and deployment consistent with Microsoft's tooling rather than reimplementing archive and metadata handling.

**Trade-offs and limits**

- PAC CLI exposes a command surface, not every Dataverse operation. Complex record updates, metadata transforms or assertions need PowerShell or the Web API.
- Command output and exit behaviour must be checked deliberately. A script should fail on a non-zero exit code instead of parsing prose loosely or continuing after an error.
- Some commands are preview, interactive or depend on a particular authentication mode. Pin the CLI version and test the commands you depend on against a non-production environment.
- Shell script syntax differs between bash on Linux runners and PowerShell on Windows runners. Choose one consistent scripting language for multi-step logic where possible.
- Never pass passwords or tokens as plain command arguments or log the expanded command line.

Use PAC CLI for solution packing, checking, import/export and supported admin operations. Wrap it in a reviewed script only where you need loops, per-solution conditions or simple error handling.

## PowerShell and Rnwood.Dataverse.Data.PowerShell

`Rnwood.Dataverse.Data.PowerShell` is the ALM4Dataverse project's open-source PowerShell module for working with Dataverse metadata, records, security and configuration. It is useful when a delivery step must inspect many objects, make decisions from their values and write structured results, or use operations that have no PAC CLI command.

**Strengths**

- PowerShell is a full scripting language with functions, loops, conditions, pipelines, structured objects and error handling.
- Cmdlets expose Dataverse operations as objects, making filtering, batching, comparison and reporting natural.
- Scripts can be stored in the repository, parameterised by environment and reviewed like application code.
- Pester suites and fake-based .NET tests can test helper logic, while a disposable environment verifies real Dataverse behaviour.

**Trade-offs and limits**

- The module and its dependencies must be pinned and installed on the runner; startup and module loading take time.
- PowerShell can perform broad writes quickly. A mistake in a loop or filter can affect many records, so use narrow queries, clear parameters, dry runs where supported and environment-scoped identities.
- Interactive prompts and `Write-Host` output can hang or mislead a pipeline. Use non-interactive authentication, structured errors, explicit exit codes and predictable output streams.
- Large operations hit Dataverse throttling, limits and timeouts. Batch requests, page records, retry transient failures and make operations idempotent.
- A long inline PowerShell block embedded in YAML is hard to review and reuse. Keep scripts in source files with clear parameters and tests rather than embedding long inline blocks in YAML.
- Not every platform operation has a cmdlet; fall back to the Web API or a supported tool rather than inventing unsupported calls.

Use PowerShell for Dataverse object loops, conditional queries, metadata transforms, reconciliation, reports and hook logic. It does not replace YAML gates or PAC CLI packaging.

## Compare the approaches

![Three-column comparison of Pipeline YAML, PAC CLI scripts and the PowerShell module, listing strengths, trade-offs and when to use each](assets/diagrams/automation-approach-pros-cons.svg)

*Figure 2. Choose each mechanism for its native strength. The trade-offs become risks only when a tool is forced outside its layer.*

| Approach | Best at | Weak at | Main safety concern |
| --- | --- | --- | --- |
| Pipeline YAML | Stages, conditions, matrices, approvals, permissions, environment selection | Complex loops, data transforms and local testing | Provider syntax, injection through interpolation and long inline scripts |
| PAC CLI scripts | Official solution lifecycle commands and supported admin operations | Operations outside the CLI surface; output parsing; previews | Command version, auth mode, exit-code handling and secret exposure |
| PowerShell module | Dataverse queries, records, metadata, transforms and reconciliation | Startup cost, broad write risk and batch limits | Pinned module, scoped identity, idempotency, throttling and tests |

## Choosing for loops and conditions

![Decision path routing stage and gate logic to pipeline YAML, official lifecycle commands to PAC CLI scripts and Dataverse loops or transforms to PowerShell](assets/diagrams/automation-decision-path.svg)

*Figure 3. Match the action to the layer that makes the loop, condition and failure visible.*

Use these rules of thumb:

1. **If the condition chooses a stage, job, environment or approval path, keep it in YAML.** Do not make every job the same generic bash script that decides everything internally; then the platform UI and approval model no longer show what is happening.
2. **If the loop runs sequential solution commands, use a reviewed wrapper script around PAC CLI.** Loop values belong in parameters or matrix data, not in copied YAML blocks per solution.
3. **If the condition depends on Dataverse data or metadata, use PowerShell with the module.** Fetch and filter objects, evaluate conditions in code and return a structured result or report to the pipeline.
4. **If the action is one platform task or action, use that task or action.** Custom scripts should not wrap what the platform already supports natively unless you need a specific control it does not provide.
5. **Prefer a native command or task.** A custom Web API loop is valid where needed, but handle authentication, permissions, pagination, throttling and retries explicitly.

## A worked composition

Consider a release that imports a base solution and an application solution, then reconciles seeded configuration rows. A clear composition might be:

![Composed release flow from YAML orchestration to a PAC CLI wrapper script, a PowerShell data script and verified target evidence](assets/diagrams/composed-delivery-flow.svg)

*Figure 4. YAML selects the target and gate, PAC CLI handles package lifecycle, PowerShell handles data work and non-zero exit codes fail the build.*

1. **YAML** selects the environment with a matrix or static stage, applies the environment approval and protection rules, sets job permissions and calls repository scripts with environment parameters. Secrets come from protected environment or variable-group stores, not literal parameters.
2. **`scripts/import-solutions.ps1` or a bash equivalent** calls `pac solution pack`, `pac solution check` and `pac solution import` in dependency order. It checks each exit code, fails fast and writes a short summary. If it retries, the retry is bounded and safe to repeat.
3. **`scripts/reconcile-data.ps1`** authenticates non-interactively, queries with a narrow filter, upserts records in bounded batches with natural keys, compares totals and writes a machine-readable report. It emits a non-zero exit code on an assertion failure.
4. **YAML** uploads the report as evidence and blocks promotion when a step fails. The next environment approval uses the retained report and build identity.

What matters is that the provider owns the gate, the script owns the loop, failures return a deliberate exit code and another person can test each part without reading a large YAML string.

## Keeping automation safe and testable

- **Store scripts in the repository and review them like code.** Add tests, clear parameters, comments on non-obvious control flow and code owners for privileged automation.
- **Pin executable dependencies.** Pin PAC CLI, PowerShell module versions, runner images, tasks and actions; record resolved versions in the dependency lock.
- **Be explicit about exit codes and errors.** Use `$ErrorActionPreference = 'Stop'`, `try/catch` and `exit 1` in PowerShell; use `set -euo pipefail` or explicit checks in bash. Do not rely on finding an error in a log later.
- **Separate output from secrets.** Write reports to files or JSON/CSV artefacts; keep tokens, connection strings and personal data out of console output, command arguments and artefacts.
- **Make loops idempotent and bounded.** Query only what you need, filter before batching, use natural keys for upserts, cap parallel workers and handle throttling with backoff.
- **Test with fakes and disposable targets.** Pester can drive PowerShell helpers; Fake4Dataverse helps test .NET code against an in-memory Dataverse service. Neither replaces a real smoke test of the script against a disposable environment.
- **Respect least privilege.** A script that updates configuration rows should use an identity scoped to that environment and those operations, not an administrator token shared with deployment.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse applies the same layered composition. Generated workflow and pipeline files hold orchestration - triggers, jobs, stages and conditions - while approvals, environment protection, permissions and secrets stay in Azure DevOps or GitHub. Declared build commands call pinned PAC CLI or project tools; optional deployment hooks and build commands are PowerShell scripts with pinned modules. Guided setup records test and build mappings and settings in `alm-config.psd1`; hooks and scripts stay in source control, and extra modules are declared in `scriptDependencies` and resolved into the dependency lock. It does not turn arbitrary inline YAML into tested logic. For more information see [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) and [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Keep stage, job and step conditions, matrices, reusable workflow calls and approvals in the platform YAML. Put loops, data work and error handling in reviewed script files stored in the repository; keep both provider paths simple and consistent.

```yaml
# GitHub Actions - matrix chooses the target, scripts own the detailed logic
permissions:
  contents: read
jobs:
  deploy:
    strategy:
      matrix:
        environment: [TEST]
    environment: ${{ matrix.environment }}
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pwsh ./scripts/import-solutions.ps1 -Environment ${{ matrix.environment }}
      - run: pwsh ./scripts/reconcile-data.ps1 -Environment ${{ matrix.environment }}
```

```yaml
# Azure DevOps - stage condition and scripts with explicit failure
stages:
  - stage: DeployTest
    condition: succeeded()
    jobs:
      - deployment: Deploy
        environment: TEST
        pool: { vmImage: windows-latest }
        strategy:
          runOnce:
            deploy:
              steps:
                - script: pwsh ./scripts/import-solutions.ps1 -Environment TEST
                - script: pwsh ./scripts/reconcile-data.ps1 -Environment TEST
```

Use Azure DevOps `condition`, `dependsOn`, deployment jobs and environment checks, or GitHub `needs`, `if`, matrices, reusable workflows and environment protection rules. In either provider, avoid giant inline shell blocks: pass values as parameters, escape expression inputs, fail on non-zero exit codes and publish reports as artefacts. Pin PAC CLI, the PowerShell module and actions or tasks. Test scripts with Pester where possible and against a disposable Dataverse environment, using the least-privilege identity each operation needs.

## References and implementation resources

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - lifecycle, admin, data and checker commands.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) - conditions, jobs, matrices, expressions and secrets.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - expression injection, permissions and runner security.
- [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/) - the ALM4Dataverse PowerShell module for Dataverse operations; pin the version you use.
- [Pester](https://pester.dev/) and [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) - PowerShell test framework and in-memory Dataverse fake for testable helpers.
- [Dependencies and pinning](dependencies-and-pinning.md), [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and [tools and building blocks](tools-and-building-blocks.md) - pinning, hooks and the building-block catalogue.

## Related reading

- [Delivery pipeline](delivery-pipeline.md)
- [Build process](build-process.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Dependencies and pinning](dependencies-and-pinning.md)
- [Testing and validation](testing-validation.md)
- [Data migration and reconciliation](data-migration-and-reconciliation.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Release supply chain security](release-supply-chain.md)
- [Glossary](glossary.md)
