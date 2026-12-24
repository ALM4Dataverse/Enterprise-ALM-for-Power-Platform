---
description: "Your pipeline can change production, so protect what runs in it: pin dependencies, limit tokens, review workflow changes and keep untrusted code off runners."
---

# Dependencies and the supply chain

Your release pipeline holds credentials that can change production, and approvers trust it to deploy what they reviewed. If someone can edit a workflow, a hook or a deployment configuration, they can often act with the same power as the deployment identity. That's why the pipeline is part of the security boundary, not just a tool inside it.

A **trust boundary** is a place where code or authority moves between control contexts. In a release path, authority passes from a developer's commit, through reviewer approval, into a pipeline job, through a Microsoft Entra identity, and into Dataverse. Each crossing can fail in its own way:

- A change reaches a deployment branch without review.
- Pipeline code or a third-party action misuses deployment credentials, or a stored secret or broad token is copied out of the CI platform.
- A deployment identity has more Dataverse or tenant permissions than its target requires, or the change bypasses a connector or environment policy.
- A hook exports data that policy says must not leave the environment.

![Trust boundaries across source review, CI workers, identity and secrets, release artefacts, Dataverse targets, and audit and recovery](assets/diagrams/trust-boundaries.svg)

*Figure 1. Each boundary needs a control and a record; source review doesn't protect CI credentials, and Dataverse permissions don't protect the CI platform.*

## What to protect

| Asset | Why it matters | Primary controls |
| --- | --- | --- |
| Source, hooks, configuration | Define what executes and reaches production | Protected branches, review, code owners, secret scanning |
| Pipeline definitions and approvals | Decide when execution runs and with which authority | Separate approvers, protected environments, restricted edit rights |
| Deployment identities and secrets | Can change environments and reach data | Federation or short-lived credentials, per-environment scope, least privilege |
| Runners and artefacts | Execute code and carry the deployed package | Trusted or ephemeral runners, pinned dependencies, artefact retention and write control |
| Environments, connections, data | Hold business operations and personal data | Security groups, application-user roles, connector policies, auditing |
| Audit and deployment records | Show what happened and support investigation | Platform logs, Dataverse auditing, activity logs, retention, alerting |

## Pin what runs

Pinning means choosing an exact version — a version number, commit SHA or image digest — and recording which one the build actually used. That sounds like a small detail until a build behaves differently on Tuesday than it did on Monday, or an approval no longer applies to the package that reaches production.

| Thing to pin | How to pin it | Why an exact reference helps |
| --- | --- | --- |
| GitHub Action | Full-length commit SHA instead of a tag such as `v2` | Tags can move; a commit identifies the reviewed code |
| Azure DevOps task or extension | Intended task major version in YAML and an organisation-controlled extension version; control auto-upgrades where possible | The build runs predictable code |
| CLI and runtime | Exact PAC CLI version, PowerShell module versions, .NET, Node.js and other toolchain components | Defaults, supported syntax and patch fixes do not change silently |
| Package dependencies | Lockfile committed to source control, exact versions in the manifest, frozen or clean installs in CI | The build uses the same dependency graph, not whatever resolved that day |
| Container image | Image digest alongside a readable tag | The tag can move; the digest identifies the same image layers |
| Shared automation | Commit SHA or controlled release tag for shared workflows, templates and scripts | Shared code changes through review instead of instantly |
| Build and deployment tools | Pinned Azure CLI, Bicep CLI, Terraform and plugin versions | Plans, validation and deployment use the same engine |

Recording is part of pinning. A lockfile or manifest should state the resolved versions, or a build record should include them, so you can answer "what exactly built this package?" later. If the build takes a rounded version such as Node.js 24 or a floating `latest` selector, record the resolved version and treat the difference as a new build identity.

Unpinned dependencies do not fail every day, which is why teams leave them alone. The cost arrives intermittently: a hosted runner updates its Node.js minor version, a task changes its default, a package range resolves a new transitive dependency, or a command-line flag is deprecated.

Builds pass on Friday and fail on Monday without a source change, and the artefact built after the change is not the one you tested last week.

### When the hosted image changes

You can pin an action commit and lock package versions. A hosted image label can still move. Record the resolved image and tool versions. If a previously passing build breaks, compare them with the last successful run. Reproduce the failure with the same source, install the required tool explicitly and requalify the build. Don't rebuild the already approved release just because the runner changed.

### Pinning isn't the whole answer

- **Pin what executes or shapes the build.** Use full commit SHAs for GitHub Actions,
  explicit task and extension versions on Azure DevOps, exact CLI and runtime versions,
  locked package graphs, image digests for containers where practical, and a reviewed
  commit or controlled tag for shared templates and scripts.
- **Use trusted, official sources and verify where available.** Prefer official feeds and
  registries, check checksums or signatures where the ecosystem supports them, and use
  provenance for release artefacts if your platform offers it. Don't copy random scripts
  into a directory with production credentials.
