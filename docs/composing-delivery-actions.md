---
description: "How to compose Power Platform delivery actions for loops and conditions using pipeline YAML, PPBT tasks and PAC CLI, and PowerShell, with pros and cons."
---

# Composing delivery actions: YAML, PAC CLI and PowerShell

A release rarely needs a solution imported blindly into every environment. Usually it must first inspect what is installed in the target, compare that with the package, then install, update, upgrade, skip or refuse. That task - **determining existing solution state and importing or upgrading depending on it** - shows where YAML, Microsoft's lower-level automation pieces and PowerShell fit.

Three building blocks matter: **pipeline YAML** for orchestration, **Power Platform Build Tools (PPBT) tasks and PAC CLI** for lower-level solution and environment operations, and **PowerShell scripts**, often using `Rnwood.Dataverse.Data.PowerShell`, for state-aware decisions and Dataverse work. Robust pipelines compose them. Ask not "YAML or scripts?" but **which layer should own this logic**.

## The state-aware deployment problem

Consider a managed package named `ContosoService`, version `2.4.1.0`, built once and promoted from test to production. Suppose the previous version contains a column you're retiring. An update will leave it behind. Here's the policy I'd give the script, after checking for pending operations:

- **Not installed**: regular import to create the managed solution.
- **Older installed version**: update to keep omitted components, or stage an upgrade, migrate data and apply it to remove them.
- **Same version**: verify the content identity before skipping the import. Refuse conflicting content.
- **Newer version**: fail rather than downgrade or overwrite newer work.
- **Unmanaged solution of the same name**: fail unless a reviewed cleanup or conversion step belongs to the release.

