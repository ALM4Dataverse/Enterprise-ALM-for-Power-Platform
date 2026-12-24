---
description: "The Power Platform ALM terms people mix up, in plain English: environments, updates and upgrades, layers, identities, builds and ALM4Dataverse operations."
---

# Glossary

This lists the words that cause arguments, not every acronym. Where a chapter explains the subject properly, the term links to it.

## One word, several meanings

- **Environment**: a *Dataverse environment* holds apps and data. A *GitHub environment* holds rules, variables and secrets for a deployment job. An *Azure DevOps environment* is a deployment target with approvals and history. Your production release probably involves two of them, both called `PROD`.
- **Artefact**: in this guide, the complete output of one build. Pipelines also use the word for any file a job uploads.
- **Build validation**: in Azure DevOps, a branch policy that runs a pipeline before merge. In ALM4Dataverse, people often use it to mean *deployment validation*, which installs the package in a real environment.
- **Pipeline**: Azure Pipelines, a GitHub Actions workflow, or Microsoft's Power Platform Pipelines product. They aren't interchangeable. See [approaches compared](approach-comparison.md).
- **Version**: a *solution version* such as `1.4.0.9` identifies one solution. A *build version* such as `1.0.184-main` identifies the whole release. See [builds](build-process.md#build-solution-and-release-versions).
- **Managed identity**: an Azure identity for a machine such as a build agent, or the runtime identity a signed plug-in uses to call Azure. Neither one is the deployment identity by default.

## Pairs people mix up

- **Managed and unmanaged**: an unmanaged solution is editable and belongs in development. A managed solution is installed as a layer and belongs everywhere else. See [solutions](solutions.md#managed-and-unmanaged).
- **Update and upgrade**: a managed update keeps components you've removed from the solution. An upgrade deletes them, including the data in a deleted column. See [install, update or upgrade](solutions.md#install-update-or-upgrade).
- **Connection and connection reference**: the connection is signed in and belongs to one environment. The connection reference is the solution component that points to it. See [connections](settings-and-secrets.md#connections).
- **Application user and process owner**: the application user deploys. The process owner is a licensed person or service account that owns the flows afterwards. See [identities](deployment-identities.md).
- **Validation and testing**: validation asks whether a package installs. Testing asks whether it does the right thing. See [testing](testing-validation.md).
- **Approval and success**: approval is a person accepting a risk before deployment. Success is a machine reporting that it finished. See [approvals](approvals-and-promotion.md).
- **Redeploy and rollback**: redeploying installs an old package again. It doesn't necessarily remove newer components, and it never brings data back. Dataverse has no general rollback. See [recovery](recovery.md).
- **Configuration data and data migration**: configuration rows ship with every release. Migrated records move once and belong to the business. See [data migration](data-migration-and-reconciliation.md).
- **Runtime and source integration**: runtime integration combines separately built solutions in the target. Source integration merges changes in Git and builds once. See [solutions](solutions.md#integrate-in-git-or-in-the-target).

## Terms worth knowing

- **ALM (application lifecycle management)**: how you plan, build, release and operate an application through every change.
- **Baseline**: an earlier build installed before the candidate, so that validation tests an upgrade rather than a clean install.
- **Confirmation fatigue**: what happens when people see so many prompts that they stop reading them. See [AI agents in delivery](ai-agents-in-delivery.md#prompts-arent-proof-of-review).
- **Delivery receipt**: the receiving system's own confirmation that it accepted something. A green flow step isn't one.
- **Drift**: a difference between what the last release installed and what's there now.
- **Expand, migrate, contract**: add the new structure, move the data, and remove the old structure in a later release. See [changing schema](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).
- **Harness**: the part of Copilot Studio between the model and your agent's configuration. Changing it changes behaviour. See [Copilot Studio agents](components/copilot-studio.md#harness-and-model).
- **Hook**: your script, run at a fixed point in an export, build or deployment with the pipeline's credentials. See [hooks](data-assets-hooks.md#deployment-hooks).
- **Idempotent**: safe to run twice. The second run changes nothing.
- **Natural key**: a business value that identifies the same row in every environment, where the GUID doesn't.
- **Preflight**: read-only checks before a deployment changes anything.
- **Reconciliation**: proving that what arrived matches what left, by comparing records rather than trusting the job status.
- **Root component behaviour**: the setting that decides whether a table travels with everything in it or only what you chose. See [what a component brings with it](solution-layers.md#what-a-component-brings-with-it).
- **Solution layer**: one level in a component's stack in an environment. Users normally see the top one. See [solution layers](solution-layers.md).
- **Unmanaged layer**: the single layer at the top that holds every direct edit, whoever made it.
- **Workload identity federation**: the pipeline swaps a short-lived token for access, so there's no stored secret to leak or expire. You'll also see it called OIDC.

## ALM4Dataverse operations

The [product glossary](https://alm4dataverse.github.io/stable/concepts/glossary/) has the exact definitions.

- **EXPORT**: copies solutions from development into a branch. It replaces `solutions/`, so hand edits there are lost.
- **IMPORT**: installs a branch's source, unmanaged, in its development environment. It doesn't reset that environment.
- **BUILD**: turns one commit into one numbered package.
- **DEPLOY**: installs an existing build in a target. It never rebuilds.
- **COMPARE** (**PREVIEW**): checks a target for drift without changing it.
- **`alm-config.psd1`**: the application's non-secret configuration file.

## Related reading

- [Overview](overview.md): every chapter in order.
- [Solutions](solutions.md): where most of these words first matter.
- [The release that went wrong](release-story.md): the terms in use.
