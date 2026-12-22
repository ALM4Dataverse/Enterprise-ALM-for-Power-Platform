# Repository guidance

This repository is the source for **Enterprise ALM for Power Platform: Using
ALM4Dataverse**, a separate documentation section published at
[alm4dataverse.github.io/enterprise-alm-for-power-platform](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/).
The docs-site shell, navigation, landing page, stylesheet, logo/favicon/social card
integration, ebook builder and publishing workflows live in
`ALM4Dataverse/alm4dataverse.github.io`.

## Audience and voice

- Write as Rob Wood (`rnwood.co.uk`): a practical, well-informed, opinionated technical
  guide, not marketing copy, a neutral corporate manual or a list of notes.
- Use British English throughout prose and headings. Examples: behaviour, customisation,
  organisation, prioritise, recognise, analyse, licence (noun) / license (verb), centre,
  whilst, labelled, modelling, travelling, cancelled, judgement, defence, optimise,
  minimise, summarise, emphasise, practise (verb) / practice (noun), programme and
  catalogue. Use **artefact** / **artefacts** in prose and headings, but preserve literal
  filenames, URLs, config keys, commands and official product or reference titles
  (`artifacts.zip`, `alm-config.psd1`, `pac`, `SolutionPackager`, Power Platform Pipelines,
  Microsoft Entra ID and similar).
- Write directly to the reader as **you**. Use contractions naturally (don't, can't,
  won't, isn't, it's, you'll, I've, that's) and short, punchy sentences where they help.
  Occasional first person is welcome when sharing practical experience ("I've seen",
  "I'd", "my view"); it should sound like the author, not a generic assistant.
- Explain why a topic matters in real life: the failure it prevents, the mess it causes,
  who ends up fixing it and what evidence survives. Use rhetorical questions to head off
  reader objections. Avoid hype, fear-driven warnings, filler and AI-style phrasing
  ("delve", "leverage", "landscape" as filler, "it's important to note").
- Assume a technical reader who knows Dataverse concepts, but explain acronyms and
  product-specific terms on first use.
- Give every page a clear through-line: why it matters, how to decide, how the routes
  differ, what can go wrong and where to read the official detail.
- Do not repeat the authorship or perspective note on inner pages. The author link and
  perspective note belong only on the guide landing page (and the generated ebook cover and
  front matter); chapters should show the guide's perspective through their content without
  announcing it.
- Never refer to configuration sections as "tabs" in reader-facing prose.
- Never use the words "provider" or "caller" in guide prose: name Azure DevOps or GitHub,
  the platform, or generated workflow and pipeline files as appropriate.

## Editorial position and factual boundaries

- The guide is titled **Enterprise ALM for Power Platform** with subtitle **Using
  ALM4Dataverse**. **ALM4Dataverse** is the primary enterprise implementation route this
  guide uses and recommends. Explain why: it is a maintained shared implementation of
  reviewable source, numbered build-once artefacts, dependency-ordered deployment, target
  settings, connections and identities, configuration data, assets, hooks, validation,
  Fabric/Bicep/PnP support, setup/CLI and preview comparison. Keep its own responsibilities
  and limits explicit; honesty about those limits is part of the recommendation.
- **Split of labour with ALM4Dataverse docs.** This guide carries concepts, best
  practices and why, technology-independent first, plus each chapter's short
  ALM4Dataverse approach. Detailed feature behaviour — options, precedence, edge cases,
  commands and worked examples — belongs in ALM4Dataverse product documentation and is
  linked from the guide with `stable/` URLs; ALM4Dataverse detail pages link back to
  the guide chapters for the concepts. If a guide addition needs more than an approach
  note, write the detail in ALM4Dataverse docs first (or link the page that already
  carries it) instead of expanding the chapter.
- Custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives.
  Explain what platform primitives they give natively and what a team would have to
  build or maintain. The own-pipelines section is brief and platform-specific, with real
  snippets where they help; it is not a parallel tutorial.
