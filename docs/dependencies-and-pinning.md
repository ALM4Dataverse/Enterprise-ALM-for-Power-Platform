---
description: "How pipeline dependencies and pinning affect repeatability and security, with ALM4Dataverse controls and comparisons for Azure DevOps and GitHub Actions."
---

# Dependencies and pinning in Power Platform ALM

A Power Platform pipeline is never just your YAML and a solution zip. It depends on a chain of other things: the runner image, GitHub Actions or Azure DevOps tasks, PAC CLI, PowerShell modules, .NET and Node.js runtimes, NuGet or npm packages, container images, shared templates and scripts, and the platform services themselves.

Pinning means choosing an exact version — a version number, commit SHA or image digest — and recording which one the build actually used. That sounds like a small detail until a build behaves differently on Tuesday than it did on Monday, or an approval no longer applies to the package that reaches production.

What counts as a dependency, what pinning does for repeatability and security, and where pinning stops helping are the questions that follow.

## What counts as a dependency

Not every dependency needs the same treatment, but it helps to know what you are relying
on. A useful split is whether it runs code with your pipeline credentials, changes build
output, or simply provides an API.

| Dependency | Typical example | Main risk if unmanaged |
| --- | --- | --- |
| Pipeline actions and tasks | GitHub Actions, Azure DevOps tasks, marketplace extensions | New code runs between approval and deployment |
| Power Platform tooling | PAC CLI, Power Platform Build Tools, PowerShell modules | Changed commands, defaults or bug fixes alter exports and imports |
| Runtimes and package dependencies | .NET, Node.js, npm packages, NuGet packages | Different build output, vulnerable or compromised package, lockfile drift |
| Build and infrastructure CLIs | Bicep, Azure CLI, Terraform and its plugins | Validation or deployment behaviour changes between targets |
| Containers and runners | Container base image, hosted or self-hosted runner image | OS, libraries and tools drift underneath the build |
| Shared automation | Templates, reusable workflows, scripts and mappings | Unreviewed changes ripple into every application |
| Platform services | Dataverse, Power Platform, Entra, Azure DevOps and GitHub APIs | Platform updates you cannot pin; contracts and behaviour can change |

Some dependencies are **direct**, listed in your configuration, and some are
**transitive**, pulled in by a package or action you chose. A pipeline can pin its
declared Node.js version and still float on a newer patch of a package that a build tool
downloads, or on a hosted runner image the platform refreshes on its own schedule.

Pinning starts with what runs with your identity and affects the artefact; it should be
proportionate to that risk.

## What pinning looks like in practice

Pinning does not mean one mechanism. It means replacing a moving reference with something
specific and recording it for the build.

| Thing to pin | How to pin it | Why an exact reference helps |
| --- | --- | --- |
| GitHub Action | Full-length commit SHA instead of a tag such as `v2` | Tags can move; a commit identifies the reviewed code |
| Azure DevOps task or extension | Intended task major version in YAML and an organisation-controlled extension version; control auto-upgrades where possible | The build runs predictable code |
| CLI and runtime | Exact PAC CLI version, PowerShell module versions, .NET, Node.js and other toolchain components | Defaults, supported syntax and patch fixes do not change silently |
| Package dependencies | Lockfile committed to source control, exact versions in the manifest, frozen or clean installs in CI | The build uses the same dependency graph, not whatever resolved that day |
| Container image | Image digest alongside a readable tag | The tag can move; the digest identifies the same image layers |
| Shared automation | Commit SHA or controlled release tag for shared workflows, templates and scripts | Shared code changes through review instead of instantly |
| Build and deployment tools | Pinned Azure CLI, Bicep CLI, Terraform and plugin versions | Plans, validation and deployment use the same engine |

Recording is part of pinning. A lockfile or manifest should state the resolved versions,
or a build record should include them, so you can answer "what exactly built this
package?" later. If the build takes a rounded version such as Node.js 24 or a floating
`latest` selector, record the resolved version and treat the difference as a new build
identity.

## Repeatability: what saves you when versions move

Repeatability has two levels. **Release identity** is the important one: deploy an
immutable artefact and never rebuild it for the next environment. **Build repeatability**
means a future rebuild or audit can account for the inputs — and that's a spectrum,
because hosted runners, platform services and external feeds don't belong to you.

| Question | If dependencies are pinned | If dependencies are unpinned |
| --- | --- | --- |
| What did the build use? | Manifest or lock records exact versions; the run is explainable | You may know only the date and a floating range, or nothing at all |
| Does a rerun behave the same? | A rerun from the same commit normally resolves the same inputs, barring platform drift | A new patch, task update or dependency resolution can change output or fail |
| Do test and approval evidence still apply? | Validation refers to a known set of tools and source; promote that artefact | A rebuild can produce different package contents or runtime behaviour than the one tested |
| Can you investigate an old release? | Retained artefact plus manifest and lock show how it was produced | The version may no longer be resolvable, or you can't tell what ran |
| Can you patch a security problem? | You choose when to adopt the fix, rebuild and revalidate | You may get fixes automatically, or get a breaking change at a bad moment |

Unpinned dependencies do not fail every day, which is why teams leave them alone. The cost arrives intermittently: a hosted runner updates its Node.js minor version, a task changes its default, a package range resolves a new transitive dependency, or a command-line flag is deprecated.

Builds pass on Friday and fail on Monday without a source change, and the artefact built after the change is not the one you tested last week.

That is why build-once promotion and retained artefacts matter even when pinning is imperfect. It is safer to promote the package you validated and rebuild only when you mean to.