That is a policy decision from live target state, package metadata and ownership rules; [Install, update, or upgrade?](artifacts/solutions-and-packages.md#install-update-or-upgrade) covers the cases. Listing solutions and importing packages are only operations. Joining them into one safe decision is the hard part.

## Three layers for the same job

- **Orchestration** belongs in pipeline YAML: triggers, stages, jobs, environments, approvals, permissions, identity and choosing the target.
- **One-shot solution lifecycle operations** belong to PPBT tasks and PAC CLI: listing solutions, packing, unpacking, checking, exporting, importing and version work. They are lower-level pieces.
- **State-aware decisions and Dataverse object work** belong in a script, usually PowerShell. `Rnwood.Dataverse.Data.PowerShell` wraps common solution reads, imports and staged upgrades into cmdlets, so the script does not rebuild Dataverse plumbing from raw Web API calls.

![Three stacked layers: YAML for orchestration, PPBT tasks and PAC CLI as lower-level solution operations, and PowerShell wrapping state-aware actions](assets/diagrams/automation-composition-layers.svg)

*Figure 1. Each layer has a distinct job. Lower layers supply mechanics; the script joins them into a decision.*

## Pipeline YAML: orchestration and control flow

Both Azure DevOps and GitHub Actions describe workflows as YAML. Azure DevOps has stages, jobs, steps, `condition`, `dependsOn`, deployment jobs and environment checks; GitHub Actions has workflows, jobs, steps, `needs`, `if`, matrices, reusable workflows and environments with protection rules. PPBT tasks and Microsoft's Power Platform actions wrap commands and can call scripts.

Use the job graph to show where approval sits and which jobs can run together. If you're comparing four-part versions or examining a pending upgrade inside a YAML expression, move that work into a testable script.

## PPBT tasks and PAC CLI: lower-level pieces

Power Platform Build Tools provides Azure DevOps tasks for common operations; Microsoft publishes equivalent GitHub Actions. The Power Platform CLI (`pac`) provides the same class of operations. Commands cover exporting, packing, unpacking, checking, importing and version work, plus PAC CLI solution list, admin, data, Pages and code commands.

Use these tools for the operation. Keep the decision in one place: a task can't tell whether a missing column is a mistake. Pin the tool, test its output format and keep secrets out of command arguments.

## PowerShell and Rnwood.Dataverse.Data.PowerShell

PowerShell scripts can call `pac` and join commands. They add loops, conditions, structured objects, error handling and reports without parsing everything from console text. `Rnwood.Dataverse.Data.PowerShell` wraps solution mechanics in cmdlets:

- `Get-DataverseSolution` returns installed solutions as objects, with filters for name and managed state.
- `Get-DataverseSolutionFile` reads package metadata - name, version, publisher and managed state - without connecting.
- `Import-DataverseSolution` imports with documented intelligent behaviour: regular import when missing or unmanaged, stage-and-upgrade when managed exists. `-Mode` forces `NoUpgrade`, `StageAndUpgrade` or `HoldingSolution`.
- `Invoke-DataverseSolutionUpgrade` completes a staged upgrade by deleting the old solution and promoting the holding solution once data migration steps have run.

That wrapping matters: one script calls cmdlets and checks results instead of threading list output, comparison, import and promotion across YAML steps. You still own policy: skip same versions, refuse downgrades, block unexpected unmanaged solutions, check publishers, resolve pending upgrades, order data migration and write evidence. The module handles mechanics; the script owns your rules.

Test the decision with Pester and the operation in a disposable environment. Pin the module, scope the identity and use non-interactive authentication. Stop on errors, check native exit codes, page large queries and record which writes completed before retrying.

## Compare the approaches

![Three-column comparison of pipeline YAML, PPBT tasks and PAC CLI, and the PowerShell module listing strengths, trade-offs and when to use each](assets/diagrams/automation-approach-pros-cons.svg)

*Figure 2. Choose each mechanism for its native strength. The trade-offs become risks only when a tool is forced outside its layer.*

## Choosing which layer owns the logic

![Decision path routing orchestration and gates to pipeline YAML, one-shot lifecycle operations to PPBT tasks or PAC CLI, and state comparisons to a PowerShell script with the module](assets/diagrams/automation-decision-path.svg)

*Figure 3. Match each piece of the job to the layer that keeps it visible and testable.*

1. **If the condition chooses a stage, job, environment or approval path, keep it in YAML.** Do not hide every decision in one generic script; the platform UI and approval model would no longer show what is happening.
2. **If the action is one supported task, command or cmdlet, use it.** Do not wrap what Microsoft already provides unless you need a control it lacks.
3. **If the condition depends on live data or package metadata, use a script with the PowerShell module.** Fetch and compare objects, evaluate policy in code and return a structured result or report.
4. **If the work is a sequence with loops, conditions and error recovery, put it in one reviewed script.**

## When to move a block into a script

State-aware delivery is where YAML and PowerShell interleave. A first attempt often looks like this: YAML lists solutions; inline PowerShell parses output into variables; a YAML condition selects import or upgrade; another inline script checks results; another condition promotes; a final script reconciles data. Each piece looks reasonable; together they form a mess. The decision is split across files, steps and expression syntax, cannot be tested locally, and a policy change touches several places. Errors halfway leave state unclear.

![Side-by-side comparison of a tangled pipeline alternating YAML steps, inline PowerShell, conditions and output variables with one reviewed PowerShell script that owns state check, decision, data migration, verification and report](assets/diagrams/automation-script-boundary.svg)

*Figure 4. Inline snippets make the decision invisible; one script makes it testable and reviewable.*

Move the whole block into one script when:

- YAML needs live target state to choose an action, or a condition parses command output.
- The same decision drives more than one command, loop or failure path across steps.
- More than one or two inline script steps handle branches of the same decision.
- Changing how state maps to install, upgrade, skip or fail means editing several YAML sections.

Keep native gates in YAML: environment approvals, deployment jobs, protected branches, permissions and identity stay with Azure DevOps or GitHub. YAML reads like a release runbook: choose the target, prove identity, call the script, retain evidence. The script answers: what is the current state, what should happen, did it succeed and what is the evidence?

## A worked state-aware release

![Flow from YAML orchestration to target state check, script decision and verified evidence with a retained report](assets/diagrams/composed-delivery-flow.svg)

*Figure 5. YAML selects the target and gate; one script decides, acts, verifies and reports. Non-zero exit blocks promotion.*

A clear composition for the `ContosoService` package:

1. **YAML** selects the target with a matrix or static stage, applies environment approval and protection rules, sets job permissions and calls `scripts/Deploy-DataverseSolution.ps1` with environment, package path, expected version and connection details from protected configuration.
2. **The script** authenticates non-interactively, reads package metadata (`Get-DataverseSolutionFile` or the build manifest) and target state (`Get-DataverseSolution`), checks publisher and managed expectations, and resolves any pending upgrade.
3. **The script decides** from version and state: missing means regular import; older means update or staged upgrade, data migration or reconciliation, then promotion with `Invoke-DataverseSolutionUpgrade`; same version means verify and skip; newer or unexpected unmanaged means fail with no writes. `Import-DataverseSolution` mode selects mechanics; explicit policy owns the choice.
4. **The script verifies** final version and state, and writes a JSON report: action, before and after versions, checks, duration and no secrets. It exits non-zero on any failed assertion.
5. **YAML** uploads the report as evidence and blocks promotion on failure. Later environments use the retained report and build identity.

YAML owns the gate, the script owns the decision and failure path, the module owns Dataverse mechanics, and someone can test each part without reading a large YAML string.

## Keeping automation safe and testable

- **Store scripts in the repository and review them like code.** Add tests, clear parameters and code owners for privileged automation.
- **Pin executable dependencies.** Pin PAC CLI, PowerShell module versions, runner images, tasks and actions in the dependency lock.
- **Fail explicitly.** Use `$ErrorActionPreference = 'Stop'`, `try/catch` and `exit 1` in PowerShell; use `set -euo pipefail` or explicit checks in bash.
- **Keep secrets and personal data out of arguments, logs and artefacts.** Write reports to JSON or CSV files.
- **Make checks and loops idempotent and bounded.** Use narrow queries, batching, natural keys and backoff.
- **Test with fakes and disposable targets.** Use Pester, Fake4Dataverse and a disposable environment, and scope each identity to its environment and operations.

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse keeps this composition. Generated Azure DevOps or GitHub workflow and pipeline files own triggers, stages, dependency order and conditions, while approvals, environment protection, permissions and secrets stay on each platform. Guided setup records test and build mappings and target settings in `alm-config.psd1`. Declared build commands call pinned PAC CLI or project tools; optional deployment hooks and build commands are PowerShell scripts with dependencies declared in `scriptDependencies` and resolved into the dependency lock. For decisions that depend on live target state, keep the check, decision and verification together in one reviewed hook or script. For more information see [writing hooks](https://alm4dataverse.github.io/stable/usage/writing-hooks/) and [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Pass a verified package path and target to one versioned script. In Azure DevOps, call it from a `pwsh` step in a deployment job. In GitHub Actions, use `shell: pwsh` in the protected job. This step assumes the selected release has been verified and extracted under `release`, the tooling installed and authentication established. The script is application code.

```yaml
# GitHub Actions step
- shell: pwsh
  env:
    TARGET: ${{ vars.DATAVERSE_URL }}
  run: |
    if (-not $env:TARGET) { throw 'Missing deployment target' }
    ./release/Deploy-DataverseSolution.ps1 -Environment $env:TARGET -ArtifactPath ./release/ContosoService.zip
```

Have the script verify the connected environment before writing. Use Pester to test the branches for a missing solution, same version with conflicting content, pending upgrade and newer target. Publish its decision report on failure as well as success. Keep production authorisation outside the script.

## References and implementation resources

- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) and [CLI solution command group](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) - lower-level list, lifecycle, admin, data and checker commands.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools), [Build tool tasks](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) - platform tasks, actions and inputs.
- [Dataverse PowerShell solution management](https://alm4dataverse.github.io/powershell/v4.1.1/core-concepts/solution-management/) and [Rnwood.Dataverse.Data.PowerShell](https://alm4dataverse.github.io/powershell/v4.1.1/) - solution reads, imports, staged upgrades and cmdlet reference; pin the version you use.
- [Azure Pipelines YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) - conditions, jobs, matrices, expressions and secrets.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Secure your Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) - expression injection, permissions and runner security.
- [Pester](https://pester.dev/) and [Fake4Dataverse](https://alm4dataverse.github.io/fake4dataverse/) - PowerShell test framework and in-memory Dataverse fake for testable helpers.
- [Dependencies and pinning](dependencies-and-pinning.md), [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md) and [tools and building blocks](tools-and-building-blocks.md) - pinning, hooks and the building-block catalogue.

## Related reading

- [Solutions and packages in ALM](artifacts/solutions-and-packages.md)
- [Deployment hooks and scripts in ALM](artifacts/deployment-hooks-scripts.md)
- [Power Platform ALM testing and validation](testing-validation.md)