- Power Platform Pipelines and manual export/import do not fit enterprise ALM. Keep them
  comparison and context only, never configuration sections or an implementation route,
  and use [`approach-comparison.md`](docs/approach-comparison.md) as the base comparison
  instead of repeating the argument throughout the guide. Dataverse Git integration is
  comparison and context only where relevant.
- Cover the scaling problem where it matters: many application repositories with copied
  or bespoke pipelines become many large, divergent codebases to maintain, with repeated
  upgrades, inconsistent evidence and duplicated expertise. ALM4Dataverse keeps application
  repositories thin and pins one shared implementation by `repository` and `ref`.
  `docs/scaling-across-repositories.md` owns the detailed treatment.
- State limitations, licensing or plan requirements, preview status and deprecated tools
  explicitly. Do not invent capabilities, dates, limits or links, and do not claim any
  model is universally best.
- Point to official Microsoft Learn, Azure DevOps, GitHub, Entra, PAC CLI and Power
  Platform references. Do not cite forum threads in user-facing docs; research evidence
  belongs in pull request descriptions.
- Never put credentials, tokens, real tenant, environment or user identifiers in source,
  docs, diagrams, examples or ebooks. Use reserved or synthetic values only.

## Keeping the guide and the product in step

- Treat the released ALM4Dataverse tag, its CLI schema, configuration reader, generated
  files and runtime as the evidence for product claims. Check the version behind
  `stable/` and record it in the PR. A proposal, demo or open PR isn't a preview.
  External coding agents use `AGENTS.md` and the CLI; don't imply that guided setup
  hosts a coding assistant. Check captions and generator text as well as prose.
- Distinguish platform behaviour, the shared implementation's policy and the team's
  decision. Verify who acts, defaults, opt-ins, effects on failure and the evidence
  that survives. If the team must build a control, say so. A custom pipeline
  example mustn't be attributed to the framework.
- Follow each edited configuration link as a reader. Does it show the actual editor,
  key or operation? Check for a return link from the product task to the decision
  here. Coordinate changes in the product and docs-site repositories where needed.
  Keep URLs stable; link to the released procedure rather than duplicating it.
  Run `python scripts/check-docs.py --product-root ../ALM4Dataverse` against the
  paired checkout to check the links and selected two-way reader journeys offline.
- Follow the case-service example through the affected chapters. Build 184 replaces
  183, the faulty owner mapping is a rehearsal fixture, the production import times
  out, and the operator reconciles receipts before replay. A change to shipped
  content needs a new build. Keep build numbers distinct from platform run IDs.
- Prefer three useful Related reading links: a prerequisite, the next decision and
  a likely failure. Include a snippet only if it demonstrates this chapter's
  control. State assumptions, check task inputs against the pinned tool and test
  the failure case. A YAML parser cannot validate a deployment gate.

## Guide architecture and section intent

The guide has seven sections plus a start-here overview. Keep each section's
intent distinct:

- `overview.md` - start here. The guide's purpose, opinionated position, reading paths, a
  complete map of every page and scope/exclusions. No separate quick-answers or
  choose-a-route pages.
- **The pro-code shift** - `pro-code-shift.md` landing, plus plain-language briefing pages
  under `pro-code/`: why pro-code with AI agents is different, one source of truth, teams
  without a pro-code background, review and quality, identity and trust, security with AI
  agents and the team operating model. Written for teams and their leads without assuming
  a pro-code background; it explains challenges, decisions and habits, links to technical
  chapters for standard software engineering detail, and never labels itself an executive
  or board briefing. Use "team" not "board" in this section. Each non-landing briefing
  page concludes with short **Configuring in ALM4Dataverse** and **Implementing this in
  your own Azure DevOps or GitHub pipelines** sections following the chapter pattern.
- **Foundations** - `foundations.md` landing. Decisions before tooling: principles and
  ownership, environments and topology, solutions and branching, source control and
  repository structure, branches and reviews, platform choice, why ALM4Dataverse and how
  alternatives compare, alternatives/coexistence/migration, and scaling across
  repositories.
