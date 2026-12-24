---
description: "Help a low-code team take on pro-code work with AI agents: what gets harder, a safe way to start, matching support to risk and clear ownership."
---

# Moving a team to pro-code

Moving from low-code to pro-code is not simply swapping a visual designer for a code editor. It changes where the truth lives, who can contribute, how quickly change arrives and how many people need to understand the delivery path. AI coding agents amplify every one of those changes.

That does not mean low-code is going away. Most organisations will run visual apps, solutions, code components, code-first apps and agents side by side. The practical question is whether the team can keep that mixed estate understandable, reviewable and releasable.

## The bottleneck moves

When an agent can draft a change in minutes, two things follow. First, the volume and speed of proposed change rises. Second, contributors may have less experience of the engineering habits that make code safe to release, because the agent hides the syntax and scaffolding that used to force them to learn.

![Before-and-after flow showing authoring accelerated by agents while review, validation, identity and release become the constrained queue](assets/diagrams/bottleneck-shift.svg)

*Figure 1. Agents accelerate authoring. The bottleneck moves to reviewing, validating and releasing the change safely.*

The bottleneck moves, but the work does not vanish. Someone still has to decide whether the change is wanted, whether it fits the design, whether it respects connections and environment boundaries, whether it can be tested and whether it can be recovered if it fails. If the team only speeds up the first step, the queue grows somewhere else and the pressure to rubber-stamp it increases.

Take a request to add a delivery date to an order form. In the designer you can watch a maker add the field and try it. An agent might also change the plug-in that calculates the date, the flow that uses it and the test that checks it. The screen looks identical. Who will notice that the test now accepts a date in the past?

## What stays hard

- **Mental models.** Git branches, reviewed source, build artefacts, deployment settings and environment identities are concepts, not just buttons. Without them, a change can be impossible to trace or roll back.
- **Hidden assumptions.** Generated code may depend on a connector, table, column, role or runtime version that exists in one environment and not another.
- **Environment mistakes.** It is easy to point a local script at the wrong environment or paste a value that should stay in the environment's protected configuration.
- **Review load.** Experienced reviewers become a bottleneck if every generated change needs line-by-line rescue.
- **Works-on-my-machine confidence.** An agent can make something run locally without proving it builds in the pipeline or behaves in a real Dataverse environment.

## A safe way to start

The safest way to bring less-experienced contributors into pro-code is to start with small, well-bounded changes and give them a route that catches mistakes before they reach shared environments.