## Security: why moving versions are a supply-chain problem

A dependency version is not just a compatibility choice; it decides whose code runs in
your pipeline and with what permissions. Pipeline dependencies often run with tokens
that can read repositories, publish artefacts, read secrets or change production
environments. A compromised action, task, package or shared template is therefore a
direct route into your release path.

| Security question | If dependencies are pinned | If dependencies are unpinned |
| --- | --- | --- |
| What code is reviewed and approved? | The exact commit, image or package version can be reviewed before adoption | A moving tag or auto-upgrade can change the code without a review |
| What happens if a release is compromised? | You can hold back or roll back to a known version and update deliberately | The compromised version may already be running; there may be no safe pointer to fall back to |
| How wide is the attack window? | Updating is a discrete event you can test, approve and audit | Every build is a new opportunity for an upstream compromise or injected change |
| What about stale vulnerabilities? | Pinning needs an update routine; old pins can miss security fixes | Automatic updates may pull fixes — or break your pipeline before you're ready |
| Is provenance clear? | Lockfiles, checksums and attestations can be verified | It's hard to prove which package or action produced the artefact |

Pinning is necessary, not sufficient. A pinned but malicious or vulnerable package is
still a problem, and a lockfile can be tampered with if an attacker can change source
control. Treat dependency security as a lifecycle:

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

The healthy target isn't the oldest possible version set; it's a known, reviewed set that
you update on purpose. A team that pins everything and never updates has traded a supply
chain attack for unpatched vulnerabilities and a build that breaks during the first urgent
upgrade.

![Inventory of dependency versions is pinned in source, resolved and recorded at BUILD, carried in the immutable artefact and read by DEPLOY without re-resolving](assets/diagrams/pinned-inputs-to-lock-to-deployment.svg)

*Figure 1. Pinning is applied at build time: the resolved dependency lock travels in the artefact and deployment reads it unchanged.*

## Configuring in ALM4Dataverse

<span id="how-alm4dataverse-approaches-this"></span>

ALM4Dataverse gives you predictable, reproducible builds through explicit pins. It records exact PAC CLI, Node and CLI versions plus module and package pins, and pins the shared implementation itself in `alm-config.psd1` by `repository` and a release-tag `ref`. At BUILD it resolves the pins, snapshots shared scripts and writes the lock; DEPLOY uses that lock, so upgrades are deliberate and checksum-verified, and the stable pointer moves only after validation.

To configure this, set each pin in guided setup's runtime and advanced editors (or in `alm-config.psd1`). Move a pin on purpose, with the `alm4d` commands or setup choices, and read upstream changes each time. For more information see [versioning and pinning](https://alm4dataverse.github.io/stable/concepts/versioning-and-pinning/).

## Implementing this in your own Azure DevOps or GitHub pipelines

Pinning is mechanical once you decide the policy: every executable input gets an exact version or a full SHA, recorded in the artefact.

```yaml
# GitHub Actions — actions by SHA, PAC by exact version, lockfiles committed
- uses: actions/checkout@<full-commit-sha>   # never @v4 alone for third-party actions
- uses: microsoft/powerplatform-actions/actions-install@<full-commit-sha>
  with: { pac-version-override: '1.44.0' }   # exact version that passed your tests
- run: npm ci   # lockfile, not npm install
```

On Azure DevOps, review the task major versions and extension versions you use, and pin tool versions explicitly in `PowerPlatformToolInstaller@2` with `DefaultVersion: false`. Install packages with `Npm@1` `command: ci`, or the equivalent NuGet restore from a committed lockfile.

Update pins through reviewed pull requests: Dependabot or a similar tool proposes, you test and merge. Record resolved versions in a manifest or lock published with the artefact, and treat shared-template updates as dependency changes. Hosted runner images still drift underneath you. Pinning narrows the blast radius; it does not freeze the world.

## References and implementation resources

- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) — pinning third-party actions to full commit SHAs, least-privilege tokens, script injection and runner hardening.
- [Auto-update actions](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions) — keeping pinned action versions current through reviewed updates.
- [Artefact attestations in GitHub](https://docs.github.com/en/actions/how-tos/security-for-github-actions/using-artifact-attestations) — provenance and verification for build outputs; see also [attestation concepts](https://docs.github.com/en/actions/concepts/security/artifact-attestations).
- [Security overview for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview?view=azure-devops) — securing pipelines, repositories, agents, tasks and extensions.
- [Microsoft Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — platform tasks and actions to pin and review.
- [Microsoft Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — installing and pinning the PAC CLI used by build and deployment jobs.
- [SLSA supply-chain levels](https://slsa.dev/spec/v1.0/levels) — provenance, build integrity and dependency trust concepts.
- [Runtime and dependency versions](https://alm4dataverse.github.io/stable/setup/runtime-dependencies/) and [job runners](https://alm4dataverse.github.io/stable/config/alm-config/#job-runners) — ALM4Dataverse guidance on declared versions and hosted or self-hosted runners.
- [Building releases](https://alm4dataverse.github.io/stable/usage/building-releases/) — artefact contents, dependency locks and build identity.

## Related reading

- [Building and validating a Power Platform release](build-process.md)
- [Packaging, storing, and promoting Power Platform release artefacts](artifact-management.md)
- [Power Platform release supply chain security](release-supply-chain.md)
- [Power Platform ALM governance and operations](governance-and-operations.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Microsoft Power Platform CLI reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction)
- [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/)