- **Delivery lifecycle** - `delivery-pipeline.md` landing. The path from reproducible
  builds and composing delivery actions through artefacts and evidence, target settings
  and identities, data and hooks, testing, approvals, release cadence and recovery.
- **Components and platforms** - `components-and-platforms.md` landing. Playbooks for how
  a component or platform surface changes the release contract: solutions and solution
  layers, publishers and component inclusion, connectors, plug-ins/controls, web
  resources, Code Apps, Power Pages, desktop flows, canvas apps, cloud flows, Copilot
  Studio agents (including harness quirks) and Copilot Managed Runtime.
- **Adjacent technologies** — `adjacent-technologies.md` landing. Fabric and Power BI,
  Azure infrastructure and SharePoint templates managed alongside solutions.
- **Operations and security** - `operations.md` landing. AI-assisted delivery and agent
  trust boundaries, release supply-chain security, governance and operations after go-live.
- **Reference** — `reference.md` landing. Consolidated anti-patterns, tools and building
  blocks catalogue, and glossary.

## Page contract

- One H1 per page and a unique 140-160 character frontmatter `description`.
- Sentence-case H2/H3 headings and no skipped heading levels.
- Keep pages focused: aim for roughly 1,200-2,200 words. Split narrative pages that grow
  beyond about 2,500 words into focused sibling pages. Reference lists, the consolidated
  anti-patterns guide and the glossary may be longer because they are lookup material.
- **Chapter pages** start with the general explanation of techniques and trade-offs,
  then include exactly one configuration section and one own-pipelines section using
  these headings. There are no capability/extension comparison sections anywhere in
  the guide; route comparison lives only in the general parts of
  `approach-comparison.md` and `choosing-an-approach.md`:

```markdown
## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

What ALM4Dataverse does during EXPORT, BUILD and DEPLOY, then: each item to process
needs to be added in guided setup at the step or editor path (or the specific keys in
`alm-config.psd1`). Topic quirks, limits and preview status. End with
"For more information see <link>" to the ALM4Dataverse detail page. Topic-specific
options only — no catalogues, step sequences or code blocks.

## Implementing this in your own Azure DevOps or GitHub pipelines

Brief, platform-specific mechanics for building the same controls in a custom
Azure DevOps pipeline or GitHub Actions workflow, with short YAML snippets where
they genuinely help. Where the platform makes full automation unrealistic, say
so and give key points only.
```

  - Do not use `=== "..."` approach blocks or old three-way implementation tabs.
  - Keep the `id="how-alm4dataverse-approaches-this"` anchor in the ALM4Dataverse section.
  - **The chapter teaches; ALM4Dataverse docs configure.** The general part must stand
    alone, technology-independent first: why it matters, how to decide, failure modes and
    best practice, with product names only where the technique needs an example. The
    configuration section is a short note: aim for 60-120 words, with a hard
    limit of 150 words including any code, and never longer than the general explanation.
    It contains only (1) what ALM4Dataverse does during EXPORT, BUILD and DEPLOY in 1-3
    sentences, (2) the guided-setup path (step or editor name) where each item to process
    is added, (3) the specific options/values to set for this topic, with `alm-config.psd1`
    underneath, (4) topic quirks, limits and preview status, and (5) a closing
    "For more information see <link>". Keep options topic-specific — a handful that matter,
    not catalogues, naming schemes, step sequences, version histories, code samples longer
    than about three lines, or anything beyond what a reader needs to configure this topic. The
    full contract belongs in ALM4Dataverse product documentation
    (`https://alm4dataverse.github.io/stable/...` links), reached from the section.
    Setup walkthroughs belong there too, not in this guide: there is no setup chapter
    and chapters must not link to one. No fenced code blocks in configuration sections.
    `scripts/check-docs.py` enforces the 150-word limit, the code-block ban, and that
    every configuration section names guided setup and `alm-config.psd1`; a section
    that needs more belongs in ALM4Dataverse docs, or the topic belongs in its own
    sibling chapter whose general part carries the concepts.
  - **Own-pipelines section.** Every chapter also has
    `## Implementing this in your own Azure DevOps or GitHub pipelines`: brief but
    substantive, platform-specific mechanics for building the same controls in a
    custom Azure DevOps pipeline or GitHub Actions workflow, covering both
    Azure DevOps and GitHub. Short YAML snippets belong here (valid YAML, placeholders clearly
    marked) and only here - never in configuration sections. Keep prose to at most
    350 words excluding snippets (`scripts/check-docs.py` enforces this and that
    both Azure DevOps and GitHub are named). Where the platform makes a topic genuinely hard to
    automate (manual portal edits, identity limits, bespoke reporting), give key
    points only and admit it plainly; never invent a snippet that pretends a
    manual step is automatable.
