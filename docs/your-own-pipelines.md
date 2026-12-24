---
description: "What it takes to build your own Power Platform delivery pipelines on Azure DevOps or GitHub: the parts to write, working snippets, tools and tests."
---

# Building your own pipelines

You can build all of this yourself. Plenty of good teams do. What catches people out is the size of the job: importing a solution is one command, and everything around it is yours.

Good reasons include compliance or approval semantics Azure DevOps or GitHub supports but the framework doesn't model, integration with an established engineering or change process, unusual data or infrastructure needs beyond built-in hooks, or a tenant, cloud or platform boundary outside ALM4Dataverse's tested scope.

## What you're taking on

To match what the rest of this guide describes, you'll write and maintain:

- a mapping from branches to environments that refuses anything it doesn't recognise;
- a build that packs once, numbers the result and records what went into it;
- dependency ordering across solutions;
- settings, connections, process owners and security assignments for each target;
- configuration data, migrations and hooks that survive being run twice;
- evidence: what was approved, what ran and what it changed;
- upgrades to all of it, in every repository that uses it.

Put it in [one shared, versioned repository](scaling-across-repositories.md) from the start. Budget for it as a product with an owner, not as a task somebody finished.

## Put each decision in the right layer

Consider a managed package named `ContosoSuppliers`, version `1.5.0.0`, built once and promoted from test to production. Suppose the previous version contains a column you're retiring. An update will leave it behind. Here's the policy I'd give the script, after checking for pending operations:

- **Not installed**: regular import to create the managed solution.
- **Older installed version**: update to keep omitted components, or stage an upgrade, migrate data and apply it to remove them.
- **Same version**: verify the content identity before skipping the import. Refuse conflicting content.
- **Newer version**: fail rather than downgrade or overwrite newer work.
- **Unmanaged solution of the same name**: fail unless a reviewed cleanup or conversion step belongs to the release.