- **Start with low-impact, reversible work.** A field label, a small flow change, a test or a documentation update teaches the workflow without risking a business-critical process.
- **Work in a branch and pull request from the start.** The contributor sees the diff and the checks rather than only the finished deployment.
- **Make feedback fast and plain.** Analyser and test messages should say what failed and what to do next, not only sound like compiler noise. Avoid gates that fail for noise; they teach people to bypass gates.
- **Pair early.** A short pairing session with an experienced developer or platform owner saves hours of confused agent prompting and makes ownership visible.
- **Use guided setup and proven templates.** [Guided setup](https://alm4dataverse.github.io/stable/setup/automated-setup/) and the shared implementation provide a working route instead of asking a new team to assemble pipelines from scratch. [Source control and reviews](source-control.md) explains the layout.
- **Separate development from shared validation and production.** Use non-production environments for practice and validation. See [Environments](environment-topology.md).
- **Name an accountable owner.** Ownership should be clear for the application, its source, hooks and deployments, including when the original contributor moves on.

### Match support to experience and impact

Not every change needs the same level of support, and not every contributor starts at the same place. A simple way to plan support is to look at two things: how much pro-code experience the contributor has, and how much impact the change could have if it went wrong.

![Two-by-two support matrix comparing contributor experience with potential impact of the change, showing guided templates and pairing for higher support and standard review for experienced contributors](assets/diagrams/support-matrix.svg)

*Figure 2. Match support to the contributor's experience and the impact of the change. This is a planning guide for help, not a permanent label on a person.*

| Situation | Useful support |
| --- | --- |
| New to pro-code, low-impact change | Guided template, clear checklist, fast checks and an easy question route. Start in a branch and non-production. |
| New to pro-code, high-impact change | Break the change into smaller pieces, pair with an experienced owner and agree the validation and recovery plan before starting. |
| Experienced, low-impact change | Normal workflow with standard checks and review; spend support time on another team instead. |
| Experienced, high-impact change | Standard review plus the risk-based approvals and validation the change needs; use it as a teaching example for others. |

I'd let a contributor take the next low-impact change independently when they can explain the diff, deliberately make the relevant check fail, correct it and find the resulting test build without prompting. Keep the first change to a production identity or a destructive upgrade paired, however quickly they got there.

## Who owns what

Ownership is the operating model. A shared implementation only reduces burden when the split is real: one team cannot silently change a shared pipeline that others depend on, and application teams cannot assume the platform team will fix their environment-specific values or hooks.

| Role | Owns | Needs from the others |
| --- | --- | --- |
| Platform and shared implementation owners | Shared templates, actions, scripts, upgrade path, security patches, guided setup and default guardrails | Clear requirements, feedback on friction and an agreed upgrade cadence |
| Application team | Solutions, code projects, configuration, values, tests, data definitions, assets, hooks and their release choices | Fast checks, a supported setup path and time to review and learn |
| Security and governance | Tenant policy, identity standards, environment rules, data protection, exceptions and audit | Visibility of pipelines, identities and evidence, and early warning of new patterns |
| Makers and new contributors | Small, well-scoped changes, asking for help and taking part in review | Safe on-ramps, plain-language feedback, pairing and clear ownership |

## Go one team at a time

Moving to mixed pro-code delivery works better as a series of learning steps than a platform-wide switch. Start with one application whose source, release route and owner are clear. Add the fast checks and support rails before increasing volume. Pilot with a team that needs the capability, then use what you learn to improve defaults for the next team.

| Stage | Before you move on |
| --- | --- |
| Agree the source | A second person can rebuild from it. |
| Add fast checks | A deliberately bad change fails for the expected reason. |
| Pilot | The team has recovered a failed release. |
| Expand | A second team can start without borrowing the pilot's expert. |

### Signals to watch

Avoid measuring individuals by how much code an agent produces over a week; volume is not value and can reward rework. Watch the flow of changes through the team instead, and use the trends as conversation starters.

- **Change lead time** from accepted change to production, and where work queues.
- **Review turnaround** and the age of waiting pull requests.
- **First-pass check success** and how much rework happens after review.
- **Escaped defects and recovery time**, including near misses and failed deployments.
- **Active suppressions and warnings**, their age, scope and justification.
- **Onboarding time and contributor confidence**, especially for people new to pro-code.

The platform lead can pause expansion if reviews queue up or defects escape. Agree the point at which you'll pause before inviting the next team.

## Questions for your next team meeting

- Who can name the authoritative copy of each app, flow and agent without checking?
- When an agent produces a change in ten minutes, where does it wait, and who for?
- If somebody approved a harmful action by mistake, what would stop it before production?
- Who helps when a new contributor is stuck, and is that time in their workload?

## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Connect one project to its solution](https://alm4dataverse.github.io/stable/setup/component-mappings/) as a first exercise. Ask the new contributor to follow the change from EXPORT to the packaged output and explain it to a reviewer.

[Update the shared version one application at a time](https://alm4dataverse.github.io/stable/usage/updating/). Name who approves that change: it alters code that runs with deployment access.

## References and implementation resources

- [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's lifecycle and solution model.
- [Power Platform Well-Architected: Operational excellence](https://learn.microsoft.com/en-us/power-platform/well-architected/operational-excellence/) - design guidance connecting delivery with operational reliability.

## Related reading

- [AI agents in delivery](ai-agents-in-delivery.md): limit what the tools can reach.
- [Source control and reviews](source-control.md): agree which copy wins.
- [Many repositories](scaling-across-repositories.md): don't make every team a pipeline expert.