- **Section landings and reference pages** (`overview.md`, `pro-code-shift.md`,
  `foundations.md`, `delivery-pipeline.md`, `components-and-platforms.md`,
  `adjacent-technologies.md`, `operations.md`, `reference.md`, `anti-patterns.md`,
  `tools-and-building-blocks.md`, `glossary.md`) are exempt from the
  configuration/own-pipelines contract. Keep them focused on orientation, signposting,
  lookup or catalogue material with no repeated chapter boilerplate.
  `scripts/check-docs.py` enforces this distinction.
- **Briefing pages** (`pro-code-shift.md` and `pro-code/*.md`) are a plain-language team
  briefing type, not separate from the chapter rules. They have one H1, a 140-160
  character description, 400-2400 words, `## The short version` (non-landing pages),
  `## Questions for your team` (non-landing pages), and, after those questions, the same
  short `## Configuring in ALM4Dataverse` (with anchor, at most 150 words, guided-setup
  path and `alm-config.psd1`) and `## Implementing this in your own Azure DevOps or GitHub
  pipelines` (at most 350 prose words, both platforms named) sections as chapters. Code
  blocks are allowed only in own-pipelines sections, not earlier briefing prose. Each
  non-landing page needs at least two visuals and the landing at least one route diagram;
  every image carries informative alt text and a numbered caption. They link to the
  technical chapters where standard software engineering concepts and ALM4Dataverse
  approaches are covered. Use plain language, define terms on first use, write for teams
  and their leads, use "team" not "board", and never label the section an executive
  briefing. `scripts/check-docs.py` enforces the briefing rules.
- Setup detail belongs in ALM4Dataverse documentation, not in this guide (there is no
  setup chapter). Chapter configuration sections name the guided-setup path and the
  options to set, link to that detail, and add only short, topic-specific approach
  notes, quirks and limits. Naming the relevant ALM4Dataverse capabilities and tools is
  welcome there, with explicit **PREVIEW** or experimental status and a link to product
  documentation for detailed behaviour.
- End every page with `## References and implementation resources` and
  `## Related reading`, in that order.
- Use callouts sparingly for key controls and practical warnings; do not use them for
  ordinary paragraphs.
- Internal page links are relative paths from the link source (for example
  `principles.md`, `artifacts/custom-connectors.md`, `adjacent/fabric-and-power-bi.md`,
  or `../principles.md` from a subfolder). Links to ALM4Dataverse documentation use the
  published versioned site URL (`https://alm4dataverse.github.io/stable/.../`) rather than
  a source-repo path; where a newly merged feature is not yet on the published site, use
  the official ALM4Dataverse repository source document and say so if needed. Verify
  anchors exist; HTML `id` anchors are valid targets and `scripts/check-docs.py` recognises
  them.
- Do not add unverified external URLs. Reuse official references already in the guide
  where possible and check any new link resolves before committing.
- Every diagram has informative alt text and a numbered caption.

## Glossary

- `docs/glossary.md` is the in-site reference glossary. Do not link readers to the
  external ALM4Dataverse glossary.
