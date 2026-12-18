# Repository guidance

This repository is the source for **Enterprise ALM for Power Platform: Using
ALM4Dataverse**, a separate documentation section published at
[alm4dataverse.github.io/enterprise-alm-for-power-platform](https://alm4dataverse.github.io/enterprise-alm-for-power-platform/).
The docs-site shell, navigation, landing page, stylesheet, logo/favicon/social card
integration, ebook builder and publishing workflows live in
`ALM4Dataverse/alm4dataverse.github.io`.

## Audience and voice

- Write as Rob Wood (`rnwood.co.uk`): a practical, well-informed technical book, not
  marketing copy, a neutral corporate manual or a list of notes.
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
  perspective note belong only on the book landing page (and the generated ebook cover and
  front matter); chapters should show the book's perspective through their content without
  announcing it.
- Never refer to implementation sections as "tabs" in reader-facing prose.

## Editorial position and factual boundaries

- The book is titled **Enterprise ALM for Power Platform** with subtitle **Using
  ALM4Dataverse**. **ALM4Dataverse** is the primary enterprise implementation route this
  book uses and recommends. Explain why: it is a maintained shared implementation of
  reviewable source, numbered build-once artefacts, dependency-ordered deployment, target
  settings, connections and identities, configuration data, assets, hooks, validation,
  Fabric/Bicep/PnP support, setup/CLI and preview comparison. Keep its own responsibilities
  and limits explicit; honesty about those limits is part of the recommendation.
- Custom Azure DevOps pipelines and custom GitHub Actions workflows are alternatives
  compared on capability and extension effort only. Explain what provider primitives they
  give natively for a topic and what a team would have to build or maintain to reach the
  ALM4Dataverse baseline. They are not parallel implementation manuals and must not be
  treated as full peer ALM implementations.
- Power Platform Pipelines and manual export/import do not fit enterprise ALM: manual
  export/import depends on a person, is non-repeatable and gives weak review, audit and
  evidence; Power Platform Pipelines is an in-product, maker-led, single-solution
  deployment tool with managed-target and licensing constraints, one development
  environment per solution, no multi-solution dependency builds, no arbitrary data, assets
  or hooks, no custom build logic, limited repository review and no cross-tenant delivery,
  so it suits simple single-solution cases rather than enterprise delivery. Keep them
  comparison and context only, never implementation sections or an implementation route,
  and use [`approach-comparison.md`](docs/approach-comparison.md) as the base comparison
  instead of repeating the argument throughout the book. Dataverse Git integration is
  comparison and context only where relevant.
- Cover the scaling problem where it matters: many application repositories with copied
  or bespoke pipelines become many large, divergent codebases to maintain, with repeated
  upgrades, inconsistent evidence and duplicated expertise. ALM4Dataverse keeps application
  repositories thin and pins one shared implementation by `repository` and `ref`.
  `docs/scaling-across-repositories.md` owns the detailed treatment.
- Explain the general techniques, tools and trade-offs as the main content. Concrete
  implementation belongs in the single ALM4Dataverse implementation section under
  `## Implementation with ALM4Dataverse`. Keep alternatives in the capability and
  extension comparison; do not turn those subsections into step-by-step custom pipeline
  tutorials, YAML recipes or task/action implementation instructions.
- State limitations, licensing or plan requirements, preview status and deprecated tools
  explicitly. Do not invent capabilities, dates, limits or links, and do not claim any
  model is universally best.
- Point to official Microsoft Learn, Azure DevOps, GitHub, Entra, PAC CLI and Power
  Platform references. Do not cite forum threads in user-facing docs; research evidence
  belongs in pull request descriptions.
- Never put credentials, tokens, real tenant, environment or user identifiers in source,
  docs, diagrams, examples or ebooks. Use reserved or synthetic values only.

## Page contract

- One H1 per page and a unique 140-160 character frontmatter `description`.
- Sentence-case H2/H3 headings and no skipped heading levels.
- Keep pages focused: aim for roughly 1,200-2,200 words. Split narrative pages that grow
  beyond about 2,500 words into a hub page plus focused sibling pages. Reference lists and
  the glossary may be longer because they are lookup material.
- A hub page explains the topic and links its child pages rather than duplicating their
  detail. Every child page must be readable on its own and follow this page contract.
- Start with the general explanation of the techniques and tools, then any relevant
  comparison or trade-offs. Then include one implementation section and one capability and
  extension comparison using these exact headings:

```markdown
## Implementation with ALM4Dataverse
<span id="how-alm4dataverse-approaches-this"></span>

Put ALM4Dataverse's specific configuration, operations, commands, limits and links here.

## Capability and extension comparison

ALM4Dataverse is the primary enterprise route in this book. Compare the custom provider
routes on native capability only and what a team would have to extend to match it.

### Custom Azure DevOps pipeline

Describe Azure DevOps and Microsoft Power Platform tooling capabilities for this topic,
then the specific things a team would have to build and maintain to match ALM4Dataverse.

### Custom GitHub Actions workflow

Describe GitHub Actions and Microsoft Power Platform tooling capabilities for this topic,
then the specific things a team would have to build and maintain to match ALM4Dataverse.
```

  - Do not use `=== "..."` approach blocks or old three-way implementation sections.
  - Keep the `id="how-alm4dataverse-approaches-this"` anchor in the ALM4Dataverse section
    so existing links still work.
  - The two custom provider subsections describe capability and extension only. Do not put
    custom task/action YAML, CLI commands or step-by-step implementation recipes there.
  - Keep the ALM4Dataverse implementation section proportional; if it becomes longer than
    the general explanation, cut it back and link to the relevant ALM4Dataverse reference
    instead.
  - Do not leave a `fieldbook-footnote` aside on any page.
- Repeated ALM4Dataverse setup belongs in the shared
  [ALM4Dataverse implementation setup](docs/implementation-setup.md) chapter. Chapter
  implementation sections link to that baseline and add only the notes, commands,
  configuration and quirks specific to the page's topic.
- End every page with `## References and implementation resources` and
  `## Related reading`, in that order.
- Use callouts (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`)
  sparingly for key controls and practical warnings; they render as field-notebook sticky
  notes. Do not use them for ordinary paragraphs.
- Internal page links are relative paths such as `principles.md`,
  `artifacts/solutions-and-packages.md`, `adjacent/fabric-and-power-bi.md` or
  `../overview.md` from nested folders. Links to ALM4Dataverse documentation use the
  published versioned site URL (`https://alm4dataverse.github.io/stable/.../`) rather than
  a source-repo path; where a newly merged feature is not yet on the published site, use
  the official ALM4Dataverse repository source document and say so if needed. Verify
  anchors exist; HTML `id` anchors are valid targets and `scripts/check-docs.py` recognises
  them.
- Do not add unverified external URLs. Reuse official references already in the book
  where possible and check any new link resolves before committing.
- Every diagram has informative alt text and a numbered caption.

## Glossary

- `docs/glossary.md` is the in-site glossary. Do not link readers to the external
  ALM4Dataverse glossary.
- Add every new term, acronym or overloaded word introduced in the book to the glossary,
  in the appropriate category and with a concise British-English definition.
- Include confusion-busting entries where useful (for example Dataverse versus GitHub
  versus Azure DevOps environment, application user versus process owner, managed versus
  unmanaged, build version versus solution version, update versus upgrade).
- Keep glossary entries short and link to the chapter where the term is covered properly.

## Anti-patterns

- Anti-patterns have a dedicated section: `docs/anti-patterns.md` is the hub and
  `docs/anti-patterns/` contains one page per anti-pattern.
- Add a new anti-pattern as its own page, linked from the hub scan table and from
  `docs/core-principles.md`; never bury a new anti-pattern only in a table.
- Each anti-pattern page covers: what it looks like, why teams fall into it, what it costs,
  how to spot it, how to fix it, how ALM4Dataverse handles it and how the custom routes
  compare on capability and extension, the implementation and comparison sections,
  references and related reading.
- Use consistent names and links from the hub; include the new page in the overview map
  and related reading where relevant.

## Navigation, section landings and overview map

- The book has five section landing pages: `foundations.md`, `delivery-pipeline.md`,
  `adjacent-technologies.md`, `operations-and-reference.md` and `choose-a-route.md`. Each
  explains its section and links every page in it. `adjacent-technologies.md` explains why
  real-world Power Platform systems commonly include technologies outside the Dataverse
  solution model (Microsoft Fabric and Power BI, Azure infrastructure, SharePoint
  templates) and why they are managed in the same release lifecycle. `tools-and-building-blocks.md`
  catalogues the Microsoft and community building blocks used across the book.
- `overview.md` must name every destination page in its grouped guide map. When adding,
  moving, renaming or removing a page, update:
  1. the relevant hub and section landing pages;
  2. `overview.md` and its grouped map (and quick answers if needed);
  3. the docs-site navigation in `scripts/build.py` (`build_enterprise_alm_nav`);
  4. the book landing page (`projects/enterprise-alm-for-power-platform/templates/index.md`)
     if chapter counts, section cards or links change;
  5. the docs-site validation smoke checks and assertions when structure changes;
  6. `README.md` if the repository layout or coverage summary changes.
- Chapter/section links on the landing page must be real links to the section landing
  pages. The landing page keeps the `Preview - We're working on it!` note and the
  perspective note explaining that the book uses ALM4Dataverse as the primary route; do not
  remove or duplicate those notes elsewhere.

## Diagrams

- Do not add inline Mermaid blocks. Every diagram is a committed SVG generated from
  sources in `tools/alm-guide-diagrams/`: use D2 for process, flow and state diagrams and
  `generate_sequences.py` for sequence flows.
- Generated SVGs live in `docs/assets/diagrams/`. Do not edit generated SVGs directly.
- All diagrams share the book's visual identity: warm paper canvas, sharp navy-line
  cards, red margin rule and binder holes, yellow highlighter accents, line icons and
  centred titles. Diagram backgrounds do not use the landing page's grid pattern.
- Regenerate after changing diagram sources or icons:

```powershell
cd tools/alm-guide-diagrams
python generate_icons.py
python generate.py
python generate_svg.py
python generate_sequences.py
python generate_branch_diagrams.py
```

- D2 v0.11.0 or newer is required. Set `D2_BIN` to its executable or put `d2` on PATH.
- Keep diagram text within the shapes. Check previews for clipped text, overlapping
  icons or labels and unreadable card sizes before committing.

## Website, landing page, brand and ebooks

- The book website uses the field-notebook look defined in
  `theme/assets/stylesheets/brand-enterprise-alm.css` in the docs-site repository: warm
  cream paper, navy ink, red margin rule, yellow highlighter accents, mono labels and
  field-note callouts. Keep new UI and content styles within that palette and visual
  language. Do not introduce generic corporate styling or a second theme.
- Brand assets live in `brand/`: `logo.svg`/`logo.png`, `favicon.svg` and
  `social-card.svg`/`social-card.png`, using the lifecycle path and check mark motif.
  Keep the SVG sources and generated PNGs in step; the docs-site build copies logo,
  favicon and social card from this folder.
- The landing page lives in the docs-site repository at
  `projects/enterprise-alm-for-power-platform/templates/index.md` and is only the entry
  point. Keep it short, voice-consistent and focused on helping readers choose where to
  start.
- The book builds a fixed-layout PDF and a reflowable EPUB 3 through
  `scripts/enterprise_alm_ebook.py` in the docs-site repository. Content changes must
  render cleanly in both: the PDF uses the notebook palette, cover, bookmark/contents
  navigability and styled callouts and implementation sections; the EPUB uses matching CSS
  within e-reader limits. Do not add raw HTML beyond the anchor span pattern unless the
  ebook and site renderers both support it; ordinary Markdown, tables, lists, callouts,
  implementation sections, code blocks, links and generated SVG diagrams are supported.
- The published ebook files are `ebook/enterprise-alm-for-power-platform.pdf` and
  `ebook/enterprise-alm-for-power-platform.epub`. Older `power-platform-enterprise-alm-bible`
  ebook URLs redirect to them.
- The book publishes at `/enterprise-alm-for-power-platform/` under only the latest stable
  tag and `main`: `/stable/` is the default entry point, `/latest/` remains reachable by
  URL, older tags are not built and the docs version selector is hidden for this project.
  Retired `/power-platform-alm/` URLs redirect to the new path.
- If you change page counts or the book landing template, update the chapter count
  shown on the landing page, the ebook cover default count, the docs-site validation
  assertions and release a new book tag (`vX.Y.Z`) before merging docs-site changes
  that need the published stable version.
- The author's voice and British English apply to landing copy, ebook front matter,
  metadata, validation messages that readers see and redirect/404 copy where relevant.
  Address the reader directly and keep operational messages plain.

## Checks

Run before proposing a change:

```powershell
python scripts/check-docs.py
git diff --check
```

`scripts/check-docs.py` enforces the page contract headings, the ALM4Dataverse anchor, one
H1, frontmatter descriptions, balanced fences, local links and anchors, and absence of
legacy approach blocks. Also check that every new or edited page has a 140-160 character
description, no leftover American spellings in prose, no broken anchors, and that any new
page is linked from its section landing and `overview.md` map. For navigation, landing-page,
stylesheet or ebook changes, run a local book build from the docs-site repository using
`scripts/build.py build --project enterprise-alm-for-power-platform` and verify the
generated HTML, PDF and EPUB.

Never put credentials, tokens or real tenant, environment or user identifiers in source,
docs, diagrams, examples or generated ebooks.
