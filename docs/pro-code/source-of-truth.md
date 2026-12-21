---
description: "Why competing editable sources cause drift when makers, developers and agents work together, and how teams choose one authoritative source per component."
---

# Who is the source of truth when code and makers both edit?

When an application was built only in a visual designer, there was one obvious place to change it. Add Git, code projects, solution files, local agent definitions and generated build output, and the same application can suddenly have several places that look editable. None of them is automatically authoritative.

That is the source of truth problem. It is less about which tool is best and more about agreeing where the intended state of each component lives, who may change it there, and how everything else is produced from it.

## The short version

- Having several authoring tools is fine. Having two independent copies of the same component is not.
- Choose one authoritative source for each solution, app, agent definition, asset or hook, and make the other views derived or clearly out of scope.
- Text-based source such as YAML or XML is only helpful when reviewers can tell which copy is canonical and generated files are clearly machine-managed.
- Every authoritative source needs one route to production. If production can be changed through two routes, drift and overwrite risk follow.

## Why competing sources cause trouble

An application repository might contain unpacked solution source, a code-first app project, web resources, deployment hooks, data definitions and configuration. At the same time, a maker may edit a flow or agent in the portal, a developer may use a coding agent to change local files, and a pipeline may write generated output back into the repository or into an environment.

Each surface is legitimate for some work. Trouble starts when a component can be changed in more than one of them without a hand-off or a single authority. That produces familiar symptoms: a change made in the portal disappears on the next export; a local definition file drifts from the cloud agent; a generated patch is overwritten by a later build; a review approves one file while a deployed component carries another version.

![Competing editable surfaces pointing at the same application: maker portal, Git repository, local agent definitions and generated build output, with drift and conflict paths highlighted](../assets/diagrams/competing-sources.svg)

*Figure 1. Competing editable surfaces for one application. The risk is not that editable tools exist, but that more than one surface can claim to be the real state.*

The technical chapters cover the concrete examples. [Repository structure](../repository-structure.md) and [solutions and packages](../artifacts/solutions-and-packages.md) explain unpacked solution source and formats. [Copilot Studio environments, solutions and source control](../copilot-studio-environments-and-source-control.md) covers cloud agent editing versus local definition files. [Power Apps Code Apps](../artifacts/code-apps.md) covers code-first app projects and build output. [Data, assets and hooks](../data-assets-hooks.md) covers non-solution content that must travel with a release.

## Choose one authority per component

The decision is easier when it is made per component rather than for the whole platform at once. Ask four questions:

1. **Where is this component authored?** If the maker portal is the productive authoring surface, that can be fine, provided changes reach the authoritative repository through a controlled export or pull request.
2. **Which copy is the source that the build reads?** Name it explicitly. A local agent-definition file, a solution source folder, a code project or a portal export is the candidate; the others are views, working drafts or generated output.
3. **What is generated, and from what?** Mark generated files and build output as machine-managed so reviewers know not to hand-edit them. Keep target values and secrets out of the authoritative source and supply them at deployment.
4. **Who reviews changes, and what route do they take to production?** One source and one release route. A parallel manual route is an exception with an owner and an exit, not a silent second path.

![Decision path for choosing one authoritative source per component, from authoring surface through generated output to reviewed source and one deployment route](../assets/diagrams/source-authority-decision.svg)

*Figure 2. Pick one authoritative source per component. Generated files are machine-managed, target values live with the environment, and reviewed changes travel through one release route.*

Text-based source formats help this work because they produce readable diffs. YAML is used by native Dataverse Git integration and some current authoring tools; the classic XML layout remains common. The format only helps when it is the canonical source, not a second export. [Repository structure](../repository-structure.md) explains the source formats and their trade-offs, and notes where ALM4Dataverse support for YAML source and solution map files is preview or still developing.

## What happens when a maker and an agent edit at once

A common failure is easy to picture. A maker changes a shared flow or form directly in a development portal. In parallel, a coding agent opens a pull request that changes the same component in Git. The pull request passes review because its diff looks reasonable. Then export or import runs, and one change overwrites or conflicts with the other. Nobody knows which version is in source, and the next environment gets whichever one won.