- Add every new term, acronym or overloaded word introduced in the guide to the glossary,
  in the appropriate category and with a concise British-English definition.
- Include confusion-busting entries where useful (for example Dataverse versus GitHub
  versus Azure DevOps environment, application user versus process owner, managed versus
  unmanaged, build version versus solution version, update versus upgrade).
- Keep glossary entries short and link to the chapter where the term is covered properly.

## Anti-patterns

- Anti-patterns live on one consolidated reference page, `docs/anti-patterns.md`, not in
  a folder of repeated pages. Keep it a concise diagnostic guide: quick-scan table,
  profiles with symptom/cost/fix/ALM4Dataverse control, assessment use, references and
  related reading.
- Keep the ten topics covered (editing production directly, desktop zip releases,
  rebuilding for every environment, target values and secrets in Git, giant/uncontrolled
  solutions, unmanaged customisations downstream, broad/long-lived credentials, approval
  after deployment, successful import as working release, solutions-only thinking). Update
  the hub, principles and glossary when adding or removing one.

## Navigation, section landings and overview map

- The guide has seven section landing pages: `pro-code-shift.md`, `foundations.md`,
  `delivery-pipeline.md`, `components-and-platforms.md`, `adjacent-technologies.md`,
  `operations.md` and `reference.md`. Each explains its section and links every page in
  it.
- `overview.md` is the start-here page and must name every destination page in its grouped
  guide map. When adding, moving, renaming or removing a page, update:
  1. the relevant section landing;
  2. `overview.md` and its grouped map;
  3. the docs-site navigation in `scripts/build.py` (`build_enterprise_alm_nav`);
  4. the guide landing page (`projects/enterprise-alm-for-power-platform/templates/index.md`)
     if page counts, section cards or links change;
  5. retired-page redirects in `LEGACY_PAGE_REDIRECTS` in the docs-site `scripts/build.py`
     and validation smoke checks/assertions when URLs move or are removed;
  6. `README.md` if the repository layout or coverage summary changes.
- Chapter/section links on the landing page must be real links to the section landing
  pages. The landing page keeps the perspective note explaining that the guide uses
  ALM4Dataverse as the primary route; do not duplicate that note elsewhere. The guide carries
  no preview-status notice: keep genuine product preview warnings (such as Environment
  Analysis **PREVIEW**), but do not describe the guide or edition as a preview.

## Diagrams

- Do not add inline Mermaid blocks. Every diagram is a committed SVG generated from
  sources in `tools/alm-guide-diagrams/`: use D2 for process, flow and state diagrams and
  `generate_sequences.py` for sequence flows, `generate_pro_code_diagrams.py` for
  briefing infographics such as the support matrix, check ladder, review funnel, roadmap
  and team measures, and `generate_topic_diagrams.py` for chapter concept diagrams such
  as layer stacks, ownership maps, component inclusion modes and release flows.
- Generated SVGs live in `docs/assets/diagrams/`. Do not edit generated SVGs directly.
- All diagrams share the Modern Technical Press visual identity and Systems Blueprint
  language: light canvas, deep navy ink, teal stage shapes, amber gate accents, thin
  connectors, mono labels and serif titles. No notebook grids, margin rules, binder holes,
  highlighter bars or sticky notes.
- Regenerate after changing diagram sources or icons:

```powershell
cd tools/alm-guide-diagrams
python generate_icons.py
python generate.py
python generate_svg.py
python generate_sequences.py
python generate_branch_diagrams.py
python generate_pro_code_diagrams.py
python generate_topic_diagrams.py
```

- D2 v0.11.0 or newer is required. Set `D2_BIN` to its executable or put `d2` on PATH.
- Keep diagram text within the shapes. Check previews for clipped text, overlapping
  icons or labels and unreadable card sizes before committing.

## Website, landing page, brand and ebooks