- **Automate updates without automating acceptance.** Let Dependabot or similar tools
  propose pinned-action and package updates as reviewed pull requests. Review release
  notes, changed permissions and dependency diffs, run the pipeline, and adopt updates on
  a planned cadence; don't let "pinned" quietly become "abandoned".
- **Scan and inventory.** Track known vulnerabilities in package dependencies, keep an
  inventory or software bill of materials where you need it, and make a refresh part of
  routine maintenance. Pinning does not remove the need to patch.
- **Reduce and scope what you depend on.** Fewer actions, tasks, modules and packages
  mean fewer updates and a smaller supply-chain surface. Grant tokens and secrets only to
  the jobs and steps that need them, especially when dependencies are third-party.
- **Document exceptions.** Some dependencies can't be frozen — hosted runner images,
  platform releases, cloud APIs and service defaults. Record what you can't pin, how
  you monitor it, and why a floating version is the deliberate choice rather than an
  accident.

The healthy target isn't the oldest possible version set; it's a known, reviewed set that you update on purpose. A team that pins everything and never updates has traded a supply chain attack for unpatched vulnerabilities and a build that breaks during the first urgent upgrade.

![Inventory of dependency versions is pinned in source, resolved and recorded at BUILD, carried in the immutable artefact and read by DEPLOY without re-resolving](assets/diagrams/pinned-inputs-to-lock-to-deployment.svg)

*Figure 2. Pinning is applied at build time: the resolved dependency lock travels in the artefact and deployment reads it unchanged.*

## Limit what a job can do

On GitHub, declare `GITHUB_TOKEN` permissions explicitly at workflow or job level, usually read-only except `id-token: write` on OIDC jobs; repository policies enforce defaults and environment protection rules control who may deploy. On Azure DevOps, jobs use a scoped build service identity with permissions from the project, repository, agent pool, service connections, variable groups and environments. Grant permissions per resource, not project-wide.

Microsoft Entra ID documents federation with GitHub and Azure DevOps: the app registration trusts a specific external subject, such as a GitHub environment or an Azure DevOps service connection, and issues a short-lived token. Review the subject whenever repositories, environments or connections change, and enable immutable subject claims deliberately because other applications may still trust legacy ones.

Client secrets remain necessary where federation isn't available. Treat them as expiring credentials with an owner, expiry date and rotation procedure. Store them in the CI secret store — never in source, artefacts, variables or logs — and scope each to the environment or variable group that needs it. GitHub composite actions receive only explicitly mapped secrets; Azure DevOps pipelines must list each secret variable a script or hook needs.

## Protect the code that has deployment rights

Reviewing application changes isn't enough if someone can alter a workflow, hook, shared-template reference or dependency version; give automation the same care as production code.

- Protect deployment branches, environment branches and tags with rulesets or branch policies, required reviews and status checks, and use code owners for workflows, hooks and shared-template references.
- Restrict who can create releases, move deployment pointers, edit environments and approve deployments; keep approval separate from edit rights.
- Pin third-party GitHub actions to full commit SHAs and review updates with Dependabot or similar tools. On Azure DevOps, review marketplace extensions and task versions, and pin runtime dependencies such as PAC CLI, PowerShell modules, Node.js and NuGet packages where supported.
- Review shared automation, forks and upstream releases like application code; a template change affects every application following that ref.

## Trust the runner carefully

Hosted runners are short-lived and platform-maintained, reducing persistence risk, but still protect job credentials. Self-hosted runners are common for private network access or long jobs and add risk: a job can leave credentials, files, caches or Terraform state on disk for a later untrusted job. Isolate self-hosted agents by trust level and never run untrusted pull-request code on them.

> [!WARNING]
> **Untrusted pull requests must not receive deployment credentials.** Isolate self-hosted
> runners by trust level, avoid running fork code on privileged agents, and keep secret
> scope tied to protected environments.

Artefacts are executable release content because they include deployment scripts and hooks. Limit who can upload, replace or delete them, retain packages needed for recovery, and build once so what you assess is what runs. Attestations and provenance records evidence how an artefact was built; they support access control and review but don't replace them.

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Pin the shared version](https://alm4dataverse.github.io/stable/concepts/versioning-and-pinning/) and [review the difference before you change it](https://alm4dataverse.github.io/stable/usage/updating/). An existing build keeps the shared code it was packaged with.

[Choose what to pin](https://alm4dataverse.github.io/stable/concepts/versioning-and-pinning/). BUILD records what it resolved and DEPLOY uses that record, so changing a pin affects only new builds.

## References and implementation resources

- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) — recommended controls across workflows, secrets, and third-party code.
- [GitHub Actions OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) — token claims, subjects, and permissions.
- [Manage service connections (Azure DevOps)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/service-endpoints?view=azure-devops) — connection configuration, permissions, and workload identity federation.

## Related reading

- [Builds and release artefacts](build-process.md): record what these tools produced.
- [Identities and access](deployment-identities.md): the credentials you're protecting.
- [AI agents in delivery](ai-agents-in-delivery.md): assistants are dependencies too.
