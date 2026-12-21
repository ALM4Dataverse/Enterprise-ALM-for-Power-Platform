---
description: "Clear definitions of Power Platform and Dataverse ALM terms, including ALM4Dataverse, delivery lifecycle, components, adjacent technologies and recovery."
---

# Enterprise ALM for Power Platform glossary

Entries are grouped by the part of delivery they belong to and run alphabetically within each group. Definitions are short on purpose, with links to the chapters that cover the subject properly.

Several words mean different things depending on who is saying them. **Environment** is the worst offender: a Dataverse environment holds apps and data, a GitHub environment holds rules and secrets, and an Azure DevOps environment is a deployment target and approval hook. **Build validation** and **artefact** are similarly overloaded.

Where a term is ambiguous, the entry says which sense is meant. Outside literal filenames such as `artifacts.zip`, the guide uses **artefact** for general build output; where a filename, command or product label uses "artifact", it keeps that spelling.

ALM4Dataverse is the primary enterprise route this guide uses and recommends. Custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives covered in [approaches compared](approach-comparison.md). This glossary defines the terms those routes, platforms and configuration files use alongside general ALM vocabulary.

## Delivery lifecycle and operations

- **ALM (application lifecycle management)**: the practices and controls carrying an app from idea to production and through every change after. Here it spans environments, solutions, source control, builds, deployment, testing, approval, recovery and governance.
- **Approval**: an accountable person or group accepting the risk of a specific change reaching a specific target; human judgement, not technical success, given before deployment.
- **Build once, deploy many**: building one immutable package from a reviewed commit and promoting it unchanged to every target, applying target-specific settings at deployment.
- **Deployment assurance**: opt-in ALM4Dataverse **PREVIEW** checks before and after deployment — read-only preflight, then verification of versions, values, process ownership, data and managed identities — with receipts published even on failure and optional backup checkpoints. See [governance and operations](governance-and-operations.md#how-alm4dataverse-approaches-this).
- **Deployment success and technical success**: deployment success is the pipeline record that automation finished; technical success is what automation observed. Neither proves the app works or is approval.
- **Drift**: a difference between what source or the last deployed build expects and what's in an environment, from manual edits, connections or data. See [governance and operations](governance-and-operations.md).
- **Enterprise route**: an enterprise implementation approach for repository-based delivery. ALM4Dataverse is the primary route this guide uses and recommends; custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives you build and maintain yourself. See [approaches compared](approach-comparison.md).
- **Feature flag**: a runtime switch that enables or disables behaviour for an environment, audience or rollout ring without rebuilding the artefact; requires ownership, testing of both paths, audit and retirement. Not a substitute for deployment approval or schema rollback. See [feature flags in Power Platform ALM](feature-flags.md).
- **Gate**: a condition that must pass before a stage runs, such as a passing build, approval or exclusive lock. A useful gate blocks a specific failure and leaves evidence.
- **Hotfix**: a faster controlled path for an urgent fix: branch from released source, build once, run minimum checks, get expedited approval, promote and merge back. Not a bypass.
- **Idempotency**: repeating an operation without duplicating records or corrupting data; essential once retries and replays happen.
- **Preflight**: read-only checks run before a deployment mutates its target, covering credentials, identities, runtime values, solution state and readiness. A failed preflight leaves evidence without partial changes; it's the deployment-assurance counterpart to deployment validation, which proves the package by importing it.
- **Promotion**: moving one identified build through an ordered sequence of environments without rebuilding it.
- **Release cadence**: the planned rhythm for putting changes into production; choose it from change volume, risk, testing capacity, support cover and platform timing, and make it predictable.
- **Release train**: a scheduled batch release with admission criteria, a cutoff, candidate build validation, go/no-go approval and deployment evidence; changes missing the cutoff wait for the next train.
- **Separation of duties**: keeping approval separate from the ability to change workflows, hooks, credentials or deployment records; small teams may hold both, but explicitly.

## Environments, solutions and branching

- **Azure DevOps environment**: a pipeline resource recording deployment history and holding approvals, checks and exclusive locks. Credentials and settings live in a service connection and same-named variable group.
- **Branch environment**: a development environment belonging to one branch at a time. Parallel branches need separate branch environments, or an explicitly serialised reservation for one stream at a time. See [branching and promotion models](branching-and-promotion-models.md).
- **Branch-to-environment mapping**: linking a branch to the development target and credentials automation uses for export and import, such as `main` to `Dev-main` and `feature/<name>` to `Dev-feature/<name>`.
- **Build validation environment**: an optional non-production Dataverse environment where BUILD runs deployment validation. Imports, hooks and data mutate it in place, so serialise shared use.
- **Circular dependency**: solutions depending on each other directly or indirectly, so none can be installed or removed first cleanly. Group by real dependencies and deploy in fixed order. See [designing solutions and branching](solutions-and-branching.md).
- **Dataverse environment**: a Power Platform environment with a Dataverse database, identified by its URL such as `https://contoso-test.crm.dynamics.com`; automation exports from, imports into or deploys to it.
- **Development environment**: where makers and developers work on a branch or feature. Unmanaged solutions live here, and it's never a release target.
- **Environment**: in Power Platform, the container for apps, data, flows and connections, bound to one tenant and region with one Dataverse database at most. GitHub and Azure DevOps also use it for deployment protection.
- **Environment reservation**: an explicit, time-limited claim on a shared development environment for one branch or stream, with serialised exports, imports and handover. It serialises access; it doesn't isolate parallel work. See [branching and promotion models](branching-and-promotion-models.md).
- **GitHub environment**: a named set of GitHub Actions variables, secrets and protection rules such as `Dev-main` or `PROD`; it can select a Dataverse environment, but it isn't one.
- **Install, update, upgrade and skip**: how a target treats an incoming solution: install when absent, skip the same version, update within the same major and minor line (typically additive), or upgrade to a new major or minor, staging a managed layer that can remove components and data. Resolve pending upgrades first; uninstalling also deletes custom-table data.
- **Managed environment**: an environment with premium governance (environment groups, sharing limits, solution checker enforcement, longer backup retention); carries licence obligations.
- **Managed solution**: installed as a managed layer downstream. Components can be locked down, and deployment can update, upgrade or uninstall it; the default for test and production.
- **Production environment**: the live environment serving users and automation; approved managed builds only, with maker write access blocked.
- **Solution**: the transport unit for Dataverse components such as tables, columns, forms, views, apps, flows, web resources, plug-ins and security roles; metadata and behaviour, not business records.
- **Publisher prefix**: the short customisation prefix a publisher stamps on component names. One publisher per application keeps ownership and layering flexible; moving a component to another publisher usually requires deleting and recreating it.
- **Runtime integration**: composing separately built solutions in a target environment through ordered deployment and layers. Suits genuine independent ownership or release cadence; creates dependency, prefix and layer interactions to test. See [integrating changes](solutions-and-branching.md#integrating-changes-runtime-composition-or-source-control).
- **Source integration**: merging separate contributions in Git through branches and review, then building once from the integrated source. Finds conflicts before build and removes runtime layers between integrated changes, at the cost of a shared release cadence and source merge work. See [integrating changes](solutions-and-branching.md#integrating-changes-runtime-composition-or-source-control).
- **Root component behaviour**: the solution metadata setting that controls which subcomponents travel with a root component: **Include Subcomponents** (0), **Do not include subcomponents** (1) or **Include As Shell Only** (2). It is separate from managed versus unmanaged state. See [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md).
- **Solution layer**: one level in a component's per-environment history: the system base layer, ordered managed solution layers, or the shared unmanaged layer. The active layer is the highest layer containing the component; most types use top-layer-wins while model-driven apps, forms and site maps merge. See [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md).
- **Solution version**: the four-part Dataverse version of one solution, such as `1.4.0.7`, used to decide install, update, upgrade or skip; not the build version.
- **Tenant**: the Microsoft Entra organisation boundary owning environments, identities and users. Environments belong to one tenant and region.
- **Unmanaged layer**: the single layer shared by every unmanaged solution and portal edit in an environment. It sits above managed layers, survives managed imports and is not owned by one publisher. See [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md).
- **Unmanaged solution**: an editable solution used in development; importing merges customisations and can conflict. IMPORT uses unmanaged packages, while downstream targets should receive managed.

## Source control and repositories

- **Authoritative source**: the one copy of a component, solution, definition or asset the build reads. Other surfaces are working drafts, generated views or machine-managed output; resolve conflicts in the authoritative source rather than in an environment. See [Who is the source of truth?](pro-code/source-of-truth.md).
- **Branch**: a movable line of Git history. Short-lived feature branches isolate work; protected integration or release branches feed builds and deployments.
- **Branch policy**: Azure Repos branch controls such as required reviewers, linked work items and build validation; Azure DevOps's counterpart to GitHub rulesets and protected branches.
- **Dataverse Git integration**: built-in syncing of unmanaged solutions and objects between a developer environment and Azure DevOps or GitHub; source control for makers, not deployment. It is comparison context only, not an enterprise deployment route, so use it alongside ALM4Dataverse rather than relying on it for deployment.
- **Git**: the version control system behind Azure Repos and GitHub; it records intent and history, but doesn't validate packages, resolve settings or approve deployments.
- **Merge**: combining commits from one branch into another as source. Git merges the text of unpacked solution files and conflicts need a person to resolve them; a merged commit must still be built and validated, because Dataverse can't merge environments. See [designing solutions and branching](solutions-and-branching.md).
- **Pull request (PR)**: a reviewed proposal to merge one branch into another; review approves source changes, not a deployment.
- **Repository structure**: how an application repository separates configuration, unpacked solution source, optional assets, data and hooks, and small generated workflow and pipeline files pinned to a shared implementation. See [repository structure](repository-structure.md).
- **Tag**: a named pointer to a commit used for releases, build identity, content claims, deployment pointers and gates. Treat release and deployment tags as append-only and never move or fabricate them.
- **Unpacked solution source**: the solution decomposed into Git-tracked files and packed back into a zip for deployment; layouts are classic XML (`Other/Solution.xml`) or YAML (`solution.yml`, canvas app `.pa.yaml`).

## Builds, release artefacts and evidence

- **Artefact (release artefact)**: the complete versioned output of one build: managed and unmanaged solution packages, assets, hooks, configuration, deployment script snapshot, dependency lock, manifest and source metadata; on GitHub also attached to a prerelease Release as `artifacts.zip`.
- **Baseline**: a previous successful build deployed before the candidate during deployment validation to test the upgrade path; it doesn't restore a snapshot or guarantee a downgrade.
- **Build identity**: the exact build being deployed, such as an Azure DevOps run ID or GitHub Release tag, BUILD name or run ID. Promote by identity, not solution version or "latest".
- **Build validation**: overloaded: in Azure DevOps a branch policy making a pipeline a merge gate; in ALM4Dataverse shorthand for optional deployment validation during BUILD.
- **Build version**: SemVer of one build, such as `1.0.42-main` for build 42 from `main`: a `MAJOR.MINOR` base, the CI run number as `PATCH` and a branch suffix that stays after promotion; recorded in `build-version.json` and a source tag.
- **Content claim (collision guard)**: an append-only annotated tag `alm4dv/solution-content/<solution>/<version>` fingerprinting a package; identical rebuilds pass, different content under the same version fails BUILD. Version reservations also stop two branches reusing a version.
- **Dependency (pipeline)**: an action, task, CLI, runtime, module, package, container image, runner image, shared template or service the build or deployment relies on. Pin what executes or shapes the build, record resolved versions and review updates; hosted runners and platform services still move outside your control.
- **Dependency lock**: exact tool and dependency versions a build used (`scriptDependencies.lock.json`); deployment reads it from the artefact, so changes affect the next build, not old ones.
- **Deployment pointer**: the movable Git tag `deployed/<environment>` recording the last build successfully deployed to a target, used to select validation baselines. Evidence of identity, not a backup.
- **Evidence**: records of what was built, approved, deployed where and verified: build identities, approvals, logs, test results and reports. Keep secrets and personal data out.
- **Gate tag**: in GitHub promotion without enforced reviewers (manual stage ordering), a tag recording a build's success in a stage and required by the next; it records order, not independent approval.
- **Mapping**: a SolutionPackager rule (`Folder`, `FileToFile`, `FileToPath`) injecting built output such as a plug-in assembly or web resource when a solution is packed; ALM4Dataverse component mappings do the same.
- **Pinning**: locking actions, tasks, CLIs, modules, runtimes and shared automation to exact versions or commit SHAs so what runs can't change silently.
- **Pull-request validation**: fast build and check stages run on a pull request with read-only permissions and no artefact publishing, tag movement or deployment side effects. It proves the change builds and passes checks before merge, not that it deploys. See [build process](build-process.md).
- **Release evidence**: the retained proof tying an approved build identity to a target environment and its verification result, such as tags, deployment pointers, approvals, logs, reports and smoke-test results; keep secrets and personal data out of it. See [managing release artefacts](artifact-management.md).
- **Repository configuration warning**: an advisory diagnostic about repository source or `alm-config.psd1`, such as a missing component mapping or unsupported setting, ideally carrying a stable warning ID and documentation link. Fix it or record a narrow, justified, reviewed suppression. See [Review and quality at agent speed](pro-code/review-and-quality.md).
- **Solution map file**: a reviewed SolutionPackager mapping file passed when packing or unpacking that decides which source or built files enter a solution package. Treat it as code; check whether the installed ALM4Dataverse release supports map files before using one.

## Deployment settings, connections and identities

- **Application user**: the Dataverse user record for the pipeline's application identity in each environment, with roles to import solutions. Not the service account that owns and runs flows.
- **Client secret**: a password credential on an Entra app registration, or the certificate credential alternative. Store in CI, scope per environment and rotate before expiry.
- **Connection and connection reference**: a connection is a target's authenticated connector binding; a connection reference is the solution component pointing to one. Deployment supplies the target connection ID, not the record ID; connections are created and shared outside deployment. See [connections and connection references](connections-and-connection-references.md).
- **Deployment settings**: values bridging one artefact and many targets: connection IDs, variable values, process ownership and identity. The **deployment settings file** is Microsoft's plaintext JSON for connection references and environment variables, generated with `pac solution create-settings` and passed to `pac solution import --settings-file`.
- **Entra app registration**: the application definition in Microsoft Entra ID; pipelines authenticate as it via workload identity federation, client secret or certificate.
- **Environment variable (Dataverse)**: a solution component with a schema name, definition and default, whose value is target-specific and supplied at deployment; never put production values or secrets in defaults.
- **Environment-scoped identity**: a distinct principal and application user granted roles in one environment only. Power Platform requests share a central API host, so network rules do not bound a token to one environment; separate principals reduce blast radius. See [deployment identities](deployment-identities.md).
- **Environment value source**: where a target value is read from at deployment - platform variables and secrets, a repository file, or (for secrets) Azure Key Vault - declared in application configuration, with per-environment overrides. Repository files hold values, not secrets. See [settings and secrets](settings-and-secrets.md).
- **Managed identity**: an Azure-managed identity for compute such as a self-hosted agent, with no secret to store; distinct from a plug-in managed identity and unavailable to hosted runners.
- **Plug-in managed identity**: a Dataverse runtime identity for signed plug-ins calling Azure resources, with environment-specific application IDs and federated credentials; not the deployment identity.
- **Process owner (service account)**: a real, licensed Dataverse user, named by a UPN, who owns and activates flows after deployment; needs licences, roles, connection access and group membership; not the application user.
- **Setup identity**: your own interactive account used only while running setup scripts, never at runtime.
- **Shared connection (CMR)**: a CMR connection that routes app requests through a connection proxy using one managed connection instead of each user's credentials. The app declares `allowedActions` per table or action; the proxy enforces those actions, not row-level permissions. See [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).
- **Workload identity federation (WIF)**: Entra trusting a short-lived CI token, so no client secret is stored; also called OpenID Connect federation. Exact issuer, subject and audience must match, so renames can break it.

## Data, assets and hooks

- **Asset**: a repository folder copied into the artefact, typically data, hooks, templates or modules. Listing a hook doesn't copy its script: add it under `assets` or `data`; review assets like code.
- **Configuration data (reference data)**: small structured records the app needs, such as categories and templates. Select deliberately, match by natural key and review diffs; never treat an export as a backup or commit customer data. See [data, assets and hooks](data-assets-hooks.md).
- **Data migration**: moving business records, attachments and history from source systems into Dataverse at cutover; separate from configuration data deployment, with mapping, rehearsal, reconciliation and sign-off. See [data migration and reconciliation](data-migration-and-reconciliation.md).
- **Declarative, imperative and ETL**: declarative data uses matching keys and idempotent upserts for small reference sets; an imperative hook handles transformations or schema transitions; external extract, transform and load (ETL) handles volume, history and scheduling.
- **Deletion marker**: whether removing a record from source ignores, deactivates or deletes it in the target. Removing rows is a production data change; test repeats and process deletions in reverse order.
- **Deployment hook (hook)**: a PowerShell script at a fixed point around export, build or deployment, including bounded data migration during upgrades. Runs with pipeline credentials, must be packaged, repeatable and target-aware, and also runs during validation and IMPORT. See [deployment hooks and scripts](artifacts/deployment-hooks-scripts.md).
- **FetchXML**: the Dataverse XML query language selecting which records an export reads and which a deployment changes.
- **Natural key**: a stable business key matching a logical record between environments rather than a primary key GUID; with upserts it updates records. Where lookups form a cycle, omit one on the first pass.
- **Reconciliation**: comparing source and target counts, control totals, relationships and business assertions to prove migrated data is complete and usable, with an exception register for rejected or corrected records. See [migration rehearsal, cutover and reconciliation](migration-rehearsal-and-reconciliation.md).

## Components, platforms and adjacent technologies

- **Adjacent technologies**: Microsoft cloud services and community tooling that commonly ship with a Power Platform application but sit outside the Dataverse solution model, such as Microsoft Fabric and Power BI workspaces, Azure infrastructure and SharePoint provisioning templates. Managed through the same release contract as solutions. See [adjacent technologies in enterprise ALM](adjacent-technologies.md).
- **Azure infrastructure (Bicep and Terraform)**: Azure resources delivered as code, not solution components. Validate in BUILD, deploy before solution imports with least privilege, keep Terraform state remote and protected; deployment isn't transactional with import. See [Azure infrastructure in ALM](adjacent/azure-infrastructure.md).
- **Canvas app**: a Power Apps app authored in Power Apps Studio and stored as a solution component; source control uses `.pa.yaml` through Power Platform Git integration, and publishing controls when changes can be committed. See [Power Apps canvas apps in ALM](power-apps-canvas.md).
- **Classic Power Pages site**: files and configuration living mostly outside solution metadata. Download and upload with `pac pages download` and `pac pages upload` using per-environment deployment profiles; review deletion manifests and verify afterwards. See [Power Pages sites in ALM](artifacts/power-pages-sites.md).
- **Cloud flow**: a Power Automate workflow. Solution-aware cloud flows use connection references and environment variables, support drafts and publishing, and travel in solutions; non-solution flows use direct connections and have ownership limits. See [Power Automate cloud flows in ALM](power-automate-cloud-flows.md).
- **CMR deployment target**: a named endpoint such as `prod` or `test` within the same CMR environment and governance boundary. A testing target has its own play link and can override data-source bindings, but it does not create a separate environment or data copy.
- **CMR project**: the preview CMR container for a repository, project roles, deployment targets, approvers, deployments and release history. A project currently holds one app at its repository root and is managed through the `ms` CLI.
- **Code App (Power Apps Code App)**: a front-end code project plus Power Platform metadata. Build in CI from pinned tooling, then either patch into the solution before import or publish with `pac code push` after; pick one. See [Power Apps Code Apps in ALM](artifacts/code-apps.md).
- **Code site (Power Pages SPA)**: a single-page-application site built from code, packaged in a solution and uploaded with `pac pages upload-code-site`. No deployment profiles, so keep environment values out of the bundle. See [Power Pages sites in ALM](artifacts/power-pages-sites.md).
- **Copilot Managed Runtime (CMR)**: Microsoft-managed hosting and governance for line-of-business apps built through Copilot Cowork, Copilot Studio apps, Copilot Code, the CMR SDK/CLI or third-party tools. Apps inherit Entra authentication and tenant policies and use Git-backed builds, deployment targets, approvals and release history. See [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).
- **Copilot Studio agent**: an agent authored in Microsoft Copilot Studio, packaged as a solution component and promoted through environments with connection references and environment variables; channels, sharing, authentication and telemetry remain partly environment-specific. Local definition authoring and deployment through the preview `msagent` CLI is distinct from CMR app deployment. See [Copilot Studio agents in ALM](copilot-studio-agents.md).
- **Custom connector**: a Power Platform connector wrapping an API definition, security settings and policies for apps, flows and agents. It belongs in its own solution deployed before consuming solutions, with environment-specific host and auth supplied through environment variables and Key Vault-backed secrets. See [custom connectors and API integrations](artifacts/custom-connectors.md).
- **Desktop flow (RPA)**: a Power Automate flow that automates Windows applications on a machine or machine group; travels in a solution, while machine runtime, connections, credentials and unattended capacity remain environment dependencies. See [desktop flows and RPA in ALM](artifacts/desktop-flows-rpa.md).
- **Dataflow**: a Power Query refresh definition that loads external data into Dataverse tables; its definition travels in a solution, but connection credentials, incremental refresh and linked-dataflow connections must be fixed in the maker portal after import. See [Power Platform dataflows in ALM](power-platform-dataflows.md).
- **Fabric deployment pipelines**: built-in Fabric stage promotion for workspaces; adds stages and deployment history, but may not fit custom gates or multi-asset releases, so evaluate as comparison context. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **Fabric Git integration**: connecting a Fabric workspace to an Azure DevOps or GitHub repository so item source is committed; it is source capture, not approval, packaging or deployment evidence. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **Fabric workspace and items**: a Microsoft Fabric workspace is the container for capacity-backed items such as lakehouses, warehouses, notebooks, semantic models, reports and data pipelines. In ALM they are workspace-scoped and deploy from Fabric Git-format folders rather than solution packages, with target workspace IDs and parameter values supplied per environment. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **Harness (Copilot Studio)**: the runtime layer between the AI model and an agent's configuration that decides what context, tools and steps to use. Current harnesses include Microsoft Copilot, Customer Conversation and standard; the harness affects capabilities, billing and upgrade behaviour. See [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md).
- **Microsoft Copilot harness**: Copilot Studio's reasoning-heavy harness, formerly named the GitHub Copilot harness until the October 2026 rename; supports skills, memory, workflows, MCP servers and connected agents, uses usage-based Copilot Credits and is distinct from the GitHub Copilot coding assistant. See [Copilot Studio harnesses and model lifecycle](copilot-studio-harnesses.md).
- **Plug-in and custom control**: compiled Dataverse components such as a plug-in assembly, plug-in package or Power Apps Component Framework control, built from source, signed where required and mapped into the solution; managed identity values come per environment. See [plug-ins, custom controls and managed identities](artifacts/plugins-controls-identities.md).
- **PnP template (SharePoint)**: a provisioning template for SharePoint lists, pages, web parts and terms, applied with PnP PowerShell against a target site URL supplied per environment; versioned in source, validated in BUILD and verified on the site. See [SharePoint templates and site artefacts in ALM](adjacent/sharepoint-templates.md).
- **Power BI project (PBIP)**: Microsoft authoring format storing semantic model and report definitions as reviewable Fabric Git-format source files; environment values still need parameterisation and publishing definitions doesn't refresh data. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **Web resource**: a solution component containing JavaScript, CSS, HTML or images, often built from a front-end project. Build from a lockfile, map only required output into the solution and keep runtime endpoints outside the bundle. See [web resources and bundled front-end assets](artifacts/web-resources-frontend.md).

## Testing, validation and recovery

- **Backup and restore**: backups default to seven days (28 in production managed environments). Restores target a sandbox matching the managed property; restoring production means switching it to sandbox and back, after which flows are off and connections need reauthorising. A deployment artefact isn't a backup.
- **Deployment validation**: installing the built package, hooks included, into a real validation environment to prove it imports or upgrades. It mutates the environment, so use a disposable target or serialise builds; it doesn't prove users can work.
- **End-to-end (UI) test**: automated or manual testing of user journeys. Playwright samples cover canvas and model-driven apps, custom pages and Gen UX; Test Studio is a low-code canvas option. Focus on high-value journeys.
- **Forward fix**: correcting a failed release with a new reviewed and approved build while keeping newer data and platform changes; often safer than undoing an upgrade or migration.
- **Recovery**: the planned response to a failed or damaging change: forward fix, conditional redeploy, restore or rebuild. Each restores a different state and has limits.
- **Redeploy**: installing an earlier retained build into a target; it may not downgrade solutions, remove later components or reverse data migrations, so isn't a guaranteed rollback.
- **Rollback**: the idea that a release can be undone cleanly. Dataverse solutions upgrade in place, removed components don't return and migrations move data; choose forward fix, restore or rebuild deliberately.
- **Solution Checker (PAC Solution Checker)**: static analysis of packed solutions against Microsoft's rules for web resources, plug-ins, flows and Power Fx. Passing doesn't prove behaviour or guarantee import; in ALM4Dataverse the build can fail at or above a configured severity threshold.
- **Static analysis**: inspecting code or a package against rules without running it. Compile-time analysers see your source during build; Solution Checker sees the packed solution. Neither proves behaviour — pair them with tests.
- **Test data**: synthetic or approved data for tests, seeded through scripts, CMT schemas, `pac data` or hooks; keep it out of production artefacts and avoid unapproved personal data. See [test data, validation environments and quality gates](test-data-and-quality-gates.md).
- **Test double**: a stand-in for a real dependency in a unit test, such as an in-memory fake Dataverse service (Fake4Dataverse, FakeXrmEasy) answering Organization service calls. Fast and repeatable, but it proves your logic against your model of Dataverse, not Dataverse itself. See [unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md).
- **UAT (user acceptance testing)**: business users verifying the solution against real tasks and acceptance criteria in a UAT environment; sign-off names the exact build identity.
- **Unit test**: testing custom code in isolation, such as .NET with a fake Dataverse context (Fake4Dataverse or FakeXrmEasy) or JavaScript and TypeScript runners; fast enough for every commit, paired with integration tests. See [unit testing, test doubles and static analysis](unit-testing-and-static-analysis.md).
- **Validation**: asking whether the artefact will build, import and upgrade in a compatible environment. Testing asks whether behaviour matches expectations; deployment success only says automation finished.

## Governance, security and supply chain

- **AI coding agent**: an AI assistant that can read scoped context, propose plans and changes, and call registered tools or prepare source edits. It is an actor with limited delegated access, not an owner or approver; generated change still follows review, build and approval. See [AI-assisted delivery](ai-agents-in-delivery.md).
- **Auditing**: Dataverse auditing records changes and access where enabled; Power Platform admin activity logs in Microsoft Purview capture environment lifecycle and setting changes. Combine with platform logs to connect approvals to changes.
- **Confirmation fatigue**: reduced attention when repeated prompts train people to approve without assessing the action. A confirmation is useful only for decisions the person can judge; limit scope and automate verification instead. See [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md).
- **Data loss prevention (DLP) policy**: a Power Platform policy defining which connectors can be used together and which endpoints are allowed. Check solutions against target policies; tightening one can break running apps.
- **Least privilege**: giving people and pipeline identities only the access their role needs; start Dataverse roles from real needs and test narrow roles against every enabled operation.
- **MCP (Model Context Protocol)**: a standard interface that exposes tools and context to AI assistants and agents. Treat each server and client as a supply-chain dependency: scope its access, prefer loopback and a per-session token locally, and review updates. See [AI-assisted delivery](ai-agents-in-delivery.md).
- **Protection rules and environment approvals**: GitHub environment protection (required reviewers, wait timers, branch or tag policies) and Azure DevOps approvals and checks; they gate deployment and secret access, and depend on plan.
- **Residual risk**: risk that remains after controls are applied. Accept it explicitly with a named owner, scope and review date rather than treating a prompt click as proof it does not exist. See [Security when AI agents and new contributors join](pro-code/security-with-ai-agents.md).
- **Runner**: the machine executing pipeline jobs. Hosted runners are short-lived and platform-maintained; self-hosted runners add credential and file-persistence risk, so isolate them by trust level.
- **Security assignment**: applying roles, column security profiles and owner-team membership to principals after deployment, as assignment configuration does; it doesn't create users, teams, roles or connections, and broad rules need care. See [security roles, teams and assignments](artifacts/security-roles-assignments.md).
- **Security role**: a set of Dataverse privileges defining what a user or application user can do; definitions can ship in a solution, while assignments depend on principals in each environment.
- **Supply-chain security**: protecting everything that influences what a pipeline runs and deploys: source, review, workflows, hooks, dependencies, secrets, runners and artefacts. AI assistants, helpers and MCP tools extend that boundary. The pipeline is part of the security boundary.
- **System Administrator (and System Customizer)**: broad Dataverse roles standard setup grants a deployment application user; avoid them for makers, approvers or pipelines where narrower roles work, and verify roles per environment.
- **Tool allowlist**: the explicit set of tools, endpoints or actions an assistant, agent or scoped user may call; unlike a prompt, it still applies when someone clicks through without reading. See [Identity, access and trust boundaries for AI tooling](pro-code/identity-and-trust.md).
- **Trust boundary**: a point where code or authority passes between control contexts, such as a commit entering a pipeline job or the pipeline authenticating to Entra and Dataverse; each needs a control and record.

## Platforms, scaling and tooling

- **ALM Accelerator for Power Platform**: a deprecated Microsoft accelerator with no new features and issues no longer reviewed; existing use is a migration consideration, not a target design for new projects.
- **ALM4Dataverse**: MIT-licensed open-source implementation of repository-based Power Platform delivery on Azure DevOps or GitHub Actions, configured through `alm-config.psd1` and the `alm4d` CLI. The primary enterprise implementation route this guide uses and recommends; your team still owns repositories, identities, platform permissions, tests, hooks, retention, recovery and branch policies. See [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md).
- **Azure DevOps**: Microsoft's suite of Azure Boards, Azure Repos and Azure Pipelines; a platform ALM4Dataverse runs on and the basis for custom pipeline alternatives, with setup requiring the organisation and Dataverse environments in one Entra tenant. Azure Pipelines supplies environments, approvals, artefacts and retention.
- **Choosing an approach**: selecting between ALM4Dataverse, a custom pipeline route and non-enterprise options for a given team and platform boundary. Approach choice is separate from platform choice. See [choosing an approach](choosing-an-approach.md).
- **Custom Azure DevOps pipeline**: an alternative to ALM4Dataverse, assembled from Azure Pipelines YAML, Power Platform Build Tools or `pac` and your own shared templates for build identity, ordering, target settings, hooks and evidence. You build and maintain the delivery layer. See [approaches compared](approach-comparison.md).
- **Custom GitHub Actions workflow**: an alternative to ALM4Dataverse, assembled from GitHub Actions workflows, `microsoft/powerplatform-actions` or `pac`, and your own reusable workflows for build identity, ordering, target settings, hooks, plan-aware gates and evidence. You build and maintain the delivery layer. See [approaches compared](approach-comparison.md).
- **Dataverse**: Microsoft's data platform behind Power Platform and Dynamics 365 customer engagement apps; each environment holds at most one Dataverse database.
- **Dataverse Web API**: the OData endpoint for Dataverse records, solutions and messages from scripts, hooks, tests and pipelines; the Organization service is the .NET SDK alternative.
- **Fabric CLI (`ms-fabric-cli`, `fab`)**: Microsoft's command-line interface for Fabric workspaces. Runs workspace deployments with `fab deploy`, backed by fabric-cicd; ALM4Dataverse pins its version and passes the target environment name. Deploys definitions only, not data. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **fabric-cicd**: Microsoft open-source Python library that automates Fabric and Power BI workspace item deployment and `$ENV:` parameter replacement; the engine behind `fab deploy`. Pin the package; in custom routes you own orchestration, approvals, evidence and packaging. See [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md).
- **GitHub**: Git hosting and CI platform offering Actions, Releases, environments, rulesets, CODEOWNERS and secret scanning; private repository approval features depend on the plan.
- **GitHub Actions**: GitHub's CI/CD workflows; ALM4Dataverse generates workflow files, and composite actions receive only explicitly mapped secrets.
- **GitHub Actions for Microsoft Power Platform**: Microsoft's first-party actions for exporting, packing, importing, checking and administering Power Platform solutions and environments.
- **GitHub Release**: a tagged release with optional assets; ALM4Dataverse attaches `artifacts.zip` and checker reports to a prerelease Release and prefers that asset when deploying.
- **Low-code**: building apps, flows and agents mainly in visual designers and declarative configuration. It remains a productive way to deliver and coexists with pro-code in a shared lifecycle. See [Why pro-code with AI agents is different](pro-code/why-pro-code-with-ai-agents.md).
- **PAC CLI (Power Platform CLI, `pac`)**: Microsoft's command-line tool for exporting, importing, packing, unpacking, checking and versioning solutions, plus data, environments, Power Pages and code apps.
- **Pro-code**: building and changing an application through source files, code projects, scripts, YAML or XML definitions and tested build steps, usually reviewed in Git. AI coding agents can speed authoring and help teams without a coding background contribute, but do not remove the need for review, skills support and release controls. See [The pro-code shift](pro-code-shift.md).
- **Power Platform Build Tools**: Microsoft's Azure DevOps extension and tasks for export, pack, import, checker, environment, data and portal operations; uses service connection authentication and supports client secrets.
- **Pipeline YAML**: Azure DevOps or GitHub-specific declarative workflow configuration for triggers, jobs, stages, conditions, matrices, approvals and permissions. Suits orchestration; complex data loops and transforms belong in reviewed scripts called from it. See [Composing delivery actions](composing-delivery-actions.md).
- **Power Platform ToolBox**: a desktop host for Power Platform tools, including the ALM4Dataverse setup tool and the Rnwood PowerShell scripting workspace; interactive and onboarding tooling, not a pipeline step. XrmToolBox is the older community desktop host for similar plugins.
- **Rnwood.Dataverse.Data.PowerShell**: the ALM4Dataverse project's open-source PowerShell module for Dataverse solutions, metadata, records, security and configuration operations. Solution cmdlets read package and target state, import or stage upgrades and promote them; pin the module version, use non-interactive scoped authentication and test scripts before running them in a pipeline. See [Composing delivery actions](composing-delivery-actions.md).
- **Platform choice**: deciding whether ALM4Dataverse runs on Azure DevOps or GitHub Actions, based on plan limits, runners, approval features, storage and cost; distinct from choosing an approach. See [choosing Azure DevOps or GitHub for ALM4Dataverse](choosing-azure-devops-or-github.md).
- **Scaling across repositories**: keeping many application repositories thin and pinned to one shared implementation, so platform owners upgrade lifecycle behaviour deliberately while application teams own their configuration, values and hooks. See [scaling ALM across repositories and projects](scaling-across-repositories.md).
- **SolutionPackager**: Microsoft's tool that unpacks a Dataverse solution zip into source files and packs them back, applying mappings; PAC CLI wraps the same packing model.

## ALM4Dataverse configuration and operations

These are the words ALM4Dataverse's configuration and generated files use.

- **alm4d CLI**: ALM4Dataverse's command-line interface for version-aware setup pinning, configuration edits (value sources, deployment assurance, CMR apps, Fabric workspaces), validation and operations. Use it instead of hand-editing generated files.
- **`alm-config.psd1` and APPLY-CONFIG**: the application repository's non-secret configuration, merged over defaults, declaring solutions, branches, assets, hooks, data, checks and pinned tools. Setup and APPLY-CONFIG generate workflow and pipeline files; edit configuration and regenerate rather than hand-editing.
- **BUILD**: packs a source commit into a numbered immutable artefact: managed and unmanaged solution zips, assets and data, a deployment scripts snapshot, a dependency lock and `build-version.json`. It optionally runs Solution Checker and deployment validation; DEPLOY never runs it.
- **COMPARE and Environment Analysis**: a read-only **PREVIEW** workflow comparing a target with its last deployed and proposed builds for drift and impact. It runs no hooks, changes nothing, marks some areas unassessed and is evidence, not a simulation.
- **DEPLOY**: installs a successful build into targets in configured order, never rebuilding. It applies target settings, connections, process ownership, security assignments, infrastructure and hooks; managed packages are the default, with unmanaged deployment chosen per solution where needed.
- **EXPORT**: copies configured solutions, and optional data, sites or templates, from development into a branch, increments changed solution versions and commits. It owns `solutions/`, so hand edits are lost on the next export.
- **Generated workflow or pipeline file**: the small file in the application repository that starts an operation and passes settings to the shared implementation; setup generates it, so keep it generated.
- **Guided setup**: interactive setup that discovers solutions, values and identities and writes configuration and generated workflow and pipeline files. In ALM4Dataverse it is version-aware, previews before applying, and never needs to display saved secrets.
- **IMPORT**: builds the current branch and installs it unmanaged into the development environment to seed or synchronise it. Deployment hooks run here too, so they must be repeatable and target-aware.
- **Shared repository and ref**: the shared automation source named by `repository` and `ref` in configuration; pin a release tag or commit for reviewed adoption. Azure DevOps setup imports a copy; GitHub references it directly.

## Acronyms and abbreviations

- **ALM**: application lifecycle management.
- **API**: application programming interface.
- **BYOK**: bring your own key, supplying your own model endpoint, model and API key to an AI assistant instead of using a hosted subscription; keep the key in protected storage and out of source and logs.
- **CI/CD**: continuous integration and continuous delivery or deployment.
- **CLI**: command-line interface.
- **CMR**: Copilot Managed Runtime, Microsoft's managed app hosting and governance platform; distinct from Copilot Studio agents even where the tools overlap. See [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md).
- **CMT**: Configuration Migration Tool.
- **DLP**: data loss prevention.
- **ETL**: extract, transform and load.
- **GUID**: globally unique identifier; primary keys can differ between environments for the same logical record.
- **MCP**: Model Context Protocol, an interface for exposing tools and context to AI assistants and agents; scope its access and treat servers and clients as supply-chain dependencies.
- **OIDC**: OpenID Connect, the token standard behind workload identity federation; GitHub jobs request a token with `id-token: write`, while Azure DevOps uses a federated service connection.
- **PAC CLI**: Power Platform CLI, invoked as `pac`.
- **PCF**: Power Apps Component Framework, used for custom controls.
- **PR**: pull request.
- **RBAC**: role-based access control; Azure RBAC and Power Platform API RBAC roles scope what a service principal can do.
- **RPA**: robotic process automation, as in Power Automate desktop flows.
- **SDK**: software development kit, as in the CMR SDK.
- **SemVer**: semantic versioning, the `MAJOR.MINOR.PATCH` scheme behind build versions such as `2.1.42-main`.
- **SPA**: single-page application, as in Power Pages code sites.
- **SPN**: service principal, the Entra application identity a pipeline service connection authenticates as; appears in task inputs such as `PowerPlatformSPN`.
- **UAT**: user acceptance testing.
- **UPN**: user principal name, a sign-in name such as `svc-dataverse@contoso.com`.
- **WIF**: workload identity federation, also called OpenID Connect (OIDC) federation.
- **XML**: the markup language of the classic solution layout and FetchXML.
- **YAML**: the configuration and solution source format used by pipeline definitions and Dataverse Git integration.

## References and implementation resources

- [ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm), [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) and [Solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm) — Microsoft's lifecycle and solution model.
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm) and [Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview) — layering and native source control context.
- [SolutionPackager](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Power Platform CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) — packing, unpacking and `pac` commands.
- [Power Platform Build Tools](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tools) and [GitHub Actions for Microsoft Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-actions) — platform tasks and actions.
- [Deployment settings files](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools), [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) and [Application users](https://learn.microsoft.com/en-us/power-platform/admin/manage-application-users) — target configuration and identities.
- [Configuration Migration Tool](https://learn.microsoft.com/en-us/power-platform/admin/manage-configuration-data), [Back up and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments) and [Copy an environment](https://learn.microsoft.com/en-us/power-platform/admin/copy-environment) — data movement, recovery and disposable targets.
- [Managed environments](https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview), [Data loss prevention](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention), [Azure Pipelines approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) and [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) — governance and gates.
- [ALM configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/), [Git tag catalogue](https://alm4dataverse.github.io/stable/config/git-tags/) and [Responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) — ALM4Dataverse settings, tags and boundaries.

## Related reading

- [The pro-code shift](pro-code-shift.md)
- [Enterprise ALM for Power Platform: Using ALM4Dataverse](overview.md)
- [Foundations](foundations.md)
- [Power Platform ALM principles and assessment](principles.md)
- [Power Platform environment roles and topology](environment-topology.md)
- [Designing Power Platform solutions and branching models](solutions-and-branching.md)
- [Solution layers, publishers and component inclusion](artifacts/solution-layers-and-component-inclusion.md)
- [Source control and repository structure](repository-structure.md)
- [Branches, reviews and repository hygiene](branches-and-reviews.md)
- [Power Platform ALM approaches compared](approach-comparison.md)
- [Choosing an approach](choosing-an-approach.md)
- [Scaling ALM across repositories and projects](scaling-across-repositories.md)
- [Composing delivery actions: YAML, PAC CLI and PowerShell](composing-delivery-actions.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Building releases reproducibly](build-process.md)
- [Managing release artefacts](artifact-management.md)
- [Settings, values and secrets](settings-and-secrets.md)
- [Deployment identities and authentication](deployment-identities.md)
- [Connections and connection references in ALM](connections-and-connection-references.md)
- [Data, assets and hooks](data-assets-hooks.md)
- [Dataverse data migration and reconciliation](data-migration-and-reconciliation.md)
- [Deployment hooks and scripts](artifacts/deployment-hooks-scripts.md)
- [Testing and validation](testing-validation.md)
- [Approvals and promotion](approvals-and-promotion.md)
- [Release cadence, release trains and feature flags](release-cadence-and-feature-flags.md)
- [Recovery](recovery.md)
- [Components and platforms](components-and-platforms.md)
- [Custom connectors and API integrations](artifacts/custom-connectors.md)
- [Security roles, teams and assignments](artifacts/security-roles-assignments.md)
- [Microsoft Copilot Studio agents in ALM](copilot-studio-agents.md)
- [Copilot Managed Runtime apps in ALM](copilot-managed-runtime.md)
- [Power Apps canvas apps in ALM](power-apps-canvas.md)
- [Power Automate cloud flows in ALM](power-automate-cloud-flows.md)
- [Adjacent technologies in enterprise ALM](adjacent-technologies.md)
- [Microsoft Fabric and Power BI in ALM](adjacent/fabric-and-power-bi.md)
- [Power Platform ALM operations and security](operations.md)
- [Release supply chain security](release-supply-chain.md)
- [Governance and operations](governance-and-operations.md)
- [Anti-patterns](anti-patterns.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