![Sequence showing a maker editing a portal, an agent opening a change in Git, the two versions conflicting or drifting, and the team resolving into one reviewed source and deployment path](../assets/diagrams/source-conflict-sequence.svg)

*Figure 3. A maker edit and an agent pull request touching the same component create two candidate truths. Resolve the conflict in source and rebuild rather than choosing a winner in production.*

The practical safeguards are procedural and technical together: freeze or avoid concurrent edits to the same component, review the actual source diff rather than the agent's summary, compare environments to spot drift, and reconcile into reviewed source before building. Drift comparison such as **PREVIEW** Environment Analysis can help surface differences, but it may be incomplete or incorrect, so it is evidence to investigate rather than a guarantee.

## Questions for your team

- For each app, agent, flow and hook, who can name its authoritative source without checking?
- Which files or folders are generated, and would a reviewer know not to edit them by hand?
- What happens today when a portal change and a Git change touch the same component?
- Which components still reach production by a second route, and who owns that exception?

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives the authoritative source a fixed shape: application repositories hold `alm-config.psd1`, unpacked solutions, optional assets, data and hooks plus generated workflow and pipeline files pinned to the shared implementation, while target values and secrets stay in environment stores. EXPORT writes reviewable source to a branch and BUILD reads that source; generated files are treated as machine-managed. Guided setup creates the layout, solution mappings and options recorded in `alm-config.psd1`. Where supported, set `sourceFormat` and `mapFile` per solution through guided setup or `alm-config.psd1` after confirming **PREVIEW** status. For more information see [application repository](https://alm4dataverse.github.io/stable/concepts/application-repository/) and [adding components](https://alm4dataverse.github.io/stable/usage/adding-dataverse-components/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Custom pipelines must choose and enforce the same authority explicitly. Keep one repository as the reviewed source, generate derived files into ignored build output, and let any portal or local tool draft reach that repository through a pull request rather than a second deployment path. Reject commits that contain secrets or target values; supply them from environment configuration.

```yaml
# GitHub Actions - one review path and one publish path
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  validate:
    if: github.event_name == 'pull_request'
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: pac solution pack --folder ./solutions/ContosoCore --zipfile ./out/ContosoCore.zip --packagetype Managed
  publish:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>
      - run: echo "Build and retain the numbered artefact here"
```

```yaml
# Azure DevOps - review through branch policy; deploy only from the protected branch
pr:
  branches:
    include: [main]
trigger:
  branches:
    include: [main]
```

Make the protected branch the only trigger for publishing and deployment. Give makers a documented route from the portal or local definition files into Git, and review the actual source diff. Where local definition files or YAML can be regenerated from the portal, pick which side is authoritative before enabling the other. Azure DevOps branch policies or GitHub rulesets enforce reviewers and checks; neither platform can stop someone editing a target directly, so remove standing production write access and monitor drift. A desktop helper or MCP tool is not a release route.

## References and implementation resources

- [Overview of Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) - syncing solutions and objects between an environment and Git; comparison context, not a deployment route.
- [Use source control with solution files](https://learn.microsoft.com/en-us/power-platform/alm/use-source-control-solution-files) and the [YAML format reference](https://learn.microsoft.com/en-us/power-platform/alm/solution-source-control-yaml-format) - solution source formats and their trade-offs.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - repository layout, solution configuration and source-format options currently documented.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the workflow manages and what stays with the team.

## Related reading

- [The pro-code shift](../pro-code-shift.md)
- [Repository structure and source control](../repository-structure.md)
- [Solutions and packages in ALM](../artifacts/solutions-and-packages.md)
- [Copilot Studio environments, solutions and source control](../copilot-studio-environments-and-source-control.md)
- [Power Apps Code Apps in ALM](../artifacts/code-apps.md)
- [Branches, reviews and repository hygiene](../branches-and-reviews.md)
- [Governance and operations](../governance-and-operations.md)
- [Review and quality at agent speed](review-and-quality.md)