- The guide website uses the Modern Technical Press look defined in
  `theme/assets/stylesheets/brand-enterprise-alm.css` in the docs-site repository: white and
  soft-grey surfaces, deep navy ink, teal accents, amber warnings, Georgia serif headings,
  Segoe UI body text and clean technical callouts. Diagrams use the Systems Blueprint
  language. Keep new UI and content styles within that palette and visual language. Do not
  reintroduce notebook paper, grids, holes, margin rules, highlighter bars or sticky notes.
- Brand assets live in `brand/`: `logo.svg`/`logo.png`, `favicon.svg` and
  `social-card.svg`/`social-card.png`, using the deep navy cover style, teal lifecycle path
  and check mark. Keep the SVG sources and generated PNGs in step; the docs-site build
  copies logo, favicon and social card from this folder.
- `VERSION` holds the guide's current release version, bumped with each release
  tag. It drives the version labels on the landing page, PDF and EPUB covers and front
  matter, the lifecycle diagram (`VERSION X.Y.Z / 2026`) and `brand/social-card.svg`/`.png`.
  Regenerate the lifecycle diagram and social card PNG when bumping it; the docs-site
  resolves the same version for landing and ebook labels through `resolve_guide_version`.
- The landing page lives in the docs-site repository at
  `projects/enterprise-alm-for-power-platform/templates/index.md` and is only the entry
  point. Keep it short, voice-consistent and focused on helping readers choose where to
  start.
- The guide builds a fixed-layout PDF and a reflowable EPUB 3 through
  `scripts/enterprise_alm_ebook.py` in the docs-site repository. Content changes must
  render cleanly in both: the PDF uses the Modern Technical Press palette, cover, bookmark/contents
  navigability and styled callouts and configuration sections; the EPUB uses matching CSS
  within e-reader limits. Do not add raw HTML beyond the anchor span pattern unless the
  ebook and site renderers both support it; ordinary Markdown, tables, lists, callouts,
  configuration sections, code blocks, links and generated SVG diagrams are supported.
- The published ebook files are `ebook/enterprise-alm-for-power-platform.pdf` and
  `ebook/enterprise-alm-for-power-platform.epub`. Older `power-platform-enterprise-alm-bible`
  ebook URLs redirect to them.
- The guide publishes at `/enterprise-alm-for-power-platform/` under only the latest stable
  tag and `main`: `/stable/` is the default entry point, `/latest/` remains reachable by
  URL, older tags are not built and the docs version selector is hidden for this project.
  Retired `/power-platform-alm/` URLs and retired page URLs redirect to the new paths.
- If you change page counts or the guide landing template, update the chapter count shown
  on the landing page, the ebook cover default count, the docs-site validation assertions
  and release a new guide tag (`vX.Y.Z`) before merging docs-site changes that need the
  published stable version.
- The author's voice and British English apply to landing copy, ebook front matter,
  metadata, validation messages that readers see and redirect/404 copy where relevant.
  Address the reader directly and keep operational messages plain.

## Checks

Run before proposing a change:

```powershell
python scripts/check-docs.py
git diff --check
```

`scripts/check-docs.py` enforces the chapter and landing/reference page contracts, the
briefing-page contract (word range, visuals, required headings and code blocks only in
own-pipelines sections), the ALM4Dataverse anchor, one H1, 140-160 character frontmatter
descriptions, balanced fences, local links and anchors, the implementation-section rules
(at most 150 words, no fenced code blocks, guided-setup path and `alm-config.psd1` named),
the own-pipelines rules (required heading, at most 350 prose words, both Azure DevOps
and GitHub named), and a ban on setup-baseline references and capability comparison
sections. Also check that every new or edited page keeps its
section's intent, has no leftover American spellings in prose, no broken anchors, and is
linked from its section landing and `overview.md` map. For navigation, landing-page,
stylesheet or ebook changes, run a local guide build from the docs-site repository using
`scripts/build.py build --project enterprise-alm-for-power-platform` and verify the
generated HTML, PDF and EPUB.

Never put credentials, tokens or real tenant, environment or user identifiers in source,
docs, diagrams, examples or generated ebooks.