That is a policy decision from live target state, package metadata and ownership rules; [Install, update, or upgrade?](solutions.md#install-update-or-upgrade) covers the cases. Listing solutions and importing packages are only operations. Joining them into one safe decision is the hard part.

![Three stacked layers: YAML for orchestration, PPBT tasks and PAC CLI as lower-level solution operations, and PowerShell wrapping state-aware actions](assets/diagrams/automation-composition-layers.svg)

*Figure 1. Each layer has a distinct job. Lower layers supply mechanics; the script joins them into a decision.*

1. **If the condition chooses a stage, job, environment or approval path, keep it in YAML.** Do not hide every decision in one generic script; the platform UI and approval model would no longer show what is happening.
2. **If the action is one supported task, command or cmdlet, use it.** Do not wrap what Microsoft already provides unless you need a control it lacks.
3. **If the condition depends on live data or package metadata, use a script with the PowerShell module.** Fetch and compare objects, evaluate policy in code and return a structured result or report.
4. **If the work is a sequence with loops, conditions and error recovery, put it in one reviewed script.**

### When to move a block into a script

![Side-by-side comparison of a tangled pipeline alternating YAML steps, inline PowerShell, conditions and output variables with one reviewed PowerShell script that owns state check, decision, data migration, verification and report](assets/diagrams/automation-script-boundary.svg)

*Figure 2. Inline snippets make the decision invisible; one script makes it testable and reviewable.*

- YAML needs live target state to choose an action, or a condition parses command output.
- The same decision drives more than one command, loop or failure path across steps.
- More than one or two inline script steps handle branches of the same decision.
- Changing how state maps to install, upgrade, skip or fail means editing several YAML sections.

Keep native gates in YAML: environment approvals, deployment jobs, protected branches, permissions and identity stay with Azure DevOps or GitHub. YAML reads like a release runbook: choose the target, prove identity, call the script, retain evidence. The script answers: what is the current state, what should happen, did it succeed and what is the evidence?

## A worked release

1. **YAML** selects the target with a matrix or static stage, applies environment approval and protection rules, sets job permissions and calls `scripts/Deploy-DataverseSolution.ps1` with environment, package path, expected version and connection details from protected configuration.
2. **The script** authenticates non-interactively, reads package metadata (`Get-DataverseSolutionFile` or the build manifest) and target state (`Get-DataverseSolution`), checks publisher and managed expectations, and resolves any pending upgrade.
3. **The script decides** from version and state: missing means regular import; older means update or staged upgrade, data migration or reconciliation, then promotion with `Invoke-DataverseSolutionUpgrade`; same version means verify and skip; newer or unexpected unmanaged means fail with no writes. `Import-DataverseSolution` mode selects mechanics; explicit policy owns the choice.
4. **The script verifies** final version and state, and writes a JSON report: action, before and after versions, checks, duration and no secrets. It exits non-zero on any failed assertion.
5. **YAML** uploads the report as evidence and blocks promotion on failure. Later environments use the retained report and build identity.

## Snippets worth starting from

Replace names, IDs and `<full-commit-sha>` placeholders with your own reviewed values.

### Pack once and record what you packed

```yaml
# GitHub Actions step; run from the repository root
- shell: pwsh
  run: |
    New-Item -ItemType Directory -Force -Path ./out
    pac solution pack --folder ./solutions/ContosoSuppliers --zipfile ./out/ContosoSuppliers.zip --packagetype Managed
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Get-FileHash ./out/ContosoSuppliers.zip -Algorithm SHA256
```

The same PowerShell works in an Azure DevOps `pwsh` step, or use `PowerPlatformPackSolution@2`. Check that every mapped assembly is really in the ZIP before you publish it.

### Download the build that was approved

Never download "latest". On Azure DevOps, `approvedRunId` comes from a protected earlier check:

```yaml
- task: DownloadPipelineArtifact@2
  inputs:
    buildType: specific
    project: '$(System.TeamProjectId)'
    definition: '42'
    buildVersionToDownload: specific
    pipelineId: '$(approvedRunId)'
    artifactName: release
    targetPath: '$(Pipeline.Workspace)/release'
```

On GitHub, check the ID before you use it, because an empty input falls back to the current run:

```yaml
- shell: pwsh
  run: |
    if ($env:APPROVED_RUN_ID -notmatch '^[1-9][0-9]*$') {
      throw 'Missing or invalid approved run ID'
    }
- uses: actions/download-artifact@<full-commit-sha>
  with:
    name: release
    path: release
    run-id: ${{ env.APPROVED_RUN_ID }}
    github-token: ${{ github.token }}
```

### Put approval before the deployment

Configure reviewers on the environment in Azure DevOps or GitHub. Naming an environment in YAML doesn't create the rule.

```yaml
- stage: DeployProd
  dependsOn: DeployTest
  jobs:
  - deployment: Promote
    environment: PROD
    strategy:
      runOnce:
        deploy:
          steps:
          - template: steps/promote-approved-build.yml
```

In GitHub Actions, use `needs: deploy-test` and `environment: PROD` on the production job.

### Bind connections at import

```yaml
# GitHub Actions — bind references to the target's pre-created connection
- uses: microsoft/powerplatform-actions/import-solution@<full-commit-sha>
  with:
    environment-url: ${{ vars.DATAVERSE_URL }}
    app-id: ${{ vars.POWERPLATFORM_CLIENT_ID }}
    tenant-id: ${{ vars.POWERPLATFORM_TENANT_ID }}
    client-secret: ${{ secrets.POWERPLATFORM_CLIENT_SECRET }}
    solution-file: ./release/ContosoCore.zip
    use-deployment-settings-file: true
    deployment-settings-file: ./deployment-settings/prod.json
```

```yaml
# Azure DevOps — same binding via the import task
- task: PowerPlatformImportSolution@2
  inputs:
    authenticationType: PowerPlatformSPN
    PowerPlatformSPN: 'PowerPlatform-PROD'
    SolutionInputFile: '$(Pipeline.Workspace)/release/ContosoCore.zip'
    UseDeploymentSettingsFile: true
    DeploymentSettingsFile: '$(Pipeline.Workspace)/deployment-settings/prod.json'
```

The connection has to exist already and be shared with the process owner. No YAML does that part.

### Keep evidence when a check fails

```yaml
- uses: actions/upload-artifact@<full-commit-sha>
  if: ${{ !cancelled() }}
  with:
    name: checks-${{ github.run_id }}-${{ github.run_attempt }}
    path: reports/sanitised/
    if-no-files-found: error
```

In Azure DevOps, use `condition: succeededOrFailed()` on the publishing step. A failed check must still fail the job.

### Share it between repositories

```yaml
jobs:
  build:
    permissions:
      contents: read
    uses: contoso/shared-alm/.github/workflows/build.yml@<full-commit-sha>
    with:
      solution: ContosoSuppliers
```

In Azure DevOps, declare the shared repository under `resources.repositories` and use `extends`.

## Prove your pipeline works

A pipeline that has only ever succeeded hasn't been tested. Break it on purpose, somewhere disposable:

| Try this | What should happen |
| --- | --- |
| Approve one build, then swap the candidate for another | The old approval doesn't cover it |
| Ask for an old build when a newer one has succeeded | You get the old one, or the deployment stops |
| Let the artefact expire | Promotion stops rather than rebuilding |
| Swap two service connections | The deployment notices it's talking to the wrong environment |
| Deploy from an unprotected branch | It never reaches the production credential |
| Kill the runner in the middle of an import | A second run refuses to start while the first is still active |
| Change a component by hand in the target | You find out before the deployment overwrites it |
| Leave an old plug-in in the source tree | The build fails because the packed copy doesn't match |
| Run the same deployment twice | Nothing is duplicated |

Some things you can't automate, whatever you build: OAuth consent, sharing connections, licences and most portal-only settings. Put a named person in the runbook and make the next stage wait for them.

## Tools you'll probably use

| Tool | What it's for | Watch out for |
| --- | --- | --- |
| [Power Platform CLI](https://learn.microsoft.com/power-platform/developer/cli/introduction) (`pac`) | Scripted solution, data and Pages operations on either platform | Preview commands change; pin the version |
| [Power Platform Build Tools](https://learn.microsoft.com/power-platform/alm/devops-build-tools) | The same operations as Azure DevOps tasks | A task reference like `@2` pins the major version only |
| [GitHub Actions for Power Platform](https://learn.microsoft.com/power-platform/alm/devops-github-actions) | The same operations on GitHub | Client-secret authentication; pin to a full commit SHA |
| [Rnwood.Dataverse.Data.PowerShell](https://github.com/ALM4Dataverse/Rnwood.Dataverse.Data.PowerShell) | State-aware solution and data work in scripts. I maintain it. | Pin it, and review scripts as application code |
| [Pester](https://pester.dev/) | Testing the PowerShell you've just written | Pair it with runs against a real environment |

Microsoft has deprecated the ALM Accelerator for Power Platform. Don't start anything new on it.

## References and implementation resources

- [Dataverse PowerShell solution management](https://alm4dataverse.github.io/powershell/v4.1.1/core-concepts/solution-management/) - solution reads, imports, staged upgrades and cmdlet reference; pin the version you use.
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) - expression injection, permissions and runner security.

## Related reading

- [Approaches compared](approach-comparison.md): check that you need to do this.
- [Approvals and promotion](approvals-and-promotion.md): what the gates are for.
- [Dependencies and the supply chain](release-supply-chain.md): protect the thing you've built.
