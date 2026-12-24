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
- Say plainly that the author wrote ALM4Dataverse where the reader is comparing or choosing
  tools: `overview.md` and `approach-comparison.md`. Don't repeat it on
  other inner pages. The full author link and perspective note belong on the guide landing page (and the generated ebook cover and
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
  `your-own-pipelines.md` is the only chapter about building them: what a team takes on,
  the few snippets worth starting from and how to test the result. Don't add pipeline
  mechanics to other chapters.
- Power Platform Pipelines is enough for one solution in one tenant with managed targets. Say
  so. Neither it nor manual export/import carries the multi-part releases in this guide. Keep them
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
- The guide has one running example: Contoso's supplier onboarding app replaces free-text
  payment terms with a lookup. `release-story.md` tells the whole story. Return to it
  only where a chapter moves it forward. Elsewhere use a small local example that suits
  the topic, or none. Keep the facts consistent: production runs build 171; rehearsal
  rejects 179 because 23 of 412 suppliers have an unmapped term; 184 ships the fix; the
  approval limit was changed directly in production; the deployment succeeds but the
  finance system refuses the production account. The old column goes in a later release.
  A change to shipped content needs a new build. Keep build numbers distinct from
  platform run IDs. Product documentation doesn't use this story.
- Every failure in an example must follow from the change being made and be possible with
  the released product. Don't add a component or incident just to cover a topic.
- Prefer three useful Related reading links: a prerequisite, the next decision and
  a likely failure. Include a snippet only if it demonstrates this chapter's
  control. State assumptions, check task inputs against the pinned tool and test
  the failure case. A YAML parser cannot validate a deployment gate.

## Guide architecture and section intent

The guide has about 40 pages in six parts. `overview.md` is the only contents page. Don't add
section landing pages: they cost the reader a click and say nothing.

- `overview.md`: where to start, how much control you need, the recommendation and the
  contents.
- `release-story.md`: the running example, told from beginning to end.
- **Decide**: principles, environments, solutions, solution layers, branching, source
  control, platform, approach, your own pipelines and many repositories.
- **Build and prove**: builds, supply chain, testing, code checks, configuration data and
  hooks, and data migration.
- **Release and recover**: settings and connections, identities, approvals, feature flags,
  recovery and operations.
- **Component notes** (`docs/components/`): only what a component changes about a release.
- **Working with AI agents**: controls for the tools, then help for the team.
- **Look something up**: anti-patterns and glossary.

## Keep it short

Version 3 cut the guide by about half. Before adding anything, ask what decision it changes.

- One subject has one home. Link to it instead of explaining it again.
- Don't add a page for a subject an existing chapter could cover in three paragraphs.
- Component notes don't repeat general advice about connections, approvals or testing.
- If you add a section, look for one you can remove.

## Page contract

`scripts/check-docs.py` enforces the rules marked with an asterisk.

- One H1 and a unique 140-160 character frontmatter `description`.*
- Sentence-case H2/H3 headings and no skipped levels.
- Aim for 1,000-2,000 words. The limit is 2,700.*
- Teach first, technology-independent where you can: why it matters, how to decide, what
  goes wrong. Name a product only where the technique needs an example.
- **Component notes** share a shape: what to know first or what travels, what each target
  needs, what goes wrong and how to prove it works.
- End each chapter with these sections, in this order:

```markdown
## Configuring in ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

[Do the task](https://alm4dataverse.github.io/stable/...). One or two sentences on whatever
would change the reader's decision or catch them out.

## References and implementation resources

## Related reading
```

- **The configuration note is a link, not a summary.** At most 60 words and no code, or 130
  on the few pages that cover several separately configured things.* Link the page or
  heading where the reader does the task. Add only a limit, a surprising default, preview
  status or something left to them. If the product docs have no page for it, fix that first.
- **References: at most three, one link each.*** Pick the pages that settle a question.
  Nobody reads a list of twenty.
- **Related reading: at most three**,* each saying why the reader would go there.
- `overview.md`, `release-story.md`, `your-own-pipelines.md`, `anti-patterns.md` and
  `glossary.md` have no configuration note.*
- YAML snippets belong only in `your-own-pipelines.md`. Keep them valid, mark placeholders
  clearly and never pretend a manual step can be automated.
- Use callouts sparingly.
- Use relative links between pages and published `stable/` URLs for ALM4Dataverse
  documentation. HTML `id` anchors are valid targets.
- Reuse official references already in the guide, and check any new link before committing.
- Every diagram has informative alt text and a numbered caption, and every generated diagram
  is used by a page.*

## Glossary

- `docs/glossary.md` is the in-site reference glossary. Define general ALM
  terms here. For ALM4Dataverse terms give one short sentence and link to the product
  glossary, which owns the exact definition.
- It covers the words people mix up, not every acronym. Add a term only if two people in the
  same meeting could mean different things by it, or if the guide relies on it and a reader
  is unlikely to know it.
- Keep entries to a sentence or two and link to the chapter that explains the term.

## Anti-patterns

- `docs/anti-patterns.md` is one table: how to spot it, what it costs and what to fix first.
  Explanations belong in the chapters it links to.
- Keep the ten topics covered (editing production directly, desktop zip releases,
  rebuilding for every environment, target values and secrets in Git, giant/uncontrolled
  solutions, unmanaged customisations downstream, broad/long-lived credentials, approval
  after deployment, successful import as working release, solutions-only thinking).

## Navigation

When you add, move, rename or remove a page, update:

1. the contents in `overview.md`, where every page appears once;
2. the docs-site navigation in `scripts/build.py` (`build_enterprise_alm_nav`) and the ebook
   order in `scripts/enterprise_alm_ebook.py`;
3. the guide landing page (`projects/enterprise-alm-for-power-platform/templates/index.md`);
4. redirects for retired URLs in `LEGACY_PAGE_REDIRECTS` in the docs-site `scripts/build.py`,
   and its validation checks;
5. `README.md` if the coverage summary changes.

The landing page keeps the perspective note explaining that the guide uses ALM4Dataverse as
the primary route. Don't repeat that note elsewhere, and don't describe the guide as a
preview.

## Diagrams

- Do not add inline Mermaid blocks. Every diagram is a committed SVG generated from
  sources in `tools/alm-guide-diagrams/`: use D2 for process, flow and state diagrams and
  `generate_sequences.py` for sequence flows, `generate_pro_code_diagrams.py` for
  the AI agent and team diagrams, and `generate_topic_diagrams.py` for chapter concept diagrams such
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

Also check that the page keeps its part's intent, has no American spellings in prose and is
listed in `overview.md`. For navigation, landing-page, stylesheet or ebook changes, run a
local guide build from the docs-site repository using
`scripts/build.py build --project enterprise-alm-for-power-platform` and check the
generated HTML, PDF and EPUB.

Never put credentials, tokens or real tenant, environment or user identifiers in source,
docs, diagrams, examples or generated ebooks.
