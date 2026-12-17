# Repository guidance

This repository is the source for **Power Platform Enterprise ALM Bible**, a separate
documentation section published at
[alm4dataverse.github.io/power-platform-alm](https://alm4dataverse.github.io/power-platform-alm/).
The docs-site shell, navigation, landing page, stylesheet, ebook builder and publishing
workflows live in `ALM4Dataverse/alm4dataverse.github.io`.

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
- Give every page a clear through-line: why it matters, how to decide, how the approaches
  differ, what can go wrong and where to read the official detail.
- Do not repeat the authorship or neutrality note on inner pages. The author link and
  neutrality note belong only on the book landing page (and the generated ebook cover
  and front matter); chapters should demonstrate neutrality without announcing it.

## Neutrality and factual boundaries

- Focus the book on enterprise ALM with **ALM4Dataverse**, **custom Azure DevOps
  pipelines** and **custom GitHub Actions workflows** as the three implementation routes.
  Power Platform Pipelines, manual delivery and Dataverse Git integration are context and
  comparison only where relevant; they are never implementation tabs or a fourth
  implementation route, and the book is not a Power Platform Pipelines manual.
- Explain the general techniques, tools and trade-offs as the main content. Neutral
  comparisons belong in the body of the page; concrete implementation belongs in the
  three tabs under `## Implementation by approach`. Treat the three approaches with
  equal seriousness; ALM4Dataverse is one option among several, never ranked first by
  default or used as the frame for general guidance.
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
- Start with the general explanation of the techniques and tools, then the relevant neutral
  comparison. Then include **one** tab group under `## Implementation by approach` using
  these exact labels:

```markdown
## Implementation by approach

=== "ALM4Dataverse"
    <span id="how-alm4dataverse-approaches-this"></span>

    Put ALM4Dataverse's specific choices, commands, limits and links here.

=== "Custom Azure DevOps pipeline"

    Put concrete Azure DevOps tasks, service connections, variable groups,
    approvals and YAML snippets here.

=== "Custom GitHub Actions workflow"

    Put concrete GitHub workflow steps, actions, environments, permissions and
    security notes here.
```

  Keep the `id="how-alm4dataverse-approaches-this"` anchor in the ALM4Dataverse tab so
  existing links still work. Each tab should give the reader enough detail to implement
  and configure that approach for the page's topic, with official tasks, actions or
  commands where useful. Do not add a separate ALM4Dataverse heading or leave a
  `fieldbook-footnote` aside on any page. Keep the ALM4Dataverse tab proportional; if it
  becomes longer than the general explanation, cut it back and link to the relevant
  ALM4Dataverse reference instead.
- Repeated provider setup belongs in the shared standard implementation setup chapter,
  `docs/implementation-setup.md`. Chapter tabs link to that baseline and add only the
  notes, commands and quirks specific to the page's topic instead of repeating the
  shared setup.
- End every page with `## References and implementation resources` and
  `## Related reading`, in that order.
- Use callouts (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`)
  sparingly for key controls and practical warnings; they render as field-notebook sticky
  notes. Do not use them for ordinary paragraphs.
- Internal page links are relative sibling paths such as `principles.md` or
  `artifacts/solutions-and-packages.md`. Links to ALM4Dataverse documentation use the
  published versioned site URL (`https://alm4dataverse.github.io/stable/.../`) rather than
  a source-repo path. Verify anchors exist; HTML `id` anchors are valid targets and
  `scripts/check-docs.py` recognises them.
- Do not add unverified external URLs. Reuse official references already in the book
  where possible and check any new link resolves before committing.
- Every diagram has informative alt text and a numbered caption.

## Glossary

- `docs/glossary.md` is the in-site glossary. Do not link readers to the external
  ALM4Dataverse glossary.
- Add every new term, acronym or overloaded word introduced in the book to the
  glossary, in the appropriate category and with a concise British-English definition.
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
  how to spot it, how to fix it, a neutral comparison of how approaches handle it, the
  implementation tabs, references and related reading.
- Use consistent names and links from the hub; include the new page in the overview map
  and related reading where relevant.

## Navigation, section landings and overview map

- The book has four section landing pages: `foundations.md`,
  `delivery-pipeline.md`, `operations-and-reference.md` and `choose-a-route.md`. Each
  explains its section and links every page in it.
- `overview.md` must name every destination page in its grouped guide map. When adding,
  moving, renaming or removing a page, update:
  1. the relevant hub and section landing pages;
  2. `overview.md` and its grouped map (and quick answers if needed);
  3. the docs-site navigation in `scripts/build.py` (`build_power_platform_alm_nav`);
  4. the book landing page (`projects/power-platform-alm/templates/index.md`) if
     chapter counts, section cards or links change;
  5. the docs-site validation smoke checks and assertions when structure changes;
  6. `README.md` if the repository layout or coverage summary changes.
- Chapter/section links on the landing page must be real links to the section landing
  pages. The landing page keeps the `Preview - We're working on it!` note and the
  author-link/neutrality margin note; do not remove or duplicate those elsewhere.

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

## Website, landing page and ebooks

- The book website uses the field-notebook look defined in
  `theme/assets/stylesheets/brand-power-platform-alm.css` in the docs-site repository:
  warm cream paper, navy ink, red margin rule, yellow highlighter accents, mono labels and
  field-note callouts. Keep new UI and content styles within that palette and visual
  language. Do not introduce generic corporate styling or a second theme.
- The landing page lives in the docs-site repository and is only the entry point. Keep it
  short, voice-consistent and focused on helping readers choose where to start.
- The book builds a fixed-layout PDF and a reflowable EPUB 3 through
  `scripts/fieldbook_ebook.py` in the docs-site repository. Content changes must render
  cleanly in both: the PDF uses the notebook palette, cover, bookmark/contents navigability
  and styled callouts/tabs; the EPUB uses matching CSS within e-reader limits. Do not add
  raw HTML beyond the anchor span pattern unless the ebook and site renderers both support
  it; ordinary Markdown, tables, lists, callouts, tabbed blocks, code blocks, links and
  generated SVG diagrams are supported.
- The book publishes only the latest stable tag and `main`: `/stable/` is the default
  entry point, `/latest/` remains reachable by URL, older tags are not built and the docs
  version selector is hidden for this project.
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

Also check that every new or edited page has a 140-160 character description, no leftover
American spellings in prose, no broken anchors, and that any new page is linked from its
section landing and `overview.md` map. For navigation, landing-page, stylesheet or ebook
changes, run a local book build from the docs-site repository using `scripts/build.py
build --project power-platform-alm` and verify the generated HTML, PDF and EPUB.

Never put credentials, tokens or real tenant, environment or user identifiers in source,
docs, diagrams, examples or generated ebooks.
